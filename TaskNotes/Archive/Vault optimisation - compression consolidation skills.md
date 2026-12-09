---
id: 20261205-vault-optimisation
title: "Vault optimisation: compression, consolidation, skills"
status: done
priority: normal
due: 2026-12-12
scheduled: 2026-12-05
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
owner: Pi
tags:
  - task
  - vault
  - optimisation
dateCreated: 2026-12-05T15:45:00+00:00
dateModified: 2026-12-05T17:16:00.141+00:00
tasknotes_manual_order: tnpeiriririq
next_action: Await Pi plan draft; OpenCode validate/split atomic tasks; dispatch
next_agent: none
progress: "Done: plan validated and split into atomic tasks in the plan note."
---

# Vault optimisation (compression, consolidation, skills)

## Aims
1. **Compression**: reduce note/report bloat; summarise instead of duplicating; one canonical note per topic.
2. **Context extraction**: pull durable knowledge out of finished work into compact reference notes (decisions, patterns, gotchas).
3. **Note consolidation + storage**: merge duplicates; define clear storage tiers (active / reference / archive).
4. **Skill development from experience**: turn repeated lessons into per-agent skills (owned by that agent only).
5. **Archive completed tasks**: move done cards/notes out of active working set safely.
6. **Skill ownership enforcement**: each agent keeps skills in its own directory; no agent loads/obtains skills it does not own.
7. **Simplicity + effectiveness**: prefer fewer files, clear indexes, low-noise workflow.
8. **Longevity**: structure must survive agent/model/plugin changes; no hidden dependencies.

## Brainstorm (simplify + streamline)
- Index-first vault: small `INDEX.md` per area; details live in linked notes.
- "One note per concept" rule; merge rather than append new reports.
- Tiered storage: `Active` (working), `Reference` (durable knowledge), `Archive` (historical).
- Compression pass: per completed task, extract ≤5 bullet "what matters" into the owning project/reference note.
- Skill capture: when a task repeats a fix ≥2 times, promote to a per-agent skill (owner-only).
- Skill isolation: each agent's settings point only to its own skill dir; shared skills require explicit policy exception.
- Automated hygiene: queue-watch already runs; add a weekly "consolidation candidate" report (batched, ≤10 items).
- Archive rule: completed tasks move to `TaskNotes/Archive` + summary line; no deletion without approval.

## Success looks like
- [ ] Current information reviewed and consolidated (no duplicate/stale active notes).
- [ ] All key elements available as reference (indexed, findable).
- [ ] Files reduced to necessary working documents (measurable before/after counts).
- [ ] Structure reviewed: overlaps/gaps identified, unused areas flagged or removed.
- [ ] Every agent knows its task and responsibility boundaries (from → to).
- [ ] Per-agent skill ownership matrix exists; audit shows no cross-agent skill loading.
- [ ] Completed tasks archived with a compact summary trail.

## Constraints
- Reversible, backup-first; destructive moves/deletes need approval.
- One owner per task; OpenCode orchestrates/verifies, Pi plans/researches, Pi-Bolt executes vault work.
- No flood: update existing notes/cards; new notes only when they replace/merge.
- No secrets in notes; no unrelated config changes.

## Next action
OpenCode frames plan (Pi planning/research → OpenCode confirm) and splits into atomic tasks with owners + acceptance evidence.

## OpenCode validation track (pre-plan)
Evidence gathered 2026-12-05:
- TaskNotes statuses: done 6, in-progress 1, planning 1, ready-to-dispatch 2, invalid `none` 1 (fixed -> planning).
- AgentMemory files: 984 total; Skills 471; Archive 461; Reports 18; Inbox proposals 7.
- Skill ownership gap: Pi-Bolt `skills` list (9) points into vault `AgentMemory/.pi-memory/skills/...` (shared vault store), Pi has no `skills` list. This does not satisfy "skills directly for each agent / no cross-agent acquisition".
- OpenCode skills dir has only `work-handoff` (1).

Implications for plan: must define per-agent skill directories + enforcement (settings point only to owner dir), and reduce Skills/Archive bulk without breaking references.

## Progress
- 2026-12-05T17:05Z | OpenCode | planning | Pi plan DRAFT received | next: OpenCode validate + split
- 2026-12-05T16:58:54+00:00 | OpenCode | in-progress | dispatched to Pi for plan review + split | next: OpenCode confirm

- 2026-12-05T17:46:36Z | OpenCode | done | plan validated; atomic split (7 tasks) recorded in plan; no new cards | next: none
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
