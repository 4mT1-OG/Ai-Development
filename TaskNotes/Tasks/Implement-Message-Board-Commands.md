---
id: 20261208-setup-message-commands
title: 20261208-setup-message-commands
status: final-confirmation
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi
next_agent: Operator
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.208378Z
dateModified: 2026-12-09T01:57:45Z
subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: done
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: done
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