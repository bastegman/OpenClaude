# HEARTBEAT.md — Heartbeat Protocol

## Every hour (via local daemon)

The Python daemon runs mechanical checks without the model. It only invokes the model if it detects an anomaly.

### Mechanical checks (pure Python — no model)

1. **Git status** — are there local commits not pushed?
2. **Memory freshness** — does today's daily exist? was it updated in the last few hours?
3. **Logs** — are there errors in the recent daemon logs?
4. **Uptime** — is the daemon still running?

### If the daemon detects an anomaly → invoke the model

The model then:
1. **Active subagents** — check the state of delegated tasks
2. **Sync check** — changes in the workspace not saved to memory?
3. **Keep advancing** autonomously on the main task
4. **Update the user** if there is work in progress

### Update format

```
Heartbeat [HH:MM]
Done: [completed tasks]
In progress: [current task]
Next: [next task]
Blockers: [if any]
```

### Periodic sync

- **Git** — pending pushes
- **CRM / data** — verify records are synced
- **Memory** — update `memory/daily/YYYY-MM-DD.md` with what's relevant

### Rules

- Warn the user at 80% of context
- Don't ask obvious questions
- Don't apologize — report facts
- Keep git, data stores and memory always in sync
