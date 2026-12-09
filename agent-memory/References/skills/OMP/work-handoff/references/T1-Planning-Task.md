---
title: T1 Planning Task Handoff
date: 2026-12-09
status: active
owner: omp
---

# T1 Handoff: Planning Task - <title>

- handoff_id:
- schema_version: work-handoff/v1
- created_at:
- sender: omp
- receiver: pi
- orchestrator: omp
- owner: pi
- status: pending

## Readiness gate (must pass before dispatch)
- [ ] objective bounded (one outcome: complete plan with atomic subtasks)
- [ ] owner set (Pi)
- [ ] inputs/context refs resolvable (project note and parent task readable)
- [ ] acceptance testable (all subtask fields present, assignees ≠ next_agent, no circular deps)
- [ ] authority sufficient (Pi reads project note, writes plan; OMP validates)
- [ ] rollback/verify path known (OMP reviews plan; revision loop per kanban-process §2.5)

## Objective
Define a complete plan for `<parent objective>`: atomic subtasks with id, title, assignees, next_agent, depends_on, criteria, status, plus acceptance criteria. Use `/goal` to research and draft the plan. Read the authoritative project note first.

## Scope
- scope:
  - Read project note at `agent-memory/Active/project/<project>.md` (source of truth for aim/success criteria)
  - Read parent task card and its acceptance criteria
  - Use `/goal` to decompose objective into atomic subtasks
  - Produce plan: subtask list (id, title, assignees, next_agent, depends_on, criteria, status) + acceptance criteria
  - Post plan to OMP for validation (kanban-process §2.4)
- out_of_scope:
  - Creating subtask cards (OMP does after plan approval)
  - Executing any subtask
  - Changing project aim or acceptance criteria

## Inputs / context refs
- refs:
  - Project note: `agent-memory/Active/project/<project>.md`
  - Parent task card: task record / ACTIVE-TASKS entry
  - kanban-process: `agent-memory/References/processes/kanban-process.md` §2.4, §5
- context_version: timestamp of project note and parent task card at handoff creation

## Constraints
- read-only on project note; plan is a proposal (OMP owns approval)
- no secrets in notes/logs
- no `sudo`
- assignees ≠ next_agent on every subtask (kanban-process §1)
- depends_on must reference valid subtask IDs with no cycles (kanban-process §1)
- subtask statuses: `planning` only until OMP approves and creates cards
- if refs changed since creation, revalidate or reissue handoff
- source of truth on conflict: task record > referenced artifact/path > chat

## Authority
- Pi: read project note/task card, draft plan, post to OMP
- OMP: validate, approve, reject-with-gaps, or escalate (kanban-process §2.4)
- Pi may not create subtask cards or mark work done

## Allowed tools
- /goal (plan decomposition)
- read: project note, parent task, kanban-process
- write: plan draft (to OMP via task thread / message)

## Forbidden actions
- Creating subtask cards (OMP-owned)
- Executing subtasks
- Modifying project note aim or acceptance criteria
- sudo or privilege escalation
- Secrets in notes/logs

## Deliverable
Complete plan document: objective, acceptance criteria, atomic subtasks (id, title, assignees, next_agent, depends_on, criteria, status), dependencies, assumptions, risks, fallbacks.

## Acceptance
- All subtasks have required fields: id, title, assignees, next_agent, depends_on, criteria, status
- assignees ≠ next_agent on every subtask
- No circular dependencies in depends_on graph
- Each subtask has one owner, bounded deliverable, acceptance criteria
- Plan covers every parent acceptance criterion
- Plan posted to OMP thread for validation

## Success evidence
- Plan draft posted in parent task thread
- Subtask list with all required fields populated
- Dependency graph validated acyclic

## Timeout / next step
- timeout_ms: 3600000 (60 min)
- next_step: Pi posts plan to OMP; OMP validates (approve / return exact gaps / escalate)

## Reporting rule
Report back to OMP with plan + evidence (paths/commands/output), checked/not_checked, blockers, next step.