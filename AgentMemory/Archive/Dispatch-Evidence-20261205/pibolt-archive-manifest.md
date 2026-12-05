# Move Manifest — TaskNotes/Tasks → TaskNotes/Archive (status: done, 9 cards)

Vault root: /home/amti/AiResearch
Generated read-only: no files edited, moved, created or deleted.

## Manifest

- /home/amti/AiResearch/TaskNotes/Tasks/30-min-loop-scorecard.md -> /home/amti/AiResearch/TaskNotes/Archive/30-min-loop-scorecard.md | incoming wikilinks: none
- /home/amti/AiResearch/TaskNotes/Tasks/Ajustment.md -> /home/amti/AiResearch/TaskNotes/Archive/Ajustment.md | incoming wikilinks (outside Tasks): none
- /home/amti/AiResearch/TaskNotes/Tasks/Be direct and clear.md -> /home/amti/AiResearch/TaskNotes/Archive/Be direct and clear.md | incoming wikilinks (outside Tasks): Projects/Agent-Skill-Workflow-Program.md:20 (`- uid: "[[Be direct and clear]]"` blockedBy entry); also mentioned by basename (no wikilink) in AgentMemory/Tasks/BOARD.md:21 and AgentMemory/Reports/2026-12-05-kanban-stress-test.md
- /home/amti/AiResearch/TaskNotes/Tasks/Need to review.md -> /home/amti/AiResearch/TaskNotes/Archive/Need to review.md | incoming wikilinks (outside Tasks): none; referenced by basename (no wikilink) in AgentMemory/Tasks/BOARD.md:21 and AgentMemory/Reports/2026-12-05-kanban-stress-test.md; plain path entry in .obsidian/workspace.json:270
- /home/amti/AiResearch/TaskNotes/Tasks/Not enough.md -> /home/amti/AiResearch/TaskNotes/Archive/Not enough.md | incoming wikilinks (outside Tasks): none; mentioned by basename (no wikilink) in AgentMemory/Tasks/BOARD.md:21; plain path entry in .obsidian/workspace.json:269
- /home/amti/AiResearch/TaskNotes/Tasks/Option A.md -> /home/amti/AiResearch/TaskNotes/Archive/Option A.md | incoming wikilinks: none
- /home/amti/AiResearch/TaskNotes/Tasks/Vault optimisation - compression consolidation skills.md -> /home/amti/AiResearch/TaskNotes/Archive/Vault optimisation - compression consolidation skills.md | incoming wikilinks: none; referenced by full path (not a wikilink) in AgentMemory/Plans/2026-12-05-vault-optimisation-plan-DRAFT.md:5,122
- /home/amti/AiResearch/TaskNotes/Tasks/With loop findings propose changes.md -> /home/amti/AiResearch/TaskNotes/Archive/With loop findings propose changes.md | incoming wikilinks: none
- /home/amti/AiResearch/TaskNotes/Tasks/triage-agent-proposals.md -> /home/amti/AiResearch/TaskNotes/Archive/triage-agent-proposals.md | incoming wikilinks: none

## Notes for the move (not executed)

- 3 of the archived cards are `blockedBy` targets of other cards; re-point those references before/at the move:
  - `Ajustment.md` is the blockedBy target of `With loop findings propose changes.md` (also in the done set).
  - `Need to review.md` is the blockedBy target of `obsidian-relevance-ownership-decision.md` (status: final-confirmation, stays in Tasks/).
  - `Not enough.md` is the blockedBy target of `triage-agent-proposals.md` (also in the done set).
- 1 live outside-Tasks wikilink requires updating: `Projects/Agent-Skill-Workflow-Program.md` (`blockedBy` entry `- uid: "[[Be direct and clear]]"`).
- `AgentMemory/Tasks/BOARD.md:21` names the same three cards as `[[...]]` in prose describing this archive tiering plan, and `AgentMemory/Reports/2026-12-05-kanban-stress-test.md` mentions two of them by basename only (no wikilink).
- `TaskNotes/Archive/` does not exist yet (vault currently has only `Tasks/` and `Views/`); it would need to be created at move time.
- Cards to archive all report `progress` as Done/merged (all `dateModified` 2026-12-05).

Checks performed:
- Read frontmatter of all 16 files in TaskNotes/Tasks; 9 have `status: done`.
- Grepped entire vault (excluding TaskNotes/Tasks) for wikilinks to each of the 9 basenames, plus basename/plain-path mentions to catch non-wikilink references.
Checks not performed:
- No linting/validation of the resulting links, no edits, no moves.