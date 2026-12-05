---
title: Loop Findings — Vault Efficiency Proposition (validation needed)
date: 2026-12-05
status: acknowledged
owner: opencode
ack_due: 2026-12-06
---

# Vault Efficiency Proposition (from 30-min loop findings)

## Evidence (loop)
- 5/5 automated health ticks OK (07:25:33Z–07:45:33Z): llama healthy, Pi-Bolt skills 9/9.
- `git_changes` stayed at **7** for the whole window => cleanup/commit gate not closed during loop.
- Scorecard not finalized in-window.
- Vault review: Skills=923 files (heavy), Inbox proposals=8, Reports=12, Tasks=1 (good), root clean.

## Problem
We have healthy checks but incomplete closure: dirty-tree drift, proposal backlog, and heavy skill-vendor bloat.

## Solution A (recommended): Controlled closure + batched hygiene
1. **Closure gate (OpenCode, per milestone/task batch):** if `git_changes>0` at end of loop, classify -> commit intended changes in one checkpoint or create one proposal.
2. **Proposal triage batch (Operator+OpenCode):** mark each Inbox proposal as acknowledged/approved/rejected/superseded; move applied ones out of Inbox.
3. **Skills bloat control (OpenCode):** keep runtime/global skills as source, keep ONE vault backup copy, remove duplicate vendor copy from vault library OR archive it (approval before delete/move).
4. **Real-time task updates:** continue TaskNotes status updates at start/progress/done.

**Pros:** low flood, reversible, clear ownership. **Cons:** needs one operator ack pass.

## Solution B: Aggressive auto-clean
- Auto-commit/auto-archive on every tick/task.
- **Pros:** fast. **Cons:** noisy history, accidental moves, low safety.

## Evaluation
- Longevity: A high / B low
- Security/safety: A high / B low
- Efficiency: A medium-high (one batch) / B low-medium (churn)

## Recommendation
**Choose A.** 

## Ask (validation needed)
Please validate/ack:
1. Approve Solution A?
2. Approve proposal triage batch now (8 Inbox items)?
3. Approve moving Archify vendor vault copy to archive/external reference (keep global install + registry)? yes/no.
