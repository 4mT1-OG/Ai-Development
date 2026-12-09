---
id: 20261205-vault-review-extraction-skill
title: "Skill: vault review, compression & extraction"
status: done
priority: normal
due: 2026-12-10
scheduled: 2026-12-05
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
owner: opencode
next_agent: none
tags:
  - task
  - vault
  - skill
  - extraction
dateCreated: 2026-12-05T17:30:00+00:00
dateModified: 2026-12-05T22:17:18.079+00:00
next_action: Operator confirms; then optionally mirror for Pi-Bolt.
progress: "Done: skill + worked example validated; acceptance complete."
contexts:
  - Status
tasknotes_manual_order: tniririririr
completedDate: 2026-12-05
---

# Skill: vault review, compression & extraction

Develop a reusable agent skill that reads and **understands** what is already in the vault before changing or summarising it:

1. **Read** the note(s) and reconstruct the context: what was the task, who owned it, and what was the outcome.
2. **Understand**: state the task and outcome in plain language; list the takeaways.
3. **Review**: check the reconstruction against evidence (task card, handoff, `## Progress`, git history, links).
4. **Only then compress and extract**: produce a short summary and move durable takeaways into the single canonical note, applying the storage tiers.
5. **Overlap check**: before extracting, search for an existing entry for the same context; extend it instead of creating a second entry. Keep one canonical entry per fact/process.

## Why
Agents currently summarise or rewrite vault notes without first reconstructing what the original task and outcome were. That produces duplicate context and loses meaning. The skill forces understand → review → compress/extract, and enforces one canonical entry.

## Relationship / overlap
This implements items 2 (context extraction), 4 (skill development) and 6 (overlap/one entry) of `Vault optimisation - compression consolidation skills`. That card stays canonical for the overall plan; this card owns only the skill deliverable.

## Acceptance
- `SKILL.md` exists in the owning agent's skill directory and is loaded only by that agent.
- The procedure covers read → understand (task + outcome) → review against evidence → compress/extract → overlap check.
- A worked example on one real completed task is included.
- Output is one canonical note edit, not a new note.
- No secrets in extracted content.

## Out of scope
- No mass rewrite of existing notes.
- No new report per task.

## Rollback
Delete the skill directory. No data loss; canonical notes are unchanged until the skill is explicitly run.

## Progress
- 2026-12-05T17:30:00+00:00 | OpenCode | planning | task card created, overlaps linked to parent card | next: Pi draft skill spec
- 2026-12-05T17:05:02+00:00 | OpenCode | in-progress | dispatched compact skill-spec draft to Pi | next: OpenCode validate
- 2026-12-05T17:05:44+00:00 | OpenCode | verification | Pi draft validated; skill file created for OpenCode | next: Operator

- 2026-12-05T17:29:02Z | OpenCode | final-confirmation | skill implemented + validated; awaiting operator | next: Operator
- 2026-12-05T17:46:36Z | OpenCode | done | added real worked example; acceptance complete | next: none
- 2026-12-05T18:59:00Z | OpenCode | final-confirmation | skill present at ~/.config/opencode/skills/vault-review-extraction/, worked example + acceptance verified | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
