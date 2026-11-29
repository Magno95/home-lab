"use strict";

const REFRESH_MS = 10_000;
const ORDER = ["ajax", "tapo", "pihole", "ha", "host"];

const grid = document.getElementById("grid");
const subtitle = document.getElementById("subtitle");
const overall = document.getElementById("overall");
const banner = document.getElementById("banner");
const refreshBtn = document.getElementById("refresh");

let timer = null;
let lastOk = null;

// ------------------------------------------------------------------ helpers

const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const num = (value, digits = 0) =>
  value == null || Number.isNaN(Number(value))
    ? "—"
    : Number(value).toLocaleString("it-IT", { maximumFractionDigits: digits, minimumFractionDigits: digits });

const bytes = (value) => {
  if (value == null) return "—";
  const units = ["B", "KB", "MB", "GB", "TB"];
  let v = value, i = 0;
  while (v >= 1024 && i < units.length - 1) { v /= 1024; i++; }
  return `${v.toLocaleString("it-IT", { maximumFractionDigits: v < 10 ? 1 : 0 })} ${units[i]}`;
};

function toDate(value) {
  if (value == null) return null;
  if (typeof value === "number") return new Date(value * 1000);
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? null : d;
}

function ago(value) {
  const d = toDate(value);
  if (!d) return "—";
  const s = Math.round((Date.now() - d.getTime()) / 1000);
  if (s < 5) return "adesso";
  if (s < 60) return `${s} s fa`;
  if (s < 3600) return `${Math.round(s / 60)} min fa`;
  if (s < 86400) return `${Math.round(s / 3600)} h fa`;
  return `${Math.round(s / 86400)} g fa`;
}

function duration(seconds) {
  if (seconds == null) return "—";
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  if (d) return `${d} g ${h} h`;
  if (h) return `${h} h ${m} min`;
  return `${m} min`;
}

const clock = (d) => d.toLocaleTimeString("it-IT", { hour: "2-digit", minute: "2-digit", second: "2-digit" });

const row = (label, value, cls = "") =>
  `<div class="row"><dt>${esc(label)}</dt><dd class="${cls}">${value}</dd></div>`;

const stat = (label, value) =>
  `<div class="stat"><div class="stat-label">${esc(label)}</div><div class="stat-value">${value}</div></div>`;

const chip = (text, cls = "") => `<span class="chip ${cls}">${esc(text)}</span>`;

function bar(percent) {
  if (percent == null) return "";
  const p = Math.max(0, Math.min(100, percent));
  const cls = p > 90 ? "down" : p > 80 ? "warn" : "";
  return `<div class="bar"><span class="${cls}" style="width:${p.toFixed(1)}%"></span></div>`;
}

// ------------------------------------------------------------------ renderers

const AJAX_TONE = { disarmed: "ok", armed_away: "down", armed_night: "night", unknown: "idle" };
const CONFIDENCE = { live: ["affidabile", "ok"], stale: ["datato", "warn"], cached: ["da cache", "warn"], unknown: ["sconosciuto", ""] };
const LINK = { up: ["hub collegato", "ok"], degraded: ["hub degradato", "warn"], down: ["hub scollegato", "down"], never_seen: ["hub mai visto", "warn"] };

function renderAjax(d) {
  const [confText, confCls] = CONFIDENCE[d.confidence] || [d.confidence || "—", ""];
  const [linkText, linkCls] = LINK[d.link_status] || [d.link_status || "—", ""];
  const lastKnown = d.last_known || {};
  const hasIssues = d.naks || d.parse_errors || d.rejected_peers;
  const skew = d.clock_skew_seconds;
  return `
    <div class="hero ${AJAX_TONE[d.state] || "idle"}">
      <div>
        <div class="hero-label">Stato impianto</div>
        <div class="hero-value">${esc(d.state_label)}</div>
      </div>
      <div class="chips">${chip(confText, confCls)}${chip(linkText, linkCls)}</div>
    </div>
    <dl class="rows">
      ${row("Ultimo evento", esc(ago(d.last_frame_at)))}
      ${row("Ultimo test periodico", esc(ago(d.last_heartbeat_at)))}
      ${d.state === "unknown" && lastKnown.state && lastKnown.state !== "unknown"
        ? row("Ultimo stato noto", `${esc(lastKnown.state)} · ${esc(ago(lastKnown.at))}`) : ""}
      ${row("Frame ricevuti", `${num(d.frames)}${hasIssues ? ` · NAK ${num(d.naks)} · errori ${num(d.parse_errors)} · rifiutati ${num(d.rejected_peers)}` : ""}`, hasIssues ? "warn" : "")}
      ${d.unmapped_codes?.length ? row("Codici non mappati", esc(d.unmapped_codes.join(", ")), "warn") : ""}
      ${skew != null ? row("Scarto orologio hub", `${num(skew)} s`, Math.abs(skew) > 60 ? "warn" : "") : ""}
    </dl>`;
}

const MODE = { home: ["Home", "ok"], away: ["Away", "down"], night: ["Night", "night"] };
const CAM_STATUS = { ok: "ok", partial: "warn", failed: "down" };
const AJAX_LINK = {
  live: ["segue Ajax", "ok"],
  waiting: ["in attesa di Ajax", "warn"],
  waiting_for_live_state: ["attende stato Ajax", "warn"],
  waiting_for_camera_operation: ["operazione in corso", "warn"],
  unavailable: ["Ajax irraggiungibile", "down"],
  disabled: ["automazione spenta", ""],
};

function renderTapo(d) {
  const [modeText, modeCls] = MODE[d.desired_mode] || ["Nessun profilo", "idle"];
  const [ajaxText, ajaxCls] = AJAX_LINK[d.ajax_status] || [d.ajax_status || "—", ""];
  const pending = new Set(d.pending || []);
  const unconfirmed = new Set(d.privacy_unconfirmed || []);
  const cams = (d.cameras || []).map((c) => {
    const state = unconfirmed.has(c.name) ? "down" : pending.has(c.name) ? "warn" : CAM_STATUS[c.status] || "";
    const bits = [];
    if (pending.has(c.name)) bits.push("in attesa");
    if (unconfirmed.has(c.name)) bits.push("privacy da verificare");
    if (c.privacy === true) bits.push("privacy");
    else if (c.privacy === false) bits.push("attiva");
    if (c.notifications === true) bits.push("notifiche on");
    return `<li><span class="name"><span class="mini-dot ${state}"></span>${esc(c.name)}</span><span class="val">${esc(bits.join(" · "))}</span></li>`;
  }).join("");
  const extraPending = [...pending].filter((p) => !(d.cameras || []).some((c) => c.name === p));
  return `
    <div class="hero ${modeCls}">
      <div>
        <div class="hero-label">Profilo telecamere</div>
        <div class="hero-value">${esc(modeText)}</div>
      </div>
      <div class="chips">${chip(ajaxText, ajaxCls)}</div>
    </div>
    ${cams ? `<div><p class="section-title">Telecamere</p><ul class="list">${cams}</ul></div>`
           : `<p class="note">${num(d.configured_cameras)} telecamere configurate · nessun profilo applicato da quando il servizio è partito.</p>`}
    <dl class="rows">
      ${row("Ultimo cambio profilo", esc(ago(d.last_operation_at)))}
      ${extraPending.length ? row("In attesa", esc(extraPending.join(", ")), "warn") : ""}
    </dl>`;
}

function renderPihole(d) {
  const on = d.blocking === "enabled";
  const blockLabel = on ? "Attivo" : d.blocking === "disabled" ? "Disattivato" : d.blocking;
  const timer = d.blocking_timer ? chip(`riattiva tra ${duration(d.blocking_timer)}`, "warn") : "";
  const top = (d.top_blocked || []).map((t) =>
    `<li><span class="name mono">${esc(t.domain)}</span><span class="val">${num(t.count)}</span></li>`).join("");
  const versions = Object.entries(d.versions || {}).map(([k, v]) => `${k} ${v}`).join(" · ");
  return `
    <div class="hero ${on ? "ok" : "warn"}">
      <div>
        <div class="hero-label">Blocco pubblicità</div>
        <div class="hero-value">${esc(blockLabel)}</div>
      </div>
      <div class="chips">${timer}</div>
    </div>
    <div class="stats">
      ${stat("Query (24 h)", num(d.queries_total))}
      ${stat("Bloccate", `${num(d.queries_blocked)} <small>${num(d.percent_blocked, 1)}%</small>`)}
      ${stat("Domini in lista", num(d.domains_on_lists))}
      ${stat("Client attivi", num(d.clients_active))}
    </div>
    ${top ? `<div><p class="section-title">Più bloccati</p><ul class="list">${top}</ul></div>` : ""}
    <dl class="rows">
      ${row("Liste aggiornate", esc(ago(d.gravity_last_update)), d.gravity_last_update && Date.now() / 1000 - d.gravity_last_update > 8 * 86400 ? "warn" : "")}
      ${versions ? row("Versioni", esc(versions)) : ""}
      ${d.updates?.length ? row("Aggiornamenti", esc(d.updates.join(", ")), "warn") : ""}
    </dl>`;
}

function renderHa(d) {
  const people = (d.people || []).map((p) =>
    chip(`${p.name} · ${p.home ? "a casa" : p.state === "not_home" ? "fuori" : p.state}`, p.home ? "ok" : "")).join("");
  const updates = (d.updates || []).map((u) =>
    `<li><span class="name">${esc(u.name)}</span><span class="val">${esc(u.installed || "")} → ${esc(u.latest || "")}</span></li>`).join("");
  const unavailable = (d.unavailable || []).map((n) => `<li><span class="name">${esc(n)}</span></li>`).join("");
  return `
    <div class="hero ${d.state === "RUNNING" ? "ok" : "warn"}">
      <div>
        <div class="hero-label">${esc(d.location_name || "Home Assistant")}</div>
        <div class="hero-value">${d.state === "RUNNING" ? "In esecuzione" : esc(d.state || "—")}</div>
      </div>
      <div class="chips">${chip(`v${d.version || "?"}`)}</div>
    </div>
    <div class="stats">
      ${stat("Entità", num(d.entities))}
      ${stat("Non disponibili", num(d.unavailable_count))}
    </div>
    ${people ? `<div><p class="section-title">Persone</p><div class="chips" style="justify-content:flex-start">${people}</div></div>` : ""}
    ${updates ? `<div><p class="section-title">Aggiornamenti disponibili</p><ul class="list">${updates}</ul></div>` : ""}
    ${unavailable ? `<details><summary>Entità non disponibili${d.unavailable_count > (d.unavailable || []).length ? ` (prime ${d.unavailable.length})` : ""}</summary><ul class="list">${unavailable}</ul></details>` : ""}`;
}

function renderHost(d) {
  const [l1, l5, l15] = d.load || [];
  return `
    <div class="stats">
      ${stat("Acceso da", esc(duration(d.uptime_seconds)))}
      ${stat("Carico (1 min)", `${num(l1, 2)} <small>su ${num(d.cpus)} core</small>`)}
    </div>
    <dl class="rows">${row("Carico 5 / 15 min", `${num(l5, 2)} / ${num(l15, 2)}`)}</dl>
    <div>
      ${row("RAM", `${bytes(d.mem_used)} di ${bytes(d.mem_total)} · ${num(d.mem_percent)}%`)}
      ${bar(d.mem_percent)}
    </div>
    <div>
      ${row("Disco", `${bytes(d.disk_used)} di ${bytes(d.disk_total)} · ${num(d.disk_percent)}%`)}
      ${bar(d.disk_percent)}
    </div>`;
}

const HINTS = {
  pihole: "Controlla PIHOLE_PASSWORD nel file .env della dashboard, poi riavvia con docker compose up -d.",
  ha: "HA risponde. Per versione, entità e aggiornamenti crea un token (Profilo › Sicurezza › Token di accesso a lunga durata) e mettilo in HA_TOKEN.",
};

const RENDERERS = { ajax: renderAjax, tapo: renderTapo, pihole: renderPihole, ha: renderHa, host: renderHost };

function renderCard(s) {
  const hasData = s.data && Object.keys(s.data).length > 0;
  let body;
  if (hasData && RENDERERS[s.id]) {
    try { body = RENDERERS[s.id](s.data); } catch (err) { console.error(s.id, err); body = `<p class="note err">Errore di visualizzazione</p>`; }
  } else if (s.status === "down") {
    body = `<p class="note err">${esc(s.error || "Non raggiungibile")}. Controlla il container con <code>docker ps</code>.</p>`;
  } else {
    body = `<p class="note">${esc(HINTS[s.id] || s.summary)}</p>`;
  }
  const link = s.link ? `<a class="card-link" href="${esc(s.link)}" target="_blank" rel="noopener">Apri ↗</a>` : "";
  const latency = s.latency_ms != null ? `<span class="latency">${num(s.latency_ms)} ms</span>` : "";
  return `
    <article class="card" data-id="${esc(s.id)}">
      <div class="card-head">
        <span class="dot ${esc(s.status)}" title="${esc(s.status)}"></span>
        <div class="card-title"><h2>${esc(s.name)}</h2><p>${esc(s.summary)}</p></div>
        ${latency}${link}
      </div>
      <div class="card-body">${body}</div>
    </article>`;
}

function render(payload) {
  const services = [...payload.services].sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id));
  // Mantiene aperti i <details> che l'utente ha espanso fra un refresh e l'altro.
  const open = new Set([...grid.querySelectorAll("details[open]")].map((el) => el.closest(".card")?.dataset.id));
  grid.innerHTML = services.map(renderCard).join("");
  open.forEach((id) => grid.querySelector(`.card[data-id="${id}"] details`)?.setAttribute("open", ""));

  const counted = services.filter((s) => s.status !== "unconfigured");
  const ok = counted.filter((s) => s.status === "ok").length;
  const down = counted.some((s) => s.status === "down");
  overall.hidden = false;
  overall.className = `overall ${down ? "down" : ok < counted.length ? "warn" : ""}`;
  overall.textContent = ok === counted.length ? "Tutto ok" : `${ok} di ${counted.length} ok`;
  document.title = ok === counted.length ? "Homelab" : `(${counted.length - ok}) Homelab`;
}

// ------------------------------------------------------------------ loop

async function refresh() {
  clearTimeout(timer);
  refreshBtn.classList.add("spin");
  try {
    const response = await fetch("/api/status", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const payload = await response.json();
    render(payload);
    lastOk = new Date();
    banner.hidden = true;
  } catch (err) {
    banner.hidden = false;
    banner.textContent = `Dashboard non raggiungibile (${err.message}). ${lastOk ? `Dati delle ${clock(lastOk)}.` : ""}`;
  } finally {
    refreshBtn.classList.remove("spin");
    subtitle.textContent = lastOk ? `VM docker · aggiornato alle ${clock(lastOk)}` : "In attesa dei dati…";
    if (!document.hidden) timer = setTimeout(refresh, REFRESH_MS);
  }
}

refreshBtn.addEventListener("click", refresh);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) clearTimeout(timer);
  else refresh();
});

grid.innerHTML = ORDER.slice(0, 4).map(() => `<div class="card skeleton"></div>`).join("");
refresh();
