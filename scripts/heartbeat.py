#!/usr/bin/env python3
"""OpenClaude v2.0 — Heartbeat checks (Python puro, sin Claude).

Verifica estado mecanico del workspace. Retorna un dict con resultados.
Solo el daemon decide si invocar Claude basandose en estos resultados.
"""
import subprocess
import json
from datetime import datetime, timedelta
from pathlib import Path

from config import REPO_ROOT, MEMORY_DIR, DAILY_DIR, LOGS_DIR, daily_path, today_str


def check_git_status() -> dict:
    """Check for uncommitted or unpushed changes."""
    result = {"ok": True, "uncommitted": 0, "unpushed": 0, "error": None}
    try:
        # Uncommitted changes
        out = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True, cwd=str(REPO_ROOT), timeout=10
        )
        lines = [l for l in out.stdout.strip().splitlines() if l.strip()]
        result["uncommitted"] = len(lines)

        # Unpushed commits
        out2 = subprocess.run(
            ["git", "log", "--oneline", "@{u}..HEAD"],
            capture_output=True, text=True, cwd=str(REPO_ROOT), timeout=10
        )
        unpushed = [l for l in out2.stdout.strip().splitlines() if l.strip()]
        result["unpushed"] = len(unpushed)

        if result["uncommitted"] > 10 or result["unpushed"] > 5:
            result["ok"] = False
    except Exception as e:
        result["error"] = str(e)
        result["ok"] = False
    return result


def check_memory_freshness() -> dict:
    """Check if today's daily exists and was updated recently."""
    result = {"ok": True, "daily_exists": False, "hours_since_update": None, "error": None}
    try:
        path = daily_path()
        if path.exists():
            result["daily_exists"] = True
            mtime = datetime.fromtimestamp(path.stat().st_mtime)
            delta = datetime.now() - mtime
            result["hours_since_update"] = round(delta.total_seconds() / 3600, 1)
            if result["hours_since_update"] > 8:
                result["ok"] = False
        else:
            result["daily_exists"] = False
            result["ok"] = False
    except Exception as e:
        result["error"] = str(e)
        result["ok"] = False
    return result


def check_logs_health() -> dict:
    """Check for recent errors in daemon logs."""
    result = {"ok": True, "recent_errors": 0, "error": None}
    try:
        log_file = LOGS_DIR / "daemon.jsonl"
        if log_file.exists():
            cutoff = datetime.now() - timedelta(hours=2)
            errors = 0
            for line in log_file.read_text(encoding="utf-8").splitlines()[-100:]:
                try:
                    entry = json.loads(line)
                    ts = datetime.fromisoformat(entry.get("ts", ""))
                    if ts > cutoff and entry.get("level") == "error":
                        errors += 1
                except (json.JSONDecodeError, ValueError):
                    continue
            result["recent_errors"] = errors
            if errors > 5:
                result["ok"] = False
    except Exception as e:
        result["error"] = str(e)
        result["ok"] = False
    return result


def run_all_checks() -> dict:
    """Run all heartbeat checks and return aggregated result."""
    ts = datetime.now().isoformat()
    git = check_git_status()
    memory = check_memory_freshness()
    logs = check_logs_health()

    all_ok = git["ok"] and memory["ok"] and logs["ok"]

    return {
        "ts": ts,
        "all_ok": all_ok,
        "git": git,
        "memory": memory,
        "logs": logs,
    }


if __name__ == "__main__":
    result = run_all_checks()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    # Write status file for Claude to read
    status_file = REPO_ROOT / "heartbeat-status.json"
    status_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
