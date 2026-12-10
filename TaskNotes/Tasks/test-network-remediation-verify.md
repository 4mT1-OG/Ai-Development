---
id: test-network-remediation-verify
title: Test network remediation end-to-end loop
status: planning
priority: high
projects:
  - agent-health
assignees:
  - Pi-Bolt
  - Pi
next_agent: omp
tags:
  - task
  - verification
  - remediation
dateCreated: 2026-12-10T14:45:00Z
dateModified: 2026-12-10T14:51:35Z
depends_on: []
blocks: []
subtasks:
  - id: sub-001
    title: Verify card moves proposition -> planning via Pi-Bolt intake
    assignees:
      - Pi-Bolt
    next_agent: Pi
    depends_on: []
    criteria: Card status is planning and Pi is added as co-owner
    status: pending
  - id: sub-002
    title: Verify card moves planning -> in-progress via OMP approval
    assignees:
      - omp
    next_agent: Pi-Bolt
    depends_on: [sub-001]
    criteria: Card status is in-progress with all plan fields present
    status: pending
  - id: sub-003
    title: Verify card moves in-progress -> verification -> done with /done evidence
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on: [sub-002]
    criteria: Card status is done; /done evidence posted in thread
    status: pending
---
# Test network remediation end-to-end loop

## Objective
Prove the full task lifecycle (proposition → planning → in-progress → verification → done) plus the self-improvement skill-update hook operates end to end.

## Required Work
1. Pi-Bolt intake moves card to `planning`, adds Pi as co-owner, sets next_agent: omp.
2. OMP approves plan, moves to `in-progress`, dispatches first ready subtask.
3. Subtask owner executes, posts `/done <sub-xxx> <evidence>`, card moves to `verification`.
4. OMP verifies evidence, moves to `done`.
5. Post-completion hook fires: `message_commands.post_completion_feedback()` records a lesson in `workflow-guide/SKILL.md`.

## Acceptance Criteria
- Card status reaches `done`.
- Thread exists in `messages.db` with `/done` evidence.
- `workflow-guide/SKILL.md` "Learned Patterns" section has an entry for this task.
- `task_registry.py` can find the task by ID.
