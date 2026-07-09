---
name: loop
description: Run a prompt or skill repeatedly at a defined interval. Use when you want to monitor something, poll a status, or repeat a task in a loop until a condition is met.
---

# Loop — Recurring Execution

Run a task repeatedly at a defined interval, within the current session.

## Syntax

```
/loop [interval] [task]
/loop 5m /status
/loop 30m check for new replies
/loop 1h check metrics and report changes
```

## Valid intervals

- `30s`, `1m`, `5m`, `15m`, `30m`, `1h`, `2h`
- No interval: the model paces itself based on context

## Process

1. Run the task immediately
2. Report the result
3. Wait the interval
4. Repeat until the user interrupts or an exit condition is met

## Automatic exit conditions

- The user writes any message
- The task reports "DONE" or "COMPLETE"
- 10 iterations pass with no change
- Unrecoverable critical error

## Typical use cases

### Deploy monitoring
```
/loop 2m verify the deploy is complete
```

### Status polling
```
/loop 15m check for new items and update state
```

### Autonomous progress
```
/loop 30m advance the pipeline — process the next batch
```

## Rules

- Report on each iteration: what was done, what changed, next action
- If nothing changed in 3 consecutive iterations: report and ask whether to continue
- Don't use for tasks that require confirmation at every step
