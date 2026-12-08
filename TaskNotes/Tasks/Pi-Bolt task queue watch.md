---
id: 20261205-pibolt-queue-watch
title: Pi-Bolt Task Queue Watch
status: done
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - verification
dateCreated: 2026-12-08T18:05:25.212025Z
dateModified: 2026-12-08T18:05:25.212025Z
subtasks:
  - systemd timer every 30min
  - Scanner fixed (no infinite loop)
  - Deduplication working
  - Git auto-backup hourly
---

Pi-Bolt is responsible for queue watch (every 30 min):
1. Check `AgentMemory/Inbox/Agent-Proposals/` for new/updated proposals.
2. Bring proposals into TaskNotes Kanban as cards (`tasks`) with owner + due-for-ack.
3. If actionable task exists: pick highest priority, execute per handoff + reasoning loop, update status in real time.
4. After completion: check again immediately for next actionable task.
5. If none: wait for next 30-min check.

OpenCode then frames plan/tasks and dispatches relevant agents for assistance/completion. OpenCode verifies evidence. No flood (update existing cards/logs).


## Objective
Establish reliable automated queue watching so Pi-Bolt never idles when tasks are available, scanning Kanban every 30 minutes via systemd timer.

## Plan
1. Verify systemd timer pibolt-kanban-scanner.timer runs every 30 minutes
2. Fix scanner infinite loop bug (remove internal while loop, rely on systemd timer)
3. Add deduplication: skip notification if message sent in last hour
4. Verify scanner processes proposition→planning and delegates to Pi for planning
5. Test end-to-end: proposal → Kanban card → message thread → Pi planning → OMP verification
## Progress
- 2026-12-08T23:01:36Z | system | done | Updated via message command from task-20261205-pibolt-queue-watch | next: omp
- 2026-12-05T17:05Z | Pi-Bolt | ready-to-dispatch | recurring 30-min watch active | next: Pi-Bolt

- 2026-12-05T17:29:02Z | Pi-Bolt | in-progress | recurring 30-min watch active | next: Pi-Bolt
- 2026-12-05T17:46:42Z | OpenCode | in-progress | validated: automation aut_246c9e51e001qz7T3uamdF8Io6 active (30 min), script runs | next: Pi-Bolt
- 2026-12-05T22:18:55Z | Pi-Bolt | verification | recurring 30-min watch validated and active (watch log 2026-12-05T22:19:26Z actionable=1 unowned=1) | next: Pi-Bolt

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented