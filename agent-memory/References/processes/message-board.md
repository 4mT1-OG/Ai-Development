---
title: Message Board Process
date: 2026-12-09
status: active
owner: omp
version: 2.0
supersedes: kanban-process.md §6 messaging rules (kept there as a summary)
---

# Message Board Process v2.0

The message board is the team's communication log: one SQLite table, one thread per task,
rendered into Obsidian as read-only notes. This document is the canonical rule set.

## 1. Architecture (who owns what)

| Layer | Path | Role |
|---|---|---|
| **State (source of truth)** | `TaskNotes/Messages/messages.db` | every message, one row |
| **View (derived)** | `TaskNotes/Messages/<msg-id>.md` | Obsidian reading surface; gitignored; rebuildable |
| **Writer** | `agent-memory/Active/scripts/agent-message-board.py` | **the only supported write path** |
| **Escalation** | Kanban card + thread | status transitions stay on the card, not in messages |

**Rules:**
- **Only the module writes.** Crons, scanners and dispatchers must call `send_message(...)`;
  they must not `INSERT` directly. Direct inserts skip dedupe and canonical ids.
- **Markdown is never read by agents.** It exists for the Operator. If it is stale or deleted,
  regenerate it:
  ```bash
  python3 agent-memory/Active/scripts/agent-message-board.py export
  ```
- **One task = one thread.** `thread_id = task_id`, always equal to the task id.
  `canonical_thread()` enforces it (legacy `task-`-prefixed values are stripped).

## 2. Identity

- Canonical names: `omp`, `Pi`, `Pi-Bolt`, `OpenCode`, `Operator`, `Freebuff`, `system`, `agent-manager`.
- `canonical_agent()` fixes case and known typos on write (`operator` → `Operator`,
  `omp-Bolt`/`pi-bolt` → `Pi-Bolt`, `opencode`/`open-code` → `OpenCode`, `freebuff` → `Freebuff`). Do not add new spellings; fix the caller.
- `Freebuff` is a **human-launched** identity only: it has no `agent-manager` tool and no
  non-TUI mode (no `--acp`, no headless), so it can read its inbox and post evidence, but it
  cannot be spawned, messaged or revived through `agent-manager`. See
  `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md`.
- `to_agent` is the recipient who must act. It is not a CC list.

## 3. Message lifecycle

```
pending ──ack──> read ──(normalize)──> archived?   (no archive step yet)
   │
   └──(identical repeat inside 30 min)──> not written at all
```

| Status | Meaning | Set by |
|---|---|---|
| `pending` | addressed to `to_agent`, not yet acked | `send_message()` |
| `read` | recipient has picked it up | `ack <agent> <thread>` |
| `duplicate` | exact repeat; kept for audit, hidden from the view | `normalize` |

- **Ack is the agent's job.** The per-agent cron posts the next required action **as
  `system`** (nudge or gated transition) and does not ack on the agent's behalf; the agent
  acks with `ack <agent> <thread>` (or `inbox <Agent> --ack`) once it has read and acted.
  Without an ack the message stays `pending` and unread counts overstate.
- **Unread** = `status='pending' AND to_agent=<me> AND from_agent<><me>`. List it with
  `inbox <Agent>`; `inbox <Agent> --ack` lists and acks in one step.
- Statuses `proposition`, `planning`, `in-progress`, `verification`, `verified`,
  `final-confirmation` appear in message **content** (the `STATE:` signature for
  dedupe/verification). Canonical task state lives on the Kanban card (see
  `kanban-process.md`). Do not write task state as a separate message field.

## 4. Idempotency (the noise rule)

`send_message()` refuses to create a second row when **thread + from + to + content** match
a row from the last **30 minutes**; it returns the existing message id instead (and writes no
markdown). This exists because cron loops re-posted identical ACKs every tick: on 2026-12-09,
**454 of 950 rows (48%) were exact repeats**, the worst being one ACK 33 times.

What that means in practice:
- ACK/notify text must describe a **state change**, not a tick. Include the state signature
  (`status|dateModified|next_agent`) when the same wording could recur.
- If a message must genuinely repeat (e.g. a reminder after the window), make it differ —
  a timestamp alone is enough — or raise the window deliberately.
- Do **not** work around dedupe by writing to the DB directly.

## 5. Writers and message types

| Writer | Cadence | What it may post |
|---|---|---|
| `pibolt-kanban-scanner` | 30 min | new proposition assigned, execution handoff |
| `agent-cron` (`Pi`, `Pi-Bolt`, `omp`, `Operator`) | 15 min | posts as `system`: nudges (PLANNING REQUIRED / PLAN REJECTED / PLAN APPROVED / ACTION REQUIRED / VERIFICATION PENDING / OPERATOR APPROVAL REQUIRED) plus 3 gated transitions |
| `task-handover-daemon` (now `agent-idle-handoff.sh`) | 5 min | HANDOVER REQUEST / NOTIFICATION, TASK READY, COMPLETION, FINAL-CONFIRMATION — once per state signature |
| `omp-cron` (runs `agent-cron.py omp`) | 15 min | stalled-task fallback dispatch, coordination |
| agents (manual) | on action | `/done [evidence]`, `/blocked [reason]`, `/assign @agent`, results |

**Every notification must end with `STATE: [<status>|<dateModified>|<next_agent>]` so repeat
suppression is verifiable by eye.**

## 6. Read/write contract for agents

1. `get_messages(to_agent=me)` → messages addressed to me, oldest first.
2. `get_thread_messages(thread)` → full task history before acting.
3. Act, then post the result on the same thread; notify `next_agent` only on handoff.
4. `ack` the thread when done.
5. Never change a card's status from a message write; status lives on the card (see
   `kanban-process.md`).

## 7. Maintenance (run as Operator/omp)

```bash
B=agent-memory/Active/scripts/agent-message-board.py
python3 $B normalize          # canonical threads/names + flag duplicates (never deletes)
python3 $B export             # rebuild the Obsidian markdown view
python3 $B unread omp         # unread count for one agent
python3 $B inbox omp          # list pending messages for one agent
python3 $B inbox omp --ack    # list and ack them
python3 $B ack omp task-<id>  # ack one thread
```

`normalize` is idempotent and safe on a live board (WAL, 30 s busy timeout). Back up first:
`cp TaskNotes/Messages/messages.db /tmp/agent-backups/msgboard-$(date +%F)/`.

Retention: no row is ever deleted. Duplicates are flagged; `read` rows stay as history.
The board is ~480 live rows / 1.9 MB at this cadence — revisit retention (archive `read`
rows older than 30 days) only if it passes 10k rows or 50 MB.

## 8. Known limits (fix before trusting the numbers)

- The markdown view is refreshed by `export` (and by new sends); ack changes do not rewrite
  notes, so a note's `status:` can lag the DB.
- Dedupe is time-windowed, not state-hashed: a 31-minute cron with identical text will still
  repeat.
- `messages.db` is tracked in git on purpose: it is the only versioned record of the board
  (the notes are gitignored). Expect the binary to change; that is not drift.
- The Kanban scanners (`pi-kanban-scanner`, `pibolt-kanban-scanner`) read the board
  read-only and do not ack.

## 9. Health check

```bash
python3 - <<'PY'
import sqlite3
c=sqlite3.connect('TaskNotes/Messages/messages.db')
q=lambda s: c.execute(s).fetchone()[0]
print("live", q("select count(*) from messages where status<>'duplicate'"),
      "duplicates", q("select count(*) from messages where status='duplicate'"),
      "pending", q("select count(*) from messages where status='pending'"),
      "threads", q("select count(distinct thread) from messages"))
print("legacy task- prefixed threads", q("select count(*) from messages where thread like 'task-%'"))
PY
```

Targets: 0 rows with the `task-` prefix (thread_id = task_id), duplicate share under 5%,
`pending` under one day of traffic (~150).

## 10. Auto-Archive Policy

- **Auto-archive on completion**: When a task reaches `done`, the message thread is
  marked `read` in the DB and the task card is moved to `TaskNotes/Archive/`.
- **Auto-archive old read messages**: Messages with `status='read'` older than 30 days
  are candidates for archival (flagged by `normalize`, archived by Operator).
- **Archive threshold**: Revisit retention only if board passes 10k rows or 50 MB.

## 11. Shared Loop Protocol (from v5.0 kanban-process)

The Shared loop (2026-12-08-shared-loop-proposal) defines six atomic invariants. They are
enforced as process rules; evidence is required before any transition to `done`.

- **A1 - Read-only invariance checks.** Verify 1 taskid = 1 thread = 1 message board
  (thread_id = task_id), single source of truth, no hidden context. Check-only: no writes.
- **A2 - Active mode gated on operator go-ahead.** Any mutation (status change, dedupe,
  card edit) requires operator approval; the automation never deletes DB rows on its own.
- **B1 - Template fix.** Task cards carry their own necessary acceptance criteria (no
  copy-pasted boilerplate); each card's `## Acceptance Criteria` reflects its objective/plan.
- **B2 - Card sync.** Task card status is synced with the message thread status
  (status flow: proposition → planning → in-progress → verification → final-confirmation → done).
- **C1 - Completion loop.** A task reaches `done` only via `/done [evidence]` after all
  subtasks and acceptance criteria pass; subtask completion requires evidence links in the
  message thread; rework loops at most 2 passes before escalation.
- **D1 - Idle-handoff daemon.** `agent-idle-handoff.sh`: once-per-state notifications,
  notification-only, never sets status.

---

*Canonical message board rules v2.0. Supersedes kanban-process.md §6 messaging rules.
See `kanban-process.md` v5.0 §6 for process integration.*