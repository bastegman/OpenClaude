#!/usr/bin/env python3
"""OpenClaude v2.0 — Health check / watchdog.

Monitors the daemon itself. Can be run independently (e.g., via a separate launchd job)
to verify the daemon is alive and functioning.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

from config import HEALTH_FILE, LOGS_DIR, MAX_LOG_SIZE_MB


def check_daemon_alive() -> dict:
    """Check if daemon has written a health heartbeat recently."""
    result = {"alive": False, "last_seen": None, "error": None}
    try:
        if HEALTH_FILE.exists():
            data = json.loads(HEALTH_FILE.read_text(encoding="utf-8"))
            last = datetime.fromisoformat(data.get("last_heartbeat", ""))
            result["last_seen"] = last.isoformat()
            # Daemon should write health every interval; allow 2x grace
            if datetime.now() - last < timedelta(hours=3):
                result["alive"] = True
        else:
            result["error"] = "Health file not found — daemon may never have started"
    except Exception as e:
        result["error"] = str(e)
    return result


def check_log_sizes() -> dict:
    """Check if any log files are too large and need rotation."""
    result = {"ok": True, "oversized": []}
    try:
        for f in LOGS_DIR.glob("*"):
            if f.is_file():
                size_mb = f.stat().st_size / (1024 * 1024)
                if size_mb > MAX_LOG_SIZE_MB:
                    result["oversized"].append({"file": str(f.name), "size_mb": round(size_mb, 1)})
                    result["ok"] = False
    except Exception as e:
        result["error"] = str(e)
        result["ok"] = False
    return result


def rotate_logs():
    """Rotate oversized log files (rename to .old, start fresh)."""
    for f in LOGS_DIR.glob("*.jsonl"):
        if f.is_file() and f.stat().st_size > MAX_LOG_SIZE_MB * 1024 * 1024:
            old = f.with_suffix(f".{datetime.now().strftime('%Y%m%d')}.old")
            f.rename(old)
            print(f"Rotated {f.name} → {old.name}")


def run_health_check() -> dict:
    """Full health check of the daemon and logs."""
    daemon = check_daemon_alive()
    logs = check_log_sizes()
    return {
        "ts": datetime.now().isoformat(),
        "daemon": daemon,
        "logs": logs,
        "healthy": daemon["alive"] and logs["ok"],
    }


if __name__ == "__main__":
    if "--rotate" in sys.argv:
        rotate_logs()
    else:
        result = run_health_check()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if not result["healthy"]:
            sys.exit(1)
