#!/usr/bin/env python3
"""One extended SMART test with a saved result and temporary read-only keepalive."""
import datetime
import fcntl
import json
import os
import pathlib
import subprocess
import sys
import time

UUID = "7162e160-d161-4f33-9ab3-d8544abf421a"
SERIAL = "Z7EUSCT7S"
STATE = pathlib.Path("/var/lib/homelab/hdd-smart-test.json")


def device():
    part = os.path.realpath("/dev/disk/by-uuid/" + UUID)
    parent = subprocess.check_output(["lsblk", "-nro", "PKNAME", part], text=True).strip()
    disk = "/dev/" + parent
    serial = subprocess.check_output(["lsblk", "-dnro", "SERIAL", disk], text=True).strip()
    if not parent or serial != SERIAL:
        raise RuntimeError("Disk identity does not match the configured backup HDD")
    return disk


def smart(disk):
    result = subprocess.run(["smartctl", "-j", "-a", disk], capture_output=True, text=True)
    data = json.loads(result.stdout)
    # SMART exit status also carries historical health/error bits.
    if result.returncode & 7 or data.get("serial_number") != SERIAL:
        raise RuntimeError("SMART command failed or returned an unexpected disk")
    return data


def save(state):
    state["updated_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    temporary = STATE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2) + "\n")
    temporary.replace(STATE)


def main():
    os.umask(0o077)
    STATE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = open("/run/lock/homelab-hdd-smart-test.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    disk = device()
    initial = smart(disk)
    status = initial["ata_smart_data"]["self_test"]["status"]
    if status["value"] & 0xF0 == 0xF0:
        raise RuntimeError("A SMART self-test is already running")
    minutes = initial["ata_smart_data"]["self_test"]["polling_minutes"]["extended"]
    started = datetime.datetime.now().astimezone()
    state = {
        "serial": SERIAL,
        "uuid": UUID,
        "status": "starting",
        "started_at": started.isoformat(timespec="seconds"),
        "estimated_completion": (started + datetime.timedelta(minutes=minutes)).isoformat(timespec="seconds"),
        "keepalive": "One direct 4 KiB read every 60 seconds during this test only",
    }
    save(state)
    try:
        result = subprocess.run(["smartctl", "-t", "long", disk], capture_output=True, text=True)
        state["start_output"] = result.stdout.strip()
        if result.returncode != 0:
            raise RuntimeError("Could not start the extended self-test: " + result.stderr.strip())
        state["status"] = "running"
        save(state)
        print(json.dumps(state), flush=True)
        deadline = time.monotonic() + (minutes + 60) * 60
        time.sleep(10)
        while time.monotonic() < deadline:
            disk = device()
            current = smart(disk)
            status = current["ata_smart_data"]["self_test"]["status"]
            state["smart_status"] = status
            state["health_passed"] = current.get("smart_status", {}).get("passed")
            state["self_test_log"] = current.get("ata_smart_self_test_log", {}).get("standard", {}).get("table", [])[:3]
            if status["value"] & 0xF0 != 0xF0:
                latest = state["self_test_log"][0] if state["self_test_log"] else {}
                extended = latest.get("type", {}).get("value") == 2
                passed = latest.get("status", {}).get("passed") is True
                state["status"] = "passed" if status["value"] == 0 and extended and passed else "failed_or_interrupted"
                save(state)
                print(json.dumps(state), flush=True)
                return 0 if state["status"] == "passed" else 1
            save(state)
            # Read only; O_DIRECT ensures a real USB read rather than a cache hit.
            # This prevents an enclosure idle timer from interrupting the retry.
            subprocess.run(["dd", "if=" + disk, "of=/dev/null", "bs=4096", "count=1", "iflag=direct", "status=none"], check=True)
            time.sleep(60)
        raise RuntimeError("The test exceeded its estimated duration by more than 60 minutes")
    except Exception as error:
        state["status"] = "error"
        state["error"] = str(error)
        save(state)
        print(json.dumps(state), flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
