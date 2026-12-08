---
id: 20261205-pibolt-queue-watch
title: Pi-Bolt task queue watch
status: verification
priority: normal
scheduled: 2026-12-05
projects:
  - "[[Agent-Skill-Workflow-Program]]"
  - "[[obsidian-relevance-ownership-decision-DRAFT]]"
assignees:
  - Pi-Bolt
  - OpenCode
  - Pi
tags:
  - task
  - agent-loop
  - recurring
dateCreated: 2026-12-05T14:35:00+00:00
dateModified: 2026-12-05T22:18:55.006+00:00
recurrence: RRULE:FREQ=MINUTELY;INTERVAL=30
owner: Pi-Bolt
next_action: Recurring 30-min queue watch (excluded from stuck checks)
next_agent: Pi-Bolt
progress: Recurring 30-min watch validated and active.
tasknotes_manual_order: tnmzzzzzzzzz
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

- 2026-12-05T17:29:02Z | Pi-Bolt | in-progress | recurring 30-min watch active | next: Pi-Bolt
- 2026-12-05T17:46:42Z | OpenCode | in-progress | validated: automation aut_246c9e51e001qz7T3uamdF8Io6 active (30 min), script runs | next: Pi-Bolt
- 2026-12-05T22:18:55Z | Pi-Bolt | verification | recurring 30-min watch validated and active (watch log 2026-12-05T22:19:26Z actionable=1 unowned=1) | next: Pi-Bolt
