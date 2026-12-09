---
id: a098619f-b36f-41c0-9cfc-d733041fd461
title: Compress the development notes
status: done
priority: normal
scheduled: 2026-12-05
dateCreated: 2026-12-05T22:18:29.106+00:00
dateModified: 2026-12-08T20:05:00Z
tags:
  - task
  - vault
  - archive
owner: omp
next_action: Operator confirms the interpretation (which "development notes" and what compression) before execution
next_agent: none
progress: Ownership taken 22:33Z; card was a bare capture with no objective — interpreting as vault compression per the vault-optimisation plan, not executing without confirmation.
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
tasknotes_manual_order: tngnaaaaaaac
---

## Problem

This card arrived as a bare TaskNotes capture at 2026-12-05T22:18:29Z: status, scheduled date, tags and id only — no title, no body, no owner, no progress, no `## Progress`. It therefore failed all three of the anti-flood checks (`agent-status.sh --check` reported `missing progress; missing ## Progress`).

Owner taken at operator instruction 2026-12-05T22:33Z, so it stops surfacing as unowned in the queue watch. Ownership here means *I am responsible for it*, not that I am executing it — see the interpretation risk below.

## Interpretation (proposed, needs operator confirmation)

"Development notes" is not defined by the card and has at least three candidates in the vault:

| Candidate | Path | Why it might be meant |
|---|---|---|
| Agent working reports | `AgentMemory/Reports/` | 13 files, several now superseded by archived duplicates |
| Task card history | `TaskNotes/Tasks/` | 17 cards, 11 already `done` |
| The plan/proposal corpus | `AgentMemory/Plans/` + `Inbox/Agent-Proposals/` | the vault-optimisation plan explicitly targets this |

**Proposed reading:** the third, executed as the compression/extraction work the vault-optimisation plan already specifies — Phase 3 (context extraction, ≤5 bullets per completed task into a canonical note) plus Phase 4 (archive completed tasks to `TaskNotes/Archive/`). That keeps this card aligned to an already-approved plan rather than inventing a new rule.

**Alternative reading:** this may simply be a half-typed capture of an intention that never got finished. If so, the right move is to close it as `done` with a one-line note, not to run a compression pass.

## Scope (if the first reading is confirmed)

- In: `AgentMemory/Inbox/Agent-Proposals/` acknowledged proposals → `AgentMemory/Archive/Applied-Proposals/` with one summary line each; `AgentMemory/Reports/` superseded reports → same treatment.
- Out of scope: deleting anything; rewriting canonical notes; touching `TaskNotes/Archive` (that belongs to `Vault archive - TaskNotes Archive + tiering.md`, owner Pi-Bolt, already in `verification` with its manifest ready).
- Destructive moves need operator approval per the Program.

## Acceptance (once interpretation is confirmed)

- Each compressed document gets ≤5 bullets of "what matters" extracted into the owning canonical note.
- One summary line per moved file in the archive trail.
- No canonical note loses information; `agent-status.sh --check` still passes.
- Overlap check first: nothing that already has a canonical entry gets a second one.

## Risks / rollback

| Risk | Impact | Mitigation | Rollback |
|---|---|---|---|
| Compression loses nuance | Med | ≤5-bullet cap; git + hourly auto-backup | `git checkout` the pre-compression commit |
| Compressing the wrong corpus | Med | Operator confirms interpretation before execution | Nothing decompressed yet; no action taken |
| Second entry for existing context | Med | Overlap check precedes extraction, per `vault-review-extraction` skill | Remove the new entry, keep the canonical |

## Progress
- 2026-12-05T22:18:29Z | (capture) | proposition | bare card created by TaskNotes quick-capture; no owner, progress or log | next: none
- 2026-12-05T22:33:00Z | omp | proposition | ownership taken per operator instruction; interpretation + scope + acceptance written; NOT executing until operator confirms which reading is intended | next: Operator