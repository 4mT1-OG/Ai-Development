---
id: 20261208-setup-message-commands
title: Implement Message Board Commands
status: planning
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - planning
dateCreated: 2026-12-08T18:05:25.208378Z
dateModified: 2026-12-08T18:05:25.208378Z

subtasks:
  - id: sub-001
    title: Add command parser to msg-queue.py (/done, /blocked, /assign, /status)
    assignees: [OpenCode]
    next_agent: omp
    depends_on: []
    status: in-progress
  - id: sub-002
    title: Integrate with agent-message-board.py
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Test /done triggers verification flow
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-004
    title: Test /blocked alerts orchestrator
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-002]
    status: pending
  - id: sub-005
    title: Test /assign and /status commands
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-003]
    status: pending

---

Implement /done, /blocked, /assign commands for message board. When Pi-Bolt receives /done in a thread, update corresponding task card status to done.

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented


## Objective
Implement message board commands (/done, /blocked, /assign, /status) so agents can update task status and delegate work via the message board.

## Plan
1. Add command parser to msg-queue.py for /done, /blocked, /assign, /status
2. Integrate with agent-message-board.py to update task status on commands
3. Test /done triggers verification flow and notifies OMP
4. Test /blocked alerts orchestrator and sets blocked_reason
5. Test /assign @agent reassigns task and notifies new assignee
6. Test /status shows current task status and progress
## Progress
- 2026-12-08T16:39:42.689075Z | omp | proposition | Task dispatched to Pi-Bolt via message board | next: Pi-Bolt