---
id: 20261205-pibolt-queue-watch
title: Pi-Bolt task queue watch
status: ready-to-dispatch
priority: normal
scheduled: 2026-12-05
projects:
  - "[[Agent-Skill-Workflow-Program]]"
assignees:
  - Pi-Bolt
tags:
  - task
  - agent-loop
  - recurring
dateCreated: 2026-12-05T14:35:00+00:00
dateModified: 2026-12-05T17:05:00+00:00
recurrence: RRULE:FREQ=MINUTELY;INTERVAL=30
owner: Pi-Bolt
next_action: Recurring 30-min queue watch (excluded from stuck checks)
next_agent: "Pi-Bolt"
progress: "Pi-Bolt: 30-min queue watch active."
---

Pi-Bolt is responsible for queue watch (every 30 min):
1. Check `AgentMemory/Inbox/Agent-Proposals/` for new/updated proposals.
2. Bring proposals into TaskNotes Kanban as cards (`tasks`) with owner + due-for-ack.
3. If actionable task exists: pick highest priority, execute per handoff + reasoning loop, update status in real time.
4. After completion: check again immediately for next actionable task.
5. If none: wait for next 30-min check.

OpenCode then frames plan/tasks and dispatches relevant agents for assistance/completion. OpenCode verifies evidence. No flood (update existing cards/logs).

## Progress
- 2026-12-05T17:05Z | Pi-Bolt | ready-to-dispatch | recurring 30-min watch active | next: Pi-Bolt
