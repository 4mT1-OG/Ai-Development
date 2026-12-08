---
title: Loop Findings — Vault Efficiency Proposition (validation needed)
date: 2026-12-05
status: superseded
owner: opencode
ack_due: 2026-12-06
---

# Vault Efficiency Proposition (from 30-min loop findings)

## Evidence (loop)
- 5/5 automated health ticks OK (07:25:33Z–07:45:33Z): llama healthy, Pi-Bolt skills 9/9.
- `git_changes` stayed at **7** for the whole window => cleanup/commit gate not closed during loop.
- Scorecard not finalized in-window.
- Vault review: Skills=923 files (heavy), Inbox proposals=8, Reports=12, Tasks=1 (good), root clean.
- **Post-loop current state:** Inbox proposals now 6 acknowledged (2 applied archived); Archify vendor copy archived (Skills bloat reduced); git checkpoint committed.

## Problem (clear)
Healthy checks pass, but **closure is incomplete**, so each loop leaves drift:
- Dirty tree: `git_changes` stayed at **7** for the whole window => cleanup/commit gate never closed.
- Proposal backlog: **8** Inbox proposals un-triaged.
- Skill-vendor bloat: **923** Skills files (heavy); duplicate vendor copy in the vault library alongside runtime/global source.
- No scorecard finalized in-window; TaskNotes real-time updates stopped.

## Solution A (recommended): Controlled closure + batched hygiene
**When:** one operator ack pass after this loop; apply per-milestone, not every tick.

**Steps (who / when / action):**
1. **Closure gate — OpenCode, end-of-loop per batch:** if `git_changes>0`, classify changes -> either commit intended changes in one checkpoint, or open one proposal. Blocks the loop from closing while drift remains. **DONE** (git checkpoint committed).
2. **Proposal triage — Operator + OpenCode, one batch:** tag each Inbox proposal acknowledged / approved / rejected / superseded; move applied ones out of Inbox. **DONE** (6 remaining, 2 applied moved to archive).
3. **Skills bloat — OpenCode (approval first):** keep runtime + global skills as source; keep exactly ONE vault backup copy; remove/archive the duplicate vendor copy. Delete/move only after approval. **DONE** (Archify vendor copy archived; global install + registry intact).
4. **Task cadence — OpenCode:** resume TaskNotes status updates at start/progress/done. **DONE** (real-time TaskNotes updates + queue watch active).

**Pros:** low flood, reversible, clear ownership. **Cons:** needs one operator ack pass.

## Solution B: Aggressive auto-clean
- Auto-commit/auto-archive on every tick/task.
- **Pros:** fast, hands-off. **Cons:** noisy history, accidental moves, low safety, higher merge/undo cost.

## Evaluation
| Axis | A | B |
|------|---|---|
| Longevity | high (sustained closure) | low (churn) |
| Security/safety | high (approval gates, reversible) | low (auto-moves) |
| Efficiency | medium-high (one batch) | low-medium (repeat churn) |

## Recommendation
**Choose A.**

## Risks & rollback
- **Skill copy move/delete:** risk of losing the only functional copy. Rollback: keep global install + registry intact; snapshot the archive path before removing the vendor copy; require explicit approval before any destructive op.
- **Batched commits:** risk of bundling unrelated changes. Rollback: `git_changes` stays inspectable per checkpoint; revert any checkpoint via the committed message.
- **Proposal triage:** risk of mis-tagging. Rollback: keep triage tags in git metadata / a side manifest so they can be undone; applied proposals stay in git history.
- **Loop gate:** if any step is skipped, the loop stays open (safe default) — no auto-close.

## Validation questions (explicit — yes/no each)
1. Approve Solution A (the four steps above)?
2. Approve the proposal triage batch now — **8 Inbox items**?
3. Approve moving the Archify vendor vault copy to archive/external reference, keeping the global install + registry? (yes/no)
4. **Answered (Operator):** Loop is always active. Cadence: 30 min when projects/tasks available; if none, back off to 1 hour, then 2 hours. (No fixed close.)

## Completion criteria
- [x] All 4 validation questions answered (yes/no). Evidence: Q1=A approved, Q2=approved, Q3=yes, Q4=always active 30m; if no projects 1h then 2h.
- [~] Actions executed: closure checkpoint committed, proposal triage batch (2 applied archived), Archify vendor copy archived, TaskNotes cadence resumed (partial).

## Superseded 2026-12-06 (Phase 3, data-management plan)
The measured failure ("git_changes stuck at 7 => closure never closes") is handled by the hourly obsidian-git auto-backup, which commits every hour; the 25 dirty files at 00:40Z are the normal inter-backup window, not stalled closure. Card-level closure is enforced by `agent-status.sh --check` (4/4). No further action; kept for the audit trail.
