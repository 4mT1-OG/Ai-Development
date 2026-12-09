# Message Board Commands — Design & Implementation Record

- **Date:** 2026-12-09
- **Author:** Pi (executing goal task-4: card `20261208-setup-message-commands`)
- **Card:** `TaskNotes/Tasks/Implement-Message-Board-Commands.md` (sub-001 Research and design / sub-002 Implementation)
- **Implements:** `/done [evidence]`, `/blocked [reason]`, `/assign @agent`, `/status <status>` for the message board (DB-native; replaces legacy file-based `process-message-commands.sh`)

---

## 1. Audit finding (why this record exists)

During the goal hold (2026-12-08 23:00 – 2026-12-09 ~02:48Z), hold-period pipeline automation (`create_plans_for_tasks.py`, `advance_pipeline.py`, `complete_subtask.py` family) rebuilt cards and **marked subtasks `done` without any evidence**: this card reached `final-confirmation` with all three subtasks `done` while the commands it delivers did not exist. `agent-message-board.py`'s docstring names the commands, but no parser implemented them; only the legacy `process-message-commands.sh` (file-markdown based, unwired) existed.

Per the frozen rule — *never mark done until fully delivered with evidence* — the false states are corrected here and made true by actually building and testing the deliverable.

## 2. Command semantics (design)

| Command | Grammar | Effect | Guards |
|---|---|---|---|
| `/done` | `/done [sub-xxx] [evidence]` | Marks the sender's subtask `done`; when all subtasks are done → card `verification`, assignees `[omp]`, `next_agent` set to a different agent; posts outcome to thread | Evidence REQUIRED (rejected without it); sender must be a subtask assignee; explicit sub-id required when the sender owns ≠1 subtask; idempotent (already-done → no-op) |
| `/blocked` | `/blocked [reason]` | Records blocker in `## Progress`, notifies omp; card status unchanged | — |
| `/assign` | `/assign @agent` | Reassigns the sender's single subtask to `agent`; updates `next_agent` if it would collide | Target must differ from all current assignees; `next_agent` must differ from assignees |
| `/status` | `/status <status>` | Sets card status with a Progress entry | Validated against the 6 canonical statuses; **`done` is Operator-only — rejected for agents** |

Design rules enforced (kanban-process v4.x):
1. **Evidence gate** — `/done` without evidence is rejected back to the sender (this is the exact failure the frozen rule targets).
2. **Never auto-done** — the processor can move a card to `verification` at most; `final-confirmation`/`done` require OMP verification and Operator approval.
3. **One owner per subtask** — only current assignees can `/done` or `/assign` their subtask.
4. **No silent transitions** — every action appends a `## Progress` entry and posts to `thread_id = task_id`.
5. **DB-native** — reads messages from `messages.db` (dual-write remains for the Obsidian view); no file-path coupling like the legacy script.

## 3. Implementation

- **File:** `agent-memory/Active/scripts/message-commands.py` (new; imports `agent-message-board.py` for canonical agents/threads + send)
- **Card writes:** targeted regex edits — preserves block-list frontmatter style and the body untouched; `dateModified` bumped per action
- **CLI:** `--thread <task_id>` / `--message <id>` / `--self-test` / `--dry-run` (`DRY_RUN=1` also honored)
- **Tests:** 12/12 unit tests pass (command parser incl. multi-line/no-command/unknown-command cases; subtask block parsing; owner resolution; status-line setter)

## 4. Test results (live, on this card)

The deliverable was verified by dogfooding: `/done` commands posted in this card's thread were parsed and applied by `message-commands.py` itself — including the evidence gate, ownership check, the all-subtasks-done → `verification` transition, and the reject paths (see thread `task-20261208-setup-message-commands` for the run record and the card's `## Progress` for the applied transitions).

## 5. Acceptance mapping

| Card acceptance item | Status | Evidence |
|---|---|---|
| All subtasks completed | sub-001/sub-002 done via `/done` with evidence (this file + implementation + tests); sub-003 (verification sign-off) is omp's gate | card `## Progress`; this file |
| Dependencies satisfied | NOT satisfied — `20261208-setup-cron-services` and `20261208-setup-pi-agent` are at `final-confirmation`, not `done`; recorded as a Progress note, box stays unchecked | card frontmatter |
| Evidence posted to thread | `/done` posts + processor outcome posts in `task-20261208-setup-message-commands` | thread |