"""Homelab dashboard: aggrega lo stato dei servizi in un'unica API di sola lettura.

Il browser non parla mai direttamente con i servizi: le API di Ajax e Tapo
ascoltano solo su 127.0.0.1 della VM, e password e token restano qui.
"""

from __future__ import annotations

import asyncio
import logging
import os
import shutil
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

LOGGER = logging.getLogger("dashboard")
STATIC_DIR = Path(__file__).parent / "static"


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


CONFIG = {
    "timeout": float(env("PROBE_TIMEOUT_SECONDS", "3")),
    "cache_seconds": float(env("CACHE_SECONDS", "4")),
    "pihole_url": env("PIHOLE_URL", "http://127.0.0.1:80").rstrip("/"),
    "pihole_public_url": env("PIHOLE_PUBLIC_URL", "http://192.168.1.201/admin"),
    "pihole_password": env("PIHOLE_PASSWORD"),
    "ajax_url": env("AJAX_URL", "http://127.0.0.1:8082").rstrip("/"),
    "tapo_url": env("TAPO_URL", "http://127.0.0.1:8080").rstrip("/"),
    "tapo_token": env("TAPO_TOKEN"),
    "ha_url": env("HA_URL", "http://192.168.1.200:8123").rstrip("/"),
    "ha_public_url": env("HA_PUBLIC_URL", "http://192.168.1.200:8123"),
    "ha_token": env("HA_TOKEN"),
    "host_root": env("HOST_ROOT", "/host"),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def result(
    service_id: str,
    name: str,
    status: str,
    summary: str,
    *,
    data: dict[str, Any] | None = None,
    link: str | None = None,
    latency_ms: float | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    """status: ok | warn | down | unconfigured."""
    return {
        "id": service_id,
        "name": name,
        "status": status,
        "summary": summary,
        "data": data or {},
        "link": link,
        "latency_ms": None if latency_ms is None else round(latency_ms, 1),
        "error": error,
        "checked_at": utc_now(),
    }


def describe_error(exc: Exception) -> str:
    if isinstance(exc, httpx.ConnectError):
        return "Servizio non raggiungibile"
    if isinstance(exc, httpx.TimeoutException):
        return "Timeout"
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    return type(exc).__name__


# --------------------------------------------------------------------------- Pi-hole


class PiholeClient:
    """Pi-hole v6: POST /api/auth -> sid, riusato finche' non scade (401)."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client
        self.sid: str | None = None
        self.lock = asyncio.Lock()

    async def login(self) -> None:
        response = await self.client.post(
            f"{CONFIG['pihole_url']}/api/auth",
            json={"password": CONFIG["pihole_password"]},
        )
        if response.status_code == 401:
            raise PermissionError(
                "Password Pi-hole errata"
                if CONFIG["pihole_password"]
                else "Manca PIHOLE_PASSWORD"
            )
        response.raise_for_status()
        session = response.json().get("session", {})
        if not session.get("valid"):
            raise PermissionError(
                "Password Pi-hole errata"
                if CONFIG["pihole_password"]
                else "Manca PIHOLE_PASSWORD"
            )
        self.sid = session.get("sid")  # None se Pi-hole non ha password

    async def get(self, path: str, **params: Any) -> Any:
        async with self.lock:
            if self.sid is None:
                await self.login()
        for attempt in range(2):
            headers = {"X-FTL-SID": self.sid} if self.sid else {}
            response = await self.client.get(
                f"{CONFIG['pihole_url']}{path}", params=params, headers=headers
            )
            if response.status_code == 401 and attempt == 0:
                async with self.lock:
                    await self.login()
                continue
            response.raise_for_status()
            return response.json()
        raise PermissionError("Autenticazione Pi-hole fallita")

    async def logout(self) -> None:
        if not self.sid:
            return
        try:
            await self.client.delete(
                f"{CONFIG['pihole_url']}/api/auth", headers={"X-FTL-SID": self.sid}
            )
        except httpx.HTTPError:
            pass


def _version(block: dict[str, Any] | None) -> tuple[str | None, str | None]:
    block = block or {}
    local = block.get("local")
    remote = block.get("remote")
    if isinstance(local, dict):
        local = local.get("version")
    if isinstance(remote, dict):
        remote = remote.get("version")
    return local, remote


async def probe_pihole(pihole: PiholeClient) -> dict[str, Any]:
    name, link = "Pi-hole", CONFIG["pihole_public_url"]
    start = time.perf_counter()
    try:
        summary, blocking = await asyncio.gather(
            pihole.get("/api/stats/summary"), pihole.get("/api/dns/blocking")
        )
        latency = (time.perf_counter() - start) * 1000
        top_blocked, version = await asyncio.gather(
            pihole.get("/api/stats/top_domains", blocked="true", count=5),
            pihole.get("/api/info/version"),
            return_exceptions=True,
        )
    except PermissionError as exc:
        return result("pihole", name, "warn", str(exc), link=link, error=str(exc))
    except Exception as exc:  # noqa: BLE001 - la dashboard non deve mai cadere
        return result("pihole", name, "down", describe_error(exc), link=link, error=describe_error(exc))

    queries = summary.get("queries", {})
    gravity = summary.get("gravity", {})
    clients = summary.get("clients", {})
    blocking_state = blocking.get("blocking", "unknown")

    versions: dict[str, Any] = {}
    updates: list[str] = []
    if isinstance(version, dict):
        for key, label in (("core", "Core"), ("web", "Web"), ("ftl", "FTL"), ("docker", "Docker")):
            local, remote = _version(version.get("version", {}).get(key))
            if local:
                versions[label] = local
                if remote and remote != local:
                    updates.append(f"{label} {remote}")

    data = {
        "blocking": blocking_state,
        "blocking_timer": blocking.get("timer"),
        "queries_total": queries.get("total"),
        "queries_blocked": queries.get("blocked"),
        "percent_blocked": queries.get("percent_blocked"),
        "unique_domains": queries.get("unique_domains"),
        "queries_forwarded": queries.get("forwarded"),
        "queries_cached": queries.get("cached"),
        "clients_active": clients.get("active"),
        "domains_on_lists": gravity.get("domains_being_blocked"),
        "gravity_last_update": gravity.get("last_update"),
        "top_blocked": (top_blocked.get("domains", []) if isinstance(top_blocked, dict) else [])[:5],
        "versions": versions,
        "updates": updates,
    }

    if blocking_state != "enabled":
        status, text = "warn", "Blocco disattivato" if blocking_state == "disabled" else f"Blocco: {blocking_state}"
    elif not data["domains_on_lists"]:
        status, text = "warn", "Nessun dominio nelle liste"
    else:
        status, text = "ok", "Blocco attivo"
    return result("pihole", name, status, text, data=data, link=link, latency_ms=latency)


# --------------------------------------------------------------------------- Ajax

AJAX_STATES = {
    "armed_away": "Inserito",
    "armed_night": "Notte",
    "disarmed": "Disinserito",
    "unknown": "Sconosciuto",
}


async def probe_ajax(client: httpx.AsyncClient) -> dict[str, Any]:
    name = "Allarme Ajax"
    start = time.perf_counter()
    try:
        response = await client.get(f"{CONFIG['ajax_url']}/v1/state")
        response.raise_for_status()
        latency = (time.perf_counter() - start) * 1000
        state = response.json()
        diagnostics = await client.get(f"{CONFIG['ajax_url']}/v1/diagnostics")
        diag = diagnostics.json() if diagnostics.is_success else {}
    except Exception as exc:  # noqa: BLE001
        return result("ajax", name, "down", describe_error(exc), error=describe_error(exc))

    link = state.get("link") or {}
    arm_state = state.get("state", "unknown")
    data = {
        "state": arm_state,
        "state_label": AJAX_STATES.get(arm_state, arm_state),
        "confidence": state.get("confidence"),
        "recommended_profile": state.get("recommended_profile"),
        "link_status": link.get("status"),
        "last_frame_at": link.get("last_frame_at"),
        "last_heartbeat_at": link.get("last_heartbeat_at"),
        "heartbeat_interval_seconds": link.get("heartbeat_interval_seconds"),
        "last_known": state.get("last_known") or {},
        "warnings": state.get("warnings") or [],
        "frames": diag.get("frames"),
        "naks": diag.get("naks"),
        "parse_errors": diag.get("parse_errors"),
        "rejected_peers": diag.get("rejected_peers"),
        "unmapped_codes": [c.get("code") for c in diag.get("unmapped_codes") or []],
        "clock_skew_seconds": diag.get("clock_skew_seconds"),
    }

    if link.get("status") != "up":
        status, text = "warn", f"Collegamento hub: {link.get('status', 'sconosciuto')}"
    elif arm_state == "unknown":
        status, text = "warn", "Stato allarme non ancora noto"
    else:
        status, text = "ok", data["state_label"]
    return result("ajax", name, status, text, data=data, latency_ms=latency)


# --------------------------------------------------------------------------- Tapo


async def probe_tapo(client: httpx.AsyncClient) -> dict[str, Any]:
    name = "Telecamere Tapo"
    headers = {"Authorization": f"Bearer {CONFIG['tapo_token']}"} if CONFIG["tapo_token"] else {}
    start = time.perf_counter()
    try:
        health = await client.get(f"{CONFIG['tapo_url']}/health", headers=headers)
        health.raise_for_status()
        latency = (time.perf_counter() - start) * 1000
        response = await client.get(f"{CONFIG['tapo_url']}/v1/status", headers=headers)
        response.raise_for_status()
        status_body = response.json()
    except Exception as exc:  # noqa: BLE001
        return result("tapo", name, "down", describe_error(exc), error=describe_error(exc))

    last = status_body.get("last_operation") or {}
    cameras = [
        {
            "id": cam.get("camera_id"),
            "name": cam.get("name"),
            "status": cam.get("status"),
            "privacy": (cam.get("settings") or {}).get("privacy"),
            "notifications": (cam.get("settings") or {}).get("notifications"),
        }
        for cam in last.get("cameras") or []
    ]
    names = {c["id"]: c["name"] for c in cameras}
    pending = status_body.get("pending") or []
    unconfirmed = status_body.get("privacy_unconfirmed") or []
    ajax = status_body.get("ajax") or {}

    data = {
        "configured_cameras": health.json().get("configured_cameras"),
        "desired_mode": status_body.get("desired_mode"),
        "last_operation_at": last.get("completed_at"),
        "last_operation_status": last.get("overall_status"),
        "cameras": cameras,
        "pending": [names.get(p, p) for p in pending],
        "privacy_unconfirmed": [names.get(p, p) for p in unconfirmed],
        "ajax_enabled": ajax.get("enabled"),
        "ajax_status": ajax.get("status"),
        "ajax_mode": ajax.get("mode"),
    }

    mode = (data["desired_mode"] or "").capitalize() or "Nessun profilo"
    if unconfirmed:
        status, text = "warn", "Privacy non confermata"
    elif pending:
        status, text = "warn", f"{mode} · {len(pending)} in attesa"
    elif ajax.get("enabled") and ajax.get("status") == "unavailable":
        status, text = "warn", "Ajax non raggiungibile"
    else:
        status, text = "ok", mode
    return result("tapo", name, status, text, data=data, latency_ms=latency)


# --------------------------------------------------------------------------- Home Assistant


async def probe_home_assistant(client: httpx.AsyncClient) -> dict[str, Any]:
    name, link = "Home Assistant", CONFIG["ha_public_url"]
    start = time.perf_counter()
    if not CONFIG["ha_token"]:
        try:
            await client.get(f"{CONFIG['ha_url']}/manifest.json")
            latency = (time.perf_counter() - start) * 1000
        except Exception as exc:  # noqa: BLE001
            return result("ha", name, "down", describe_error(exc), link=link, error=describe_error(exc))
        return result(
            "ha", name, "unconfigured", "Online · manca HA_TOKEN per i dettagli",
            link=link, latency_ms=latency,
        )

    headers = {"Authorization": f"Bearer {CONFIG['ha_token']}"}
    try:
        config_resp = await client.get(f"{CONFIG['ha_url']}/api/config", headers=headers)
        if config_resp.status_code == 401:
            return result("ha", name, "warn", "Token HA non valido", link=link, error="HTTP 401")
        config_resp.raise_for_status()
        latency = (time.perf_counter() - start) * 1000
        states_resp = await client.get(f"{CONFIG['ha_url']}/api/states", headers=headers)
        states_resp.raise_for_status()
    except Exception as exc:  # noqa: BLE001
        return result("ha", name, "down", describe_error(exc), link=link, error=describe_error(exc))

    config = config_resp.json()
    states = states_resp.json()

    def friendly(entity: dict[str, Any]) -> str:
        return entity.get("attributes", {}).get("friendly_name") or entity.get("entity_id", "")

    unavailable = [friendly(e) for e in states if e.get("state") == "unavailable"]
    updates = [
        {
            "name": e.get("attributes", {}).get("title") or friendly(e),
            "installed": e.get("attributes", {}).get("installed_version"),
            "latest": e.get("attributes", {}).get("latest_version"),
        }
        for e in states
        if e.get("entity_id", "").startswith("update.") and e.get("state") == "on"
    ]
    people = [
        {"name": friendly(e), "home": e.get("state") == "home", "state": e.get("state")}
        for e in states
        if e.get("entity_id", "").startswith("person.")
    ]
    domains: dict[str, int] = {}
    for e in states:
        domain = e.get("entity_id", "").split(".", 1)[0]
        domains[domain] = domains.get(domain, 0) + 1

    data = {
        "version": config.get("version"),
        "location_name": config.get("location_name"),
        "state": config.get("state"),
        "safe_mode": config.get("safe_mode"),
        "entities": len(states),
        "unavailable_count": len(unavailable),
        "unavailable": sorted(unavailable)[:8],
        "updates": updates,
        "people": people,
        "top_domains": sorted(domains.items(), key=lambda kv: -kv[1])[:6],
    }

    if config.get("state") not in (None, "RUNNING"):
        status, text = "warn", f"Stato: {config.get('state')}"
    elif config.get("safe_mode"):
        status, text = "warn", "Modalità provvisoria"
    elif updates:
        status, text = "ok", ("1 aggiornamento disponibile" if len(updates) == 1 else f"{len(updates)} aggiornamenti disponibili")
    else:
        status, text = "ok", "In esecuzione"
    return result("ha", name, status, text, data=data, link=link, latency_ms=latency)


# --------------------------------------------------------------------------- VM host


def probe_host() -> dict[str, Any]:
    """Risorse della VM. uptime, loadavg e meminfo in /proc non sono isolati dai
    container, quindi riportano i valori della VM; il disco si legge da / della
    VM montato in sola lettura su /host."""
    name = "VM docker"
    try:
        uptime = float(Path("/proc/uptime").read_text().split()[0])
        load = [float(x) for x in Path("/proc/loadavg").read_text().split()[:3]]
        meminfo = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            meminfo[key] = int(value.strip().split()[0]) * 1024
        cpus = os.cpu_count() or 1
        root = CONFIG["host_root"] if Path(CONFIG["host_root"]).exists() else "/"
        disk = shutil.disk_usage(root)
    except Exception as exc:  # noqa: BLE001
        return result("host", name, "warn", "Metriche non disponibili", error=type(exc).__name__)

    mem_total = meminfo.get("MemTotal", 0)
    mem_available = meminfo.get("MemAvailable", 0)
    mem_pct = 100 * (1 - mem_available / mem_total) if mem_total else None
    disk_pct = 100 * disk.used / disk.total if disk.total else None
    data = {
        "uptime_seconds": uptime,
        "load": load,
        "cpus": cpus,
        "mem_total": mem_total,
        "mem_used": mem_total - mem_available,
        "mem_percent": mem_pct,
        "disk_total": disk.total,
        "disk_used": disk.used,
        "disk_percent": disk_pct,
    }
    warnings = []
    if disk_pct is not None and disk_pct > 85:
        warnings.append("Disco quasi pieno")
    if mem_pct is not None and mem_pct > 90:
        warnings.append("RAM quasi esaurita")
    if load[1] > cpus * 1.5:
        warnings.append("Carico elevato")
    status = "warn" if warnings else "ok"
    return result("host", name, status, " · ".join(warnings) or "Risorse nella norma", data=data)


# --------------------------------------------------------------------------- app


class Aggregator:
    def __init__(self) -> None:
        self.client = httpx.AsyncClient(
            timeout=CONFIG["timeout"], trust_env=False, follow_redirects=False
        )
        self.pihole = PiholeClient(self.client)
        self.lock = asyncio.Lock()
        self.cached: dict[str, Any] | None = None
        self.cached_at = 0.0

    async def collect(self) -> dict[str, Any]:
        async with self.lock:
            if self.cached and time.monotonic() - self.cached_at < CONFIG["cache_seconds"]:
                return self.cached
            services = await asyncio.gather(
                probe_ajax(self.client),
                probe_tapo(self.client),
                probe_pihole(self.pihole),
                probe_home_assistant(self.client),
                asyncio.to_thread(probe_host),
            )
            self.cached = {"generated_at": utc_now(), "services": list(services)}
            self.cached_at = time.monotonic()
            return self.cached

    async def close(self) -> None:
        await self.pihole.logout()
        await self.client.aclose()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.aggregator = Aggregator()
    try:
        yield
    finally:
        await app.state.aggregator.close()


app = FastAPI(title="Homelab dashboard", lifespan=lifespan, docs_url=None, redoc_url=None)


@app.get("/api/status")
async def api_status() -> JSONResponse:
    payload = await app.state.aggregator.collect()
    return JSONResponse(payload, headers={"Cache-Control": "no-store"})


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-cache"})


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
