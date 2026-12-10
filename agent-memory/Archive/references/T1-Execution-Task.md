---
title: T1 Execution Task Handoff
date: 2026-12-09
status: active
owner: omp
---

# T1 Handoff: Execution Task - <title>

- handoff_id:
- schema_version: work-handoff/v1
- created_at:
- sender: omp
- receiver: pi-bolt
- orchestrator: omp
- owner: pi-bolt
- status: pending

## Readiness gate (must pass before dispatch)
- [ ] objective bounded (one outcome: execute assigned subtask, post /done with evidence)
- [ ] owner set (Pi-Bolt)
- [ ] inputs/context refs resolvable (subtask card, plan, dependencies done)
- [ ] acceptance testable (evidence posted, criteria met, status → verification)
- [ ] authority sufficient (Pi-Bolt executes file/Obsidian work per kanban-process RACI)
- [ ] rollback/verify path known (OMP independently verifies; rework loop if criteria fail)

## Objective
Execute assigned subtask `<subtask id>` from the approved plan: complete the work, post deliverable and evidence, move subtask to `verification` with OMP as assignee. Single subtask only, from an approved plan.

## Scope
- scope:
  - Read subtask card and parent plan (kanban-process §2.4)
  - Confirm depends_on subtasks are `done` with verified evidence before starting
  - Execute the single assigned subtask (file operations / Obsidian work per RACI §4)
  - Post progress/blockers in the shared task thread
  - On completion: post `/done [evidence]`, set subtask status `verification`, assignees=OMP, next_agent ≠ OMP
- out_of_scope:
  - Planning or plan revision (Pi-owned)
  - Creating subtask cards (OMP-owned)
  - Verifying own work (OMP verifies independently)
  - Moving parent to final-confirmation/completed (OMP/Operator-owned)
  - Work on subtasks whose dependencies are not done

## Inputs / context refs
- refs:
  - Subtask card: `agent-memory/Active/tasks/<subtask-id>.md` or task note
  - Parent plan: approved plan document (from T1-Planning-Task)
  - kanban-process: `agent-memory/References/processes/kanban-process.md` §2.2, §2.4, §5
- context_version: timestamp of subtask card and plan at handoff creation

## Constraints
- No secrets in notes/logs
- No `sudo`
- One subtask only; do not expand scope
- `assignees` ≠ `next_agent` (kanban-process §1)
- Subtask stays `in-progress` until `/done` with evidence is posted
- Dependencies must be `done` + verified before starting (no blind start on blocked subtask)
- Do not mark own work verified (OMP verifies independently, kanban-process §2.6 gate 4)
- If refs changed since creation, revalidate or reissue handoff

## Authority
- Pi-Bolt: execute assigned subtask, post progress/evidence, submit `/done`
- OMP: independently verify evidence against criteria; accept or return with exact gaps
- Pi-Bolt may not verify its own work or move parent to final-confirmation

## Allowed tools
- read: subtask card, parent plan, referenced artifacts
- write: deliverable files, task thread posts, `/done [evidence]`
- file/Obsidian operations per RACI (Pi-Bolt: Obsidian/file work)

## Forbidden actions
- Verifying own work
- Changing plan acceptance criteria or project aim
- Creating subtask cards
- Moving parent to verification/final-confirmation/completed
- sudo or privilege escalation
- Secrets in notes/logs
- Starting work on a subtask with unmet dependencies

## Deliverable
Completed subtask deliverable (files/Obsidian edits per subtask card) + evidence posted in task thread.

## Acceptance
- Evidence posted for the subtask (paths/commands/output/diff)
- Every acceptance criterion on the subtask card met
- Subtask status → `verification`; assignees=OMP; next_agent ≠ OMP
- `/done [evidence]` posted in task thread

## Success evidence
- `/done [evidence]` message in task thread with deliverable paths/commands/output
- Subtask card status: `verification`, assignees: [OMP], next_agent: ≠ OMP

## Timeout / next step
- timeout_ms: 7200000 (120 min)
- next_step: Pi-Bolt submits `/done [evidence]`; OMP verifies against criteria (pass → subtask done / fail → rework with exact gaps)

## Reporting rule
Report back to OMP with findings + evidence (paths/commands/output), checked/not_checked, blockers, next step.