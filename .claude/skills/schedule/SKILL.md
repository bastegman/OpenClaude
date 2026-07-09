---
name: schedule
description: Create, list, update or delete scheduled tasks (cron jobs) that run the model autonomously. Use when you want to automate something recurring or schedule a task for a specific time.
---

# Schedule — Scheduled Tasks

Manage autonomous scheduled tasks that run without user intervention, driven by the daemon.

## Use cases

- "Run a report every Monday morning"
- "Refresh the memory index every hour"
- "Remind me to review X on Thursday"

## How scheduling works

Tasks live in `schedules.json` (copy `schedules.example.json`). Each task is a cron expression plus a prompt. The daemon (`scripts/daemon.py`) reads this file and fires due tasks.

```json
{
  "tasks": [
    {
      "name": "my-task",
      "cron": "0 9 * * 1-5",
      "prompt": "Run /my-skill and report the result.",
      "timeout": 180,
      "enabled": true
    }
  ]
}
```

Cron format: `minute hour day month weekday` (0 = Sun, 1-5 = Mon-Fri). Set `enabled: false` to disable a task without deleting it.

## Add a new task

1. Add an entry to the `tasks` array in `schedules.json`.
2. Restart the daemon so it reloads the schedule:

```bash
launchctl unload ~/Library/LaunchAgents/com.openclaude.daemon.plist
launchctl load ~/Library/LaunchAgents/com.openclaude.daemon.plist
```

## Internal (non-model) tasks

A task with `"_internal": "memory_vector_reindex"` runs the local memory reindex directly, without invoking the model.

## Direct cron alternative

```bash
crontab -e
# Format: minute hour day month weekday command
0 9 * * 1-5 cd /path/to/openclaude && claude --print -p "Run /my-skill"
```

## Daemon status

```bash
launchctl list | grep openclaude          # is it running?
tail -f logs/daemon.jsonl                  # logs
cat logs/health.json                       # health
```

## Rules

- Document every new task here and in `HEARTBEAT.md`
- Minimum timeout 120s for tasks that call the model
- Tasks that produce visible output → route it to the user's channel
- If the daemon is down, plain cron is the backup
