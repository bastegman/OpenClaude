#!/usr/bin/env python3
"""OpenClaude 3.0 — Main daemon.

Production-grade: SQLite state, cron expressions, retry logic, vector reindex.

Features:
- Reads scheduled tasks from schedules.json (croniter expressions)
- SQLite state persistence — tasks survive restarts
- Retry with exponential backoff for Claude invocations
- Hourly memory vector reindex (ChromaDB)
- In-flight guard to prevent concurrent Claude invocations

Run via launchd or manually: python3 scripts/daemon.py
"""
import json
import os
import signal
import sqlite3
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    REPO_ROOT, LOGS_DIR, HEALTH_FILE,
    HEARTBEAT_INTERVAL_SECONDS,
    CLAUDE_BIN, DAILY_DIR,
)
from heartbeat import run_all_checks

LOG_FILE = LOGS_DIR / "daemon.jsonl"
DB_FILE = LOGS_DIR / "daemon.db"
SCHEDULES_FILE = REPO_ROOT / "schedules.json"


# --- Logging ---
def log(level: str, msg: str, **extra):
    entry = {"ts": datetime.now().isoformat(), "level": level, "msg": msg, **extra}
    try:
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


# --- SQLite state ---
def get_db() -> sqlite3.Connection:
    CHROMA_DIR = LOGS_DIR / "chromadb"
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_FILE))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scheduled_tasks (
            run_key TEXT PRIMARY KEY,
            task_name TEXT NOT NULL,
            executed_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def make_run_key(task_name: str, cron_expr: str) -> str:
    """Unique key for a task+cron in the current period."""
    from croniter import croniter
    now = datetime.now()
    # Use the previous fire time as the period key
    prev = croniter(cron_expr, now).get_prev(datetime)
    return f"{task_name}::{prev.strftime('%Y-%m-%dT%H:%M')}"


def already_ran(conn: sqlite3.Connection, run_key: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM scheduled_tasks WHERE run_key = ?", (run_key,)
    ).fetchone()
    return row is not None


def mark_ran(conn: sqlite3.Connection, run_key: str, task_name: str):
    conn.execute(
        "INSERT OR REPLACE INTO scheduled_tasks (run_key, task_name, executed_at) VALUES (?, ?, ?)",
        (run_key, task_name, datetime.now().isoformat())
    )
    conn.commit()


# --- Health file ---
def write_health():
    data = {"last_heartbeat": datetime.now().isoformat(), "pid": str(os.getpid())}
    try:
        HEALTH_FILE.write_text(json.dumps(data), encoding="utf-8")
    except Exception:
        pass


# --- Claude invocation with retry ---
def invoke_claude(prompt: str, timeout: int = 120, max_retries: int = 2) -> str | None:
    delays = [0, 60, 300]
    for attempt in range(max_retries + 1):
        if attempt > 0:
            wait = delays[min(attempt, len(delays) - 1)]
            log("info", f"Retry {attempt}/{max_retries} in {wait}s", prompt_preview=prompt[:60])
            time.sleep(wait)
        try:
            result = subprocess.run(
                [CLAUDE_BIN, "--print", "-p", prompt],
                capture_output=True, text=True,
                cwd=str(REPO_ROOT), timeout=timeout,
            )
            if result.returncode == 0:
                log("info", "Claude invocation succeeded", attempt=attempt, prompt_preview=prompt[:80])
                return result.stdout
            else:
                log("warning", f"Claude returned non-zero (attempt {attempt})",
                    returncode=result.returncode, stderr=result.stderr[:200])
        except subprocess.TimeoutExpired:
            log("error", f"Claude timed out (attempt {attempt})", timeout=timeout)
        except FileNotFoundError:
            log("error", f"Claude binary not found: {CLAUDE_BIN}")
            return None
        except Exception as e:
            log("error", f"Claude exception (attempt {attempt}): {e}")
    log("error", "All retries failed", prompt_preview=prompt[:80])
    return None


# --- Memory vector reindex ---
def reindex_memory():
    try:
        result = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "memory_vector.py"), "--index"],
            capture_output=True, text=True, cwd=str(REPO_ROOT), timeout=120,
        )
        if result.returncode == 0:
            log("info", "Memory vector reindex OK", output=result.stdout.strip()[:100])
        else:
            log("warning", "Memory vector reindex failed", stderr=result.stderr[:200])
    except Exception as e:
        log("error", f"Memory vector reindex exception: {e}")


# --- Ensure daily file ---
def ensure_daily():
    today = datetime.now().strftime("%Y-%m-%d")
    path = DAILY_DIR / f"{today}.md"
    if not path.exists():
        path.write_text(
            f"# {today}\n\n## Prioridades\n- [ ]\n\n## Trabajo realizado\n\n"
            f"## Decisiones tomadas\n\n## Pendientes para manana\n",
            encoding="utf-8",
        )
        log("info", f"Created daily: {today}.md")


# --- Load schedules ---
def load_schedules() -> list[dict]:
    if not SCHEDULES_FILE.exists():
        return []
    try:
        data = json.loads(SCHEDULES_FILE.read_text(encoding="utf-8"))
        return [t for t in data.get("tasks", []) if t.get("enabled", True)]
    except Exception as e:
        log("error", f"Failed to load schedules.json: {e}")
        return []


# --- Check scheduled tasks using croniter ---
def check_scheduled_tasks(conn: sqlite3.Connection) -> int:
    """Run any scheduled tasks that are due. Returns number of Claude
    (non-internal) invocations fired this call, so the caller can tell
    whether the current slot is 'occupied' by a recurring task."""
    from croniter import croniter
    schedules = load_schedules()
    now = datetime.now()
    claude_fired = 0

    for task in schedules:
        name = task["name"]
        cron_expr = task.get("cron", "")
        if not cron_expr:
            continue

        try:
            cron = croniter(cron_expr, now)
            prev_fire = cron.get_prev(datetime)
            # Fire if we're within 90s of the previous scheduled time
            seconds_since = (now - prev_fire).total_seconds()
            if seconds_since > 90:
                continue
        except Exception as e:
            log("error", f"Bad cron for {name}: {cron_expr} — {e}")
            continue

        run_key = make_run_key(name, cron_expr)
        if already_ran(conn, run_key):
            continue

        mark_ran(conn, run_key, name)
        log("info", f"Running scheduled task: {name}", cron=cron_expr)

        # Internal tasks (non-Claude)
        if task.get("_internal") == "memory_vector_reindex":
            reindex_memory()
            continue

        # Claude invocation tasks
        prompt = task.get("prompt")
        if prompt:
            invoke_claude(prompt, timeout=task.get("timeout", 120))
            claude_fired += 1

    return claude_fired


# --- Deep autonomous work (heartbeat, slot libre) ---
def load_deep_work_config() -> dict:
    """Read the deep_work block from schedules.json. Absent/disabled => off."""
    if not SCHEDULES_FILE.exists():
        return {"enabled": False}
    try:
        data = json.loads(SCHEDULES_FILE.read_text(encoding="utf-8"))
        return data.get("deep_work", {"enabled": False})
    except Exception as e:
        log("error", f"Failed to load deep_work config: {e}")
        return {"enabled": False}


def hours_since_last_deep_work(conn: sqlite3.Connection) -> float | None:
    """Hours since the last autonomous deep-work run, or None if never."""
    row = conn.execute(
        "SELECT MAX(executed_at) FROM scheduled_tasks WHERE task_name = ?",
        ("deep-work-autonomous",),
    ).fetchone()
    if not row or not row[0]:
        return None
    try:
        last = datetime.fromisoformat(row[0])
        return (datetime.now() - last).total_seconds() / 3600
    except Exception:
        return None


def maybe_run_deep_work(conn: sqlite3.Connection, last_scheduled_claude: float) -> bool:
    """Fire one bounded deep-work cycle if the slot is free and cost budget allows.
    Returns True if a deep-work invocation was made. Cost-aware and reversible:
    fully gated by the deep_work block in schedules.json (enabled:false => no-op)."""
    cfg = load_deep_work_config()
    if not cfg.get("enabled"):
        return False

    now = datetime.now()

    # Active-hours window (avoid overnight Opus burn)
    active = cfg.get("active_hours", [8, 23])
    try:
        start_h, end_h = int(active[0]), int(active[1])
        if not (start_h <= now.hour <= end_h):
            return False
    except Exception:
        pass

    # Slot must be free: no recurring Claude task fired in the last 10 minutes
    if last_scheduled_claude and (time.time() - last_scheduled_claude) < 600:
        log("info", "Deep-work skipped — slot occupied by recurring task")
        return False

    # Cost guard: minimum interval since last deep-work run
    min_interval = float(cfg.get("min_interval_hours", 4))
    since = hours_since_last_deep_work(conn)
    if since is not None and since < min_interval:
        return False

    prompt = cfg.get("prompt")
    if not prompt:
        return False

    run_key = f"deep-work::{now.strftime('%Y-%m-%dT%H:%M')}"
    if already_ran(conn, run_key):
        return False

    mark_ran(conn, run_key, "deep-work-autonomous")
    log("info", "Running autonomous deep-work cycle (slot free)",
        min_interval_hours=min_interval)
    invoke_claude(prompt, timeout=int(cfg.get("timeout", 900)))
    return True


# --- Main loop ---
_running = True


def _shutdown(signum, frame):
    global _running
    log("info", f"Signal {signum} received, shutting down")
    _running = False


signal.signal(signal.SIGTERM, _shutdown)
signal.signal(signal.SIGINT, _shutdown)


def main():
    conn = get_db()
    pid = os.getpid()
    log("info", "OpenClaude 3.0 daemon started", pid=pid, schedules=str(SCHEDULES_FILE))
    print(f"OpenClaude 3.0 daemon started (PID {pid})")

    last_heartbeat = 0
    last_scheduled_claude = 0.0
    invocation_in_flight = False

    while _running:
        try:
            write_health()
            ensure_daily()
            if check_scheduled_tasks(conn) > 0:
                last_scheduled_claude = time.time()

            now = time.time()
            if now - last_heartbeat >= HEARTBEAT_INTERVAL_SECONDS:
                last_heartbeat = now
                if invocation_in_flight:
                    log("warning", "Skipping heartbeat — invocation in flight")
                else:
                    result = run_all_checks()
                    status_file = REPO_ROOT / "heartbeat-status.json"
                    status_file.write_text(
                        json.dumps(result, indent=2, ensure_ascii=False),
                        encoding="utf-8",
                    )
                    if not result["all_ok"]:
                        issues = []
                        if not result["git"]["ok"]:
                            issues.append(
                                f"Git: {result['git']['uncommitted']} uncommitted, "
                                f"{result['git']['unpushed']} unpushed"
                            )
                        if not result["memory"]["ok"]:
                            issues.append(
                                f"Memory: {'missing' if not result['memory']['daily_exists'] else 'stale'}"
                            )
                        if issues:
                            invocation_in_flight = True
                            invoke_claude(
                                f"Heartbeat detected: {'; '.join(issues)}. "
                                "Review heartbeat-status.json, understand the root cause "
                                "(not just the symptom) and fix it in a verified way. "
                                "GUARDRAIL: no irreversible external actions "
                                "(emails/posts/deploys) unless the user explicitly requested them. "
                                "If it is not urgent, update the daily with what was done.",
                                timeout=240
                            )
                            invocation_in_flight = False
                    else:
                        log("info", "Heartbeat OK")
                        # Slot libre y sin anomalias: trabajo profundo autonomo
                        # (cost-aware, gated por schedules.json -> deep_work).
                        if not invocation_in_flight:
                            invocation_in_flight = True
                            try:
                                maybe_run_deep_work(conn, last_scheduled_claude)
                            finally:
                                invocation_in_flight = False

        except Exception as e:
            log("error", f"Main loop exception: {e}")
            invocation_in_flight = False

        for _ in range(60):
            if not _running:
                break
            time.sleep(1)

    log("info", "Daemon stopped")
    conn.close()


if __name__ == "__main__":
    main()
