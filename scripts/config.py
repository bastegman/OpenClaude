#!/usr/bin/env python3
"""OpenClaude 3.0 — Configuration loader.

Reads settings from .env and provides paths/constants to all other scripts.
Automatically loads .env from repo root so the daemon works under launchd.
"""
import os
from pathlib import Path
from datetime import datetime

# --- Paths ---
REPO_ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = REPO_ROOT / "memory"
DAILY_DIR = MEMORY_DIR / "daily"
LOGS_DIR = REPO_ROOT / "logs"
SCRIPTS_DIR = REPO_ROOT / "scripts"

# Ensure runtime dirs exist
DAILY_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# --- Auto-load .env from repo root (for launchd which doesn't source shell) ---
_env_file = REPO_ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            # Handle `export KEY=VALUE` and `KEY=VALUE` formats
            line = line.removeprefix("export").strip()
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:  # Don't override existing env
                os.environ[key] = value

# --- Schedule ---
HEARTBEAT_INTERVAL_SECONDS = 3600  # 1 hour
MEMORY_FLUSH_HOUR = 7
MEMORY_FLUSH_MINUTE = 0

# --- Notifications (optional messaging channel) ---
NOTIFY_BOT_TOKEN = os.environ.get("NOTIFY_BOT_TOKEN", "")
NOTIFY_USER_ID = os.environ.get("NOTIFY_USER_ID", "")

# --- Claude CLI binary ---
# Override with the CLAUDE_BIN env var if the binary is not on PATH.
CLAUDE_BIN = os.environ.get("CLAUDE_BIN", "claude")

# --- Health ---
HEALTH_FILE = LOGS_DIR / "health.json"
MAX_LOG_SIZE_MB = 50  # rotate logs beyond this

# --- Helpers ---
def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def daily_path(date_str: str | None = None) -> Path:
    return DAILY_DIR / f"{date_str or today_str()}.md"

def log_path(name: str) -> Path:
    return LOGS_DIR / f"{name}.jsonl"
