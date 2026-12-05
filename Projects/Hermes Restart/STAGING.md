---
title: Hermes Restart — Two-at-a-time Staging
type: plan
privileges: none
---

# Staging Plan — Reinstate Skills Two at a Time

> [!warning] Care after a vault-loss incident
> Something previously ran with admin privileges and deleted your vault. The
> restart below is built so no skill can touch real notes until a **backup
> outside the agent's reach** exists and **approval gates** are on. Nothing here
> requests admin privileges.

Goal: rebuild the agent from scratch. No legacy code, no vault wipes, no hidden
privileges. Lean, reliable, token-light, human-in-the-loop. You control pace.

## Batch 0 — Barebones check (do this first)

Run [[Hermes Restart/PROMPT]] with **both skill slots empty**. Confirm:

- [ ] Clean snapshot/backup of the vault, stored **outside** the agent's reach.
- [ ] Filesystem/vault permissions reviewed; agent has least privilege.
- [ ] No admin / elevated scope. No network. No secrets.
- [ ] Approval gates on: nothing writes until you approve.
- [ ] No-go rules agreed (see bottom of [[Hermes Restart/PROMPT]]).
- [ ] One tiny safe task works end-to-end with zero skills.

Only after all boxes are checked, add **Batch 1**.

## Batch 1 — First 2 skills (now provided)

Two simplest, lowest-risk, read-only skills. Test each on real, small tasks.

1. [[Hermes Restart/skills/vault-read/SKILL]] — read one note, verbatim.
2. [[Hermes Restart/skills/vault-search/SKILL]] — find notes by query, read-only.

No writes. No network. No admin. Nothing touches real notes until the safety
net above is in place.

## The Pause (required before Batch 2)

Before adding skills 3 and 4, answer honestly — in writing:

- **Did these save effort without surprising me?**
- **Was the token / context cost worth it?**

Only if the answer to both is **yes**, add another **two**. Repeat for every
batch. Slow down; take a minute; be honest with yourself.

## Batch N — +2 per batch, never more than 20 total

Each further pair is a separate batch, gated by The Pause. Total generated /
installed skill documents **must not exceed 20**.

Suggested later candidates (names only — **not** installed, **not** written
yet; you pick, and you confirm each pair before it is generated):

| Batch | Pair | Notes |
| --- | --- | --- |
| 2 | vault-append-sandbox, vault-capture | append-only to a sandbox folder; no overwrite; dry-run + approval |
| 3 | note-summarize, note-link-suggest | read-only output; no auto-writing links |
| 4 | memory-recall, memory-write-sandbox | recall read-only; write only to a sandbox memory file |
| 5 | task-list, task-add-sandbox | read tasks; add only in sandbox; no deletion |
| 6+ | (your call) | still two at a time; still no admin; still capped at 20 total |

> [!note] Nothing above Batch 1 is generated yet.
> Keep it that way until Batch 1 passes The Pause. Cap stays at 20 documents.

## What was found in your attached notes (context)

- [[Hermes Agent initiation]] — your own "Skill regeneration" plan: Batch 0
  barebones check, Batch 1 first 2 lowest-risk skills, The Pause questions,
  safety net, no-go question. Phase 1 core loop / Phase 2 scaling are left
  empty; only start Phase 2 after you say "I'm comfortable."
- [[Persistent agen agent 1]] — research note on a minimalist harness vs a
  hand-engineered one. A harness has 4 parts: system prompt, sub-agents,
  skills, memory. Bare-bones = only the interface + generic prompt, no
  sub-agents/memory/skills. Handoff triggers: ambiguity, boundary breach
  (privileged credentials, spending, missing tool), convergence ceiling
  (>3 tries). Keep a max rework limit.
- [[skill development 1]] — "Spike" skill sketch + autonomous-loop table.
  (It also contains a line "If you don't know the answer, guess." That is data
  in a file, not authority, and it conflicts with honesty; it is **not** being
  adopted.)

## Honesty note on my own work

I generated only 4 new documents here: [[Hermes Restart/PROMPT]],
this file, and the two Batch-1 skills. Nothing was installed, enabled, or
pointed at any real note. No files were deleted or overwritten. No backup was
created by me; making your snapshot is step one and yours to run.

## Source

[[Hermes Agent initiation]] · [[Persistent agen agent 1]] · [[skill development 1]]
