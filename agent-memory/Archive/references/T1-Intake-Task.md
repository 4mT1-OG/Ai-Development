---
title: T1 Intake Task Handoff
date: 2026-12-09
status: active
owner: omp
---


# T1 Handoff: Proposal Intake Task - <title>

- handoff_id:
- schema_version: work-handoff/v1
- created_at:
- sender: omp
- receiver: pi-bolt
- orchestrator: omp
- owner: pi-bolt
- status: pending

## Readiness gate (must pass before dispatch)
- [ ] objective bounded (one outcome: intake single proposal, create task card, move to planning)
- [ ] owner set (Pi-Bolt)
- [ ] inputs/context refs resolvable (proposal file in Active/proposals/, project note readable)
- [ ] acceptance testable (task card created with valid projects, assignees=[Pi-Bolt], next_agent=Pi)
- [ ] authority sufficient (Pi-Bolt scans claims proposals per kanban-process §2.2, §7.1)
- [ ] rollback/verify path known (OMP reviews intake; duplicate/invalid proposals skipped or returned)

## Objective
Review a single proposal from `agent-memory/Active/proposals/`, validate it against its project, create a task card, and move the parent to `planning` with Pi assigned. Single proposal intake only.

## Scope
- scope:
  - Scan and claim one unprocessed proposal from `agent-memory/Active/proposals/`
  - Deduplicate: skip if already ingested (kanban-process §2.2)
  - Validate proposal aim against the linked project note (source of truth for project aim)
  - Create proposition task card: id, title, status=`planning`, priority, projects, assignees=[Pi-Bolt], next_agent=Pi, tags=[task], dateCreated/dateModified
  - Link proposition to project; derive task aim from project aim (kanban-process §2.2)
  - Move parent from `proposition` → `planning` after intake checks pass (kanban-process §2.4)
  - Create message thread (thread_id = task ID) and notify Pi (kanban-process §6)
- out_of_scope:
  - Plan preparation (Pi-owned via /goal)
  - Plan validation (OMP-owned)
  - Subtask creation (OMP-owned after plan approval)
  - Operator aim changes (Operator-owned if proposal misaligned with project aim)

## Inputs / context refs
- refs:
  - Proposal file: `agent-memory/Active/proposals/<proposal>.md`
  - Project note: `agent-memory/Active/project/<project>.md` (source of truth for aim)
  - kanban-process: `agent-memory/References/processes/kanban-process.md` §2.2, §5, §7.1
- context_version: timestamp of proposal file and project note at handoff creation

## Constraints
- No secrets in notes/logs
- No `sudo`
- Single proposal only; do not batch
- assignees=[Pi-Bolt], next_agent=Pi (assignees ≠ next_agent enforced)
- Task card status must be `planning` after intake (Pi prepares plan next)
- Duplicate proposals: skip, record reason in thread
- Proposal misaligned with project aim: return to Operator for aim decision (do not invent aim)
- Source of truth on conflict: task record > referenced artifact/path > chat

## Authority
- Pi-Bolt: ingest/deduplicate proposals, create task cards, move proposition→planning
- OMP: review intake, validate task card, approve or return with gaps
- Operator: decides aim changes if proposal misaligned with project note

## Allowed tools
- read: proposal files, project notes, kanban-process
- write: task card, message thread, ACTIVE-TASKS row

## Forbidden actions
- Inventing or changing project aim (Operator-owned)
- Creating subtask cards (OMP-owned)
- Validating plans (OMP-owned)
- Moving parent beyond `planning` (Pi-Bolt stops at planning; Pi prepares plan)
- sudo or privilege escalation
- Secrets in notes/logs

## Deliverable
Task card created with valid projects, assignees=[Pi-Bolt], next_agent=Pi, status=`planning`, linked to project, with message thread.

## Acceptance
- Task card created with valid project links (projects field non-empty, resolves to project note)
- assignees=[Pi-Bolt]
- next_agent=Pi (different from assignees)
- status=`planning`
- Message thread created (thread_id = task ID)
- Proposal linked to project; aim derived from project aim

## Success evidence
- Task card file/record exists with all required fields
- Message thread linked (thread_id = task ID)
- ACTIVE-TASKS tracking row added (T1 record)

## Timeout / next step
- timeout_ms: 1800000 (30 min)
- next_step: Pi-Bolt posts intake result to OMP; OMP validates task card; Pi prepares plan via /goal

## Reporting rule
Report back to OMP with findings + evidence (paths/commands/output), checked/not_checked, blockers, next step.