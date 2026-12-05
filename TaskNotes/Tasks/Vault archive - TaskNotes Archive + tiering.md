---
id: 20261205-vault-archive-tiering
title: "Vault archive: TaskNotes/Archive + tiering"
status: verification
priority: normal
projects:
  - "[[Agent-Skill-Workflow-Program]]"
assignees:
  - Pi-Bolt
  - OpenCode
tags:
  - task
  - vault
  - archive
dateCreated: 2026-12-05T19:59:00Z
dateModified: 2026-12-05T19:59:00Z
owner: Pi-Bolt
next_action: Pi-Bolt scopes the move; OpenCode verifies evidence before final confirmation
next_agent: none
progress: "Proposition: create the archive layer specified in three places but present in zero."
---

Implements Phase 4 of `AgentMemory/Plans/2026-12-05-vault-optimisation-plan-DRAFT.md` (archived there as "4 — Archive completed tasks").

## Problem
The archive layer is specified in three places and exists in none:
- `_mdbase/settings/dev.tasknotes.md` + `.obsidian/plugins/tasknotes/data.json` → `archiveFolder: TaskNotes/Archive`, but the folder does not exist.
- The vault-optimisation plan and the `Vault optimisation - compression consolidation skills` card both rule "completed tasks → `TaskNotes/Archive/` + one summary line".
- `.obsidian/workspace.json` still references `AgentMemory/Archive/Kanban-Cleared-20261205/` and a `MANIFEST.txt` that are absent on disk and absent from git history.

TaskNotes will not move anything on its own: `moveArchivedTasks: false` and `auto_archive: false` for every status. So the 9 `done` cards in `TaskNotes/Tasks/` stay there permanently — the exact unbounded-growth failure the Program's anti-flood rule targets.

## Scope
- Create `TaskNotes/Archive/` (TaskNotes' configured `archiveFolder`; keeps one canonical archive location rather than splitting between `TaskNotes/Archive` and `AgentMemory/Archive`).
- Move the 9 `done` cards out of `TaskNotes/Tasks/` with **one summary line each** (no deletion — git + hourly auto-backup are the safety net).
- Define the tier boundaries the plan left open: Active (working) / Reference (durable, indexed) / Archive (completed). Answer the plan's open question "TaskNotes/Archive vs AgentMemory/Archive" — resolved to `TaskNotes/Archive` for task cards, `AgentMemory/Archive/` for applied proposals and non-task artifacts.
- Leave the recurring `Pi-Bolt task queue watch` card in place.

## Out of scope
- Deleting anything (approval-gated, and not needed).
- Rewriting note bodies beyond the summary line.
- The Reference-tier index work (that stays Phase 6 of the plan).

## Acceptance
- `TaskNotes/Archive/` exists and contains the 9 moved cards.
- Each moved card has one summary line recording where it went and why.
- Cross-references still resolve: `[[Need to review]]` and `[[Not enough]]` are targets of `blockedBy` in active cards (`obsidian-relevance-ownership-decision`, `triage-agent-proposals`), and `Projects/Agent-Skill-Workflow-Program.md` references `[[Be direct and clear]]`. Update or re-point those before/at the move.
- `agent-status.sh --check` reports all active cards passing after the move.
- `agent-status.sh` lists only non-archived cards.

## Risks / rollback
| Risk | Impact | Mitigation | Rollback |
|---|---|---|---|
| A `blockedBy`/`[[link]]` breaks when a card moves | Med | Resolve links first; move last | `git checkout` the pre-move commit; hourly auto-backup also covers it |
| Move is mistaken for a delete | Low | Move only, no deletion, summary line per card | Same as above |

## Progress
- 2026-12-05T19:59:00Z | OpenCode | proposition | card created from operator request; scoping defined; awaiting owner pickup | next: Pi-Bolt
- 2026-12-05T20:35:00Z | OpenCode | verification | Pi-Bolt PASS on cloud: move manifest produced, read-only, 9 done cards + incoming-wikilink map; 2 live wikilink sites outside Tasks/ (Program:20 `[[Be direct and clear]]`, BOARD.md prose) + `.obsidian/workspace.json` stale paths. Confirms archive can be prepared without breaking links | next: Pi-Bolt