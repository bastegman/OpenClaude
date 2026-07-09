---
name: memory-flush
description: Daily memory maintenance. Close yesterday's daily with a summary, create today's, update affected project memories and MEMORY.md if there is anything significant. Invoke manually or via a scheduled task.
---

# Memory Flush — Daily Cut

Run the daily maintenance of the system's memory.

## Process

1. **Close yesterday's daily:**
   - Read `memory/daily/YYYY-MM-DD.md` for yesterday
   - Add a summary at the end if it doesn't have one
   - Mark as closed

2. **Create today's daily:**
   - Create `memory/daily/YYYY-MM-DD.md` with the template:
     ```
     # YYYY-MM-DD

     ## Priorities
     - [ ]
     - [ ]
     - [ ]

     ## Work done


     ## Decisions made


     ## Pending for tomorrow

     ```

3. **Update project memories:**
   - Review which projects were touched yesterday
   - Update each relevant `memory/projects/*.md`

4. **Update MEMORY.md:**
   - Only if there is something significant (new decision, new project, priority change)
   - Don't update out of routine — only for real content

5. **Check consistency:**
   - MEMORY.md does not contradict recent dailies
   - Active projects reflect real state
   - No stale information left unmarked

## Rules

- Silent maintenance — don't message the user
- If in doubt about what was significant, include it
- Never delete information — archive or mark as stale
- Run in under 2 minutes
