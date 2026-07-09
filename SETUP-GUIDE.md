# Setup Guide

A step-by-step guide to running OpenClaude locally.

## 1. Prerequisites

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) installed and authenticated
- Python 3.10+
- macOS if you want the launchd daemon installer (the daemon is cross-platform; adapt the service wrapper for Linux/systemd)

## 2. Configure

```bash
cp .env.example .env
cp .mcp.example.json .mcp.json
cp memory/USER.md.example memory/USER.md
cp schedules.example.json schedules.json
```

- **`.env`** — fill in only the API keys for the tools you actually use. Everything is optional; the framework runs with none of them.
- **`.mcp.json`** — enable the MCP servers you want. Remove the rest. Credentials are read from environment variables — never hardcode a token here.
- **`memory/USER.md`** — your profile. It is git-ignored, so it never gets committed.
- **`schedules.json`** — your scheduled tasks (git-ignored).

## 3. Run

```bash
claude
```

On start, the orchestrator reads `CLAUDE.md` and the `memory/` files. Ask it to do something and it will route to the right subagent.

## 4. Memory model

- `memory/daily/YYYY-MM-DD.md` — one note per day (auto-created by a session hook)
- `memory/MEMORY.md` — curated long-term memory (git-ignored; create it as you go)
- `memory/projects/*.md` — per-project context (git-ignored)

Build the local search index over your memory:

```bash
python3 scripts/memory_vector.py --index
python3 scripts/memory_vector.py --search "your query"
```

## 5. Background daemon (optional)

The daemon runs hourly mechanical checks (git status, memory freshness, log errors) and fires scheduled tasks from `schedules.json`. It only invokes the model when it finds an anomaly or a due task.

Install as a launchd service (macOS):

```bash
bash scripts/install-daemon.sh
```

Useful commands:

```bash
launchctl list | grep openclaude          # is it running?
tail -f logs/daemon.jsonl                  # logs
cat logs/health.json                       # health snapshot
launchctl unload ~/Library/LaunchAgents/com.openclaude.daemon.plist  # stop
```

### Autonomous deep work (optional, off by default)

The `deep_work` block in `schedules.json` lets the daemon use free heartbeat slots to make real progress on one open front at a time. It is cost-aware (capped parallel subagents, minimum interval, active-hours window) and ships disabled. A hard guardrail forbids any external or irreversible action (emails, posts, deploys) unless you explicitly requested it.

## 6. Customize

- **Agents:** edit `.claude/agents/<name>/AGENT.md` or add new ones.
- **Skills:** edit `.claude/skills/<name>/SKILL.md` or add new ones.
- **Orchestrator behavior:** edit `CLAUDE.md`.
- **Permissions and hooks:** edit `.claude/settings.json`.
