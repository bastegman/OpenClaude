# OpenClaude

A multi-agent "chief of staff" framework for [Claude Code](https://docs.anthropic.com/en/docs/claude-code). One orchestrator agent routes work to a team of specialized subagents, backed by a persistent memory protocol and a lightweight background daemon.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Built for Claude Code](https://img.shields.io/badge/Built%20for-Claude%20Code-8A2BE2.svg)](https://docs.anthropic.com/en/docs/claude-code)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

> Provider-agnostic and personal-data-free. This is a template — wire it to your own tools and profile.

## How it works

```mermaid
flowchart TD
    U([Request]) --> O{Orchestrator<br/>chief of staff}
    O -->|clear owner?| D[Delegate to subagent]
    O -->|no owner / trivial| X[Execute directly]
    D --> BE[Backend Engineer]
    D --> FD[Frontend Designer]
    D --> RA[Research Analyst]
    D --> DA[Data Analyst]
    D --> CO[Comms / Outreach]
    BE & FD & RA & DA & CO --> V{Adversarial<br/>verification}
    V -->|fails| D
    V -->|passes| S[Synthesize + report]
    X --> S
    S --> M[(memory/)]
    S --> U
    Daemon[[Background daemon]] -.->|scheduled / anomaly| O
    M -.->|source of truth| O
```

The orchestrator plans, delegates by owner, has findings challenged by a fresh-context verifier, and only then synthesizes — writing anything durable to `memory/`. The daemon runs mechanical checks and fires scheduled prompts; it never reasons.

## What it is

OpenClaude turns Claude Code into a coordinated team instead of a single assistant:

- **An orchestrator** (chief of staff) that thinks before acting, delegates by owner, and synthesizes results — it doesn't try to do everything itself.
- **A team of specialized subagents**, each with its own role, tools and a shared "deep, verified work" protocol.
- **A memory protocol** built on flat markdown files (daily notes, long-term memory, per-project context) plus a local BM25 search index.
- **A background daemon** that runs mechanical health checks on a schedule and only wakes the model when it detects an anomaly or a due task.

## Architecture

```
Orchestrator (chief of staff)
├── Backend Engineer    — backend, infra, deploys, automation, QA
├── Frontend Designer   — frontend, UX, landing pages, web copy
├── Research Analyst    — research, strategy, legal, finance
├── Data Analyst        — SEO, data, metrics, analytics
└── Comms / Outreach    — acquisition, outbound, CRM

Glue layer
├── scripts/daemon.py       — scheduler (SQLite) + hourly heartbeat + retry
├── scripts/heartbeat.py    — mechanical checks (git, memory freshness, logs)
├── scripts/health.py       — daemon watchdog
└── scripts/memory_vector.py — local BM25 memory search index

Memory
├── memory/SOUL.md      — orchestrator personality and limits
├── memory/IDENTITY.md  — system identity and team
├── memory/AGENTS.md    — team protocol
├── memory/HEARTBEAT.md — heartbeat protocol
├── memory/TOOLS.md     — tool selection guide
├── memory/daily/       — daily notes
└── memory/projects/    — per-project context
```

## Core ideas

- **Delegate by default.** If there's a clear owner, the orchestrator launches a subagent instead of executing itself.
- **Deep, verified work mode.** Plan → primary sources → adversarial self-verification → report with evidence → sub-orchestrate when justified.
- **Memory is the source of truth.** "Mental notes" don't survive a restart, so anything important is written to `memory/`.
- **The daemon doesn't think.** It only transports: it runs checks and fires scheduled prompts; the model does the reasoning.

## Skills

| Skill | Purpose |
|-------|---------|
| `/code-review` | Review the current diff (`--fix` applies corrections) |
| `/security-review` | Security audit of the current branch |
| `/deep-research` | Multi-source research with adversarial verification |
| `/verify` | Verify a change works by running the app |
| `/schedule` | Manage the daemon's scheduled tasks |
| `/loop` | Run a task in a loop at a defined interval |
| `/memory-flush` | Daily memory maintenance |

## Getting started

1. **Clone and configure:**
   ```bash
   git clone <this-repo> openclaude
   cd openclaude
   cp .env.example .env                     # fill in the keys you use
   cp .mcp.example.json .mcp.json           # configure your MCP servers
   cp memory/USER.md.example memory/USER.md # your profile (git-ignored)
   cp schedules.example.json schedules.json # your scheduled tasks
   ```

2. **Open with Claude Code:**
   ```bash
   claude
   ```
   The orchestrator reads `CLAUDE.md` and the `memory/` files on start.

3. **(Optional) Install the background daemon (macOS / launchd):**
   ```bash
   bash scripts/install-daemon.sh
   ```
   See `SETUP-GUIDE.md` for details.

## Configuration

- **Tools:** wire MCP servers in `.mcp.json`; credentials come from `.env`. Nothing is hardcoded.
- **Agents:** each subagent is a folder under `.claude/agents/<name>/AGENT.md`. Edit roles or add your own.
- **Schedules:** `schedules.json` holds cron-style tasks. The optional `deep_work` block enables cost-aware autonomous work in free slots (off by default).
- **Memory:** your personal `memory/USER.md`, `memory/MEMORY.md`, dailies and project notes are git-ignored.

## Requirements

- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code)
- Python 3.10+ (for the daemon and memory index)
- macOS for the launchd installer (the daemon itself is cross-platform; adapt the service wrapper for Linux)

## Contributing

Issues and PRs are welcome — new subagents, skills, a Linux service wrapper for the daemon, or memory-protocol improvements are all good places to start. Keep the framework provider-agnostic and free of personal data.

## License

MIT — see [LICENSE](LICENSE).
