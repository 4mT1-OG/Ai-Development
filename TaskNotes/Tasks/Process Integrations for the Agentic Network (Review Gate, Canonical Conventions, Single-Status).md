---
id: 20261210-process-integrations-agentic-network
title: Process Integrations for the Agentic Network (Review Gate, Canonical Conventions, Single-Status)
status: planning
priority: high
projects:
  - agent-teamwork
assignees:
  - Pi-Bolt
  - Pi
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-10T11:25:51Z
dateModified: 2026-12-10T11:26:53Z
subtasks: []
---
---
id: 20261210-process-integrations-agentic-network
title: Process Integrations for the Agentic Network (Review Gate, Canonical Conventions, Single-Status)
status: proposition
priority: high
projects:
- agent-teamwork
assignees:
- Pi-Bolt
next_agent: Pi
tags:
- task
- process
- agentic-network
dateCreated: 2026-12-10T11:00:00Z
dateModified: 2026-12-10T11:00:00Z
depends_on: []
blocks: []
---

# Process Integrations for the Agentic Network

## Objective

Close the coordination gaps found in the 2026-12-10 agentic-network process assessment (`agent-memory/Reports/2026-12-10-agentic-network-process-assessment.md`, gaps G1–G3) by adding the smallest set of process integrations: a work-review gate, one canonical home for coordination conventions, and a single-status provenance rule.

## Background / Evidence (verified 2026-12-10)

- G1: No review gate for non-card work. The completed vector-context review brief lives at `~/.review-brief-vector-context.md` (home root, outside the vault); no `*-review.md` record exists in `Reports/`.
- G2: `~/SHARED-MEMORY-CONVENTIONS.md` is a never-promoted draft outside `References/processes/`, duplicating rules already in `Operation-Guide.md` / `kanban-process.md`, violating the "processes only in References/processes/" rule.
- G3: `~/ACTIVE-TASKS.md` and `~/ACTIVE-TASKS-ARCHIVE-2026-12-05.md` still present as current status; canonical handoff is `agent-memory/Active/tasks/handoff-20261210-orchestration-complete.md` (schema `work-handoff/v1`).
- Supporting drift found during the audit: `common-variables.sh` is `source`d by `common-variables.md` and `drift-audit.md` but does not exist; cards `20261210-kanban-card-hygiene` and `20261210-rework-messaging-process` share 6 subtasks.

## Required Work

### Integration 1 — Work-review gate (review-before-rely)
- Draft `References/processes/work-review.md` (new, via plan → OMP approval): any artifact other agents rely on (process-defining change, dated assessment, completed review brief) carries a named reviewer ≠ author, testable criteria, and a review record at `Reports/YYYY-MM-DD-<subject>-review.md` with per-criterion evidence and a verdict, linked from the artifact. Reuse kanban verification fields (criterion/evidence/result/reviewer).
- Apply it to this proposition's own plan.

### Integration 2 — Canonical coordination conventions
- With human approval, promote `~/SHARED-MEMORY-CONVENTIONS.md` content into `References/processes/`, merging duplicate statements (do not restate rules already in `Operation-Guide.md`/`kanban-process.md`); mark the root copy superseded with a pointer. No deletion, no moves.

### Integration 3 — Single-status / provenance rule + audit fixes
- Add the standing rule (status and handoffs live only in the vault; root-level status files are superseded with pointers) inside the Integration 2 canonical file.
- Mark `~/ACTIVE-TASKS.md` and `~/ACTIVE-TASKS-ARCHIVE-2026-12-05.md` superseded with pointers to the vault (no deletion/moves).
- Subtask: fix the missing `common-variables.sh` reference — either create the `.sh` from the `.md` or repoint the two `source` lines; record the decision.
- Subtask: resolve the duplicate cards — `20261210-kanban-card-hygiene` and `20261210-rework-messaging-process` share 6 subtasks; keep one card as the record, link the other, preserve evidence.

## Acceptance Criteria
- [ ] `References/processes/work-review.md` exists (or is explicitly rejected by OMP with reason recorded); the 2026-12-10 assessment has a review record with a recorded verdict.
- [ ] Coordination conventions exist in exactly one canonical file under `References/processes/`; root draft carries a superseded pointer; no process-defining `.md` outside `References/processes/` (drift-audit check passes).
- [ ] Root `ACTIVE-TASKS*` files carry superseded pointers; no new status written outside vault surfaces.
- [ ] `common-variables.sh` reference resolved (file exists or source lines repointed), decision recorded.
- [ ] Duplicate cards reconciled; shared subtasks tracked once, evidence preserved.

## Dependencies
- Human approval for promoting files into `References/processes/` and editing root-level files (approval boundaries per conventions).
- `drift-audit.md` for verification; message board for coordination (thread `20261210-process-integrations-agentic-network`).

## Evidence Location
Assessment: `agent-memory/Reports/2026-12-10-agentic-network-process-assessment.md`
Review record: `agent-memory/Reports/2026-12-10-agentic-network-process-assessment-review.md`
Coordination: message-board thread `20261210-process-integrations-agentic-network`
