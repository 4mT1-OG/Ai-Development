---
title: T1 Verification Task Handoff
date: 2026-12-09
status: active
owner: omp
---

# T1 Handoff: Verification Task - <title>

- handoff_id:
- schema_version: work-handoff/v1
- created_at:
- sender: omp
- receiver: omp
- orchestrator: omp
- owner: omp
- status: pending

## Readiness gate (must pass before dispatch)
- [ ] objective bounded (one outcome: verify all subtasks done + evidence recorded)
- [ ] owner set (OMP)
- [ ] inputs/context refs resolvable (parent task card, subtask cards, evidence)
- [ ] acceptance testable (all criteria have evidence, open_issues empty, OMP sign-off recorded)
- [ ] authority sufficient (OMP independently verifies; does not verify own production work)
- [ ] rollback/verify path known (rework loop: return to in-progress with exact gaps)

## Objective
Verify all subtasks of parent task `<parent id>` are done with evidence recorded, at the verification gate. Independent verification: OMP does not verify its own work.

## Scope
- scope:
  - Read parent task card and all linked subtask cards
  - Confirm every subtask status = `done` with `/done [evidence]` posted
  - Confirm every acceptance criterion has evidence (artifact/command/output/diff)
  - Confirm open_issues empty (no unresolved gaps)
  - Record verification: criterion, evidence, result, reviewer (kanban-process §2.4)
  - If all criteria pass and parent acceptance criteria covered: move parent `verification` → `final-confirmation` (kanban-process §7.6)
  - If any criterion fails: record exact gap, return subtask/parent to `in-progress`, assign responsible agent
- out_of_scope:
  - Executing subtasks (implementer-owned)
  - Operator final approval (Operator-owned: final-confirmation → completed)
  - Self-verification of OMP's own production work (independent reviewer required if OMP produced it)
  - Creating subtask cards (OMP-owned in planning phase, not here)

## Inputs / context refs
- refs:
  - Parent task card: task record / ACTIVE-TASKS entry
  - Subtask cards: `agent-memory/Active/tasks/<subtask-id>.md` or task notes
  - Evidence: deliverable paths/commands/output posted in task threads
  - kanban-process: `agent-memory/References/processes/kanban-process.md` §2.4, §2.6, §7.6
- context_version: timestamp of parent/subtask cards and evidence at handoff creation

## Constraints
- No secrets in notes/logs
- No `sudo`
- Independent verification: OMP does not verify its own production work (kanban-process §2.6 gate 4)
- All criteria must have evidence; `/done` alone is not evidence (kanban-process §2.6 gate 3)
- open_issues must be empty before moving to final-confirmation
- Parent moves `verification` → `final-confirmation` only when all subtask evidence passes + parent criteria covered
- Operator alone moves parent to `completed` (kanban-process §7.6)
- If refs changed since creation, revalidate or reissue handoff

## Authority
- OMP: independently verify evidence against criteria; record result/reviewer; move verification→final-confirmation or return with exact gaps
- Operator: approves final-confirmation → completed
- Implementer: executes subtasks and posts evidence (not verified by self)

## Allowed tools
- read: parent/subtask cards, evidence artifacts, task threads
- write: verification record, task card status updates, task thread notes

## Forbidden actions
- Verifying OMP's own production work without independent reviewer
- Marking work complete without evidence
- Moving parent to `completed` (Operator-owned)
- Executing subtasks
- sudo or privilege escalation
- Secrets in notes/logs

## Deliverable
Verification record: every criterion checked with evidence, result, reviewer; open_issues empty; parent status moved to `final-confirmation` (or exact gaps recorded if failed).

## Acceptance
- All subtask acceptance criteria have evidence (paths/commands/output/diff)
- open_issues empty (no unresolved gaps)
- OMP sign-off recorded (criterion, evidence, result, reviewer)
- Parent status → `final-confirmation` (or rework with exact gaps if fail)

## Success evidence
- Verification record posted in parent task thread
- Parent card status: `final-confirmation` (or documented rework gaps)
- Each subtask: status `done`, evidence linked, verification result recorded

## Timeout / next step
- timeout_ms: 1800000 (30 min)
- next_step: OMP records verification; if pass → parent final-confirmation (Operator approves to completed) / if fail → exact gaps, return to in-progress

## Reporting rule
Report back to OMP with findings + evidence (paths/commands/output), checked/not_checked, blockers, next step.