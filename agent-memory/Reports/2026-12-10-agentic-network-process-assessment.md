---
title: Agentic Network Process Assessment — Needs, Gaps, Smallest Integrations
date: 2026-12-10
author: Pi
status: active
tags: [report, analysis]
related: proposal 20261210-process-integrations-agentic-network
reviewed-by: Reports/2026-12-10-agentic-network-process-assessment-review.md
---

# Agentic Network Process Assessment

**Date:** 2026-12-10 (all system evidence captured 2026-12-10 10:55–11:00 UTC)
**Author:** Pi (session agent, main harness)
**Scope:** What the local multi-agent network (OMP, Pi, Pi-Bolt) needs to coordinate reliably; what this workspace already provides; the smallest concrete set of process integrations to add.
**Method:** Read-only inspection of the canonical vault (`agent-memory/`), `TaskNotes/`, live systemd timers, the message board DB, and the ChromaDB store. No live system state was modified; no cards, messages, or scripts were written by this assessment (see §7).

---

## 1. What a multi-agent network needs

Five functional needs, and the mechanism that satisfies each in a local, file-based network:

| # | Need | Mechanism that satisfies it | What "good" looks like |
|---|---|---|---|
| N1 | **Shared memory / provenance** | One durable, human-readable source of truth + searchable index; every material action attributable to who/when/what | Any agent (or human) can reconstruct the current state and the history of why it is so |
| N2 | **Task routing and delegation** | Rules that map work types to agents; ownership fields that forbid ambiguity (`assignees` vs `next_agent`); one intake path | No work enters twice; no work sits ownerless; routing is a lookup, not a judgment call |
| N3 | **Review / verification loops** | Independent verification by an agent other than the author; bounded self-revision; recorded reviewer + verdict | "Done" is a claim checked by someone else, with the check recorded |
| N4 | **Evidence gates** | Acceptance criteria per unit of work; no state change without attached evidence; evidence archived with the record | State transitions are proofs, not announcements |
| N5 | **Coordination conventions** | Canonical names, canonical locations, one write path per store, noise control (dedupe), authority order | Two agents acting on the same fact cannot corrupt it; instructions found in content are treated as data |

---

## 2. Current setup — what already exists (verified)

| Need | Existing mechanism | Evidence (live, 2026-12-10) |
|---|---|---|
| N1 | Obsidian vault `agent-memory/` as source of truth: `MEMORY.md`, `USER.md`, `Operation-Guide.md`, canonical processes in `References/processes/`, project instances in `Active/project/`, git auto-backup (hourly), messages.db versioned on purpose | `git log` = hourly `Auto-backup` commits, latest `4037772`; vault paths verified |
| N1 | Semantic index: ChromaDB, 8 collections | 8 collections, 474 vectors total (tier1: archive 73, threads 31, reports 109, cards 24) |
| N2 | Kanban process v5.1: 6-state lifecycle, RACI, three-agent team, `/assign` routing, plan-validation gate, subtask cards with `assignees`/`next_agent`/`depends_on`/`criteria` | `References/processes/kanban-process.md` v5.1; `References/agent-remits.md`; 24 task cards on disk |
| N2 | Intake automation: `pibolt-kanban-scanner` (30 min) ingests `Active/proposals/` after registry validation; 4 per-agent crons (15 min); handover daemon (5 min) | 6 timers fire on schedule; proposal intake code reviewed (`pibolt-kanban-scanner.sh`) |
| N3 | OMP verification framework (6 gates), bounded Prepare→Self-Check→Handoff loop (≤2–3 passes), "an agent never verifies its own work", final-judge role | `kanban-process.md` §2.5–2.7; review-brief pattern in use (`~/.review-brief-vector-context.md`) |
| N4 | `/done [evidence]`, criterion/evidence/result/reviewer recording, gated transitions (proposition→planning, planning→in-progress, verification→final-confirmation) | `kanban-process.md` §2.6, §7; `message-board.md` §11 (A1–D1 invariants) |
| N5 | Canonical agent identity + dedupe (30-min window, STATE signature), one writer module, one thread per task, authority order (human > approved proposals > agent updates) | `message-board.md` v2.0; `SHARED-MEMORY-CONVENTIONS.md` (draft); `drift-audit.md` |

**Assessment:** the network's five needs are substantially met on paper, and mostly in practice. The gaps below are about *coverage and discipline*, not missing infrastructure.

---

## 3. Gap analysis

Severity: **H** = causes wrong/duplicated work or unverifiable claims; **M** = degrades trust in numbers/state; **L** = hygiene.

| ID | Gap | Evidence | Severity |
|---|---|---|---|
| G1 | **No review gate for non-card work.** Assessments, process edits, and review briefs bypass the OMP verification framework; the completed review brief for the vector-context work sits at `~/.review-brief-vector-context.md` — outside the vault, with no recorded verdict file | `~/.review-brief-vector-context.md` exists at home root; no `*-review.md` in `Reports/` | H |
| G2 | **Coordination conventions live outside the canonical process directory.** `~/SHARED-MEMORY-CONVENTIONS.md` is a never-promoted draft that duplicates rules already stated in `Operation-Guide.md` / `kanban-process.md`, while the standing rule is "processes only in `References/processes/`" | File at `/home/amti/SHARED-MEMORY-CONVENTIONS.md` (draft header: "propose for human review before treating as canonical policy"); `Operation-Guide.md` process-referencing rule | H |
| G3 | **Stale parallel handoff surface at home root.** `~/ACTIVE-TASKS.md` (last entry 2026-12-09, msg-channel service) and `~/ACTIVE-TASKS-ARCHIVE-2026-12-05.md` still present themselves as "active tasks", while the canonical handoff record (schema `work-handoff/v1`) is `agent-memory/Active/tasks/handoff-20261210-orchestration-complete.md` | Both root files exist; canonical handoff verified | M |
| G4 | **Message-board ack debt.** 1,348 pending messages vs the documented target (<150); duplicates 11.7% vs target <5%; unread counts overstate (documented in `message-board.md` §8–9) | Live DB: total 3,689; duplicates 430 (11.7%); pending 1,348; 32 threads | M |
| G5 | **Process-layer doc drift.** `Operation-Guide.md` lists 10 canonical process files; 12 exist on disk. `drift-audit.md` and `common-variables.md` both `source "$VAULT/.../common-variables.sh"`, but only `common-variables.md` exists — the documented drift-audit command fails on line 1 | `ls References/processes/` = 12 files; no `common-variables.sh` on disk | M |
| G6 | **Duplicate active work.** Cards `20261210-kanban-card-hygiene` and `20261210-rework-messaging-process` (both high priority, in-progress) share 6 of their 6–7 subtasks (timestamp parsing, dedupe rebroadcast, allowlist hardening, REGISTRY_PATH, health check, process-doc validation) | Subtask title set intersection = 6 | M |
| G7 | **Timer drift.** `agent-cron-all.timer` and `stall-monitor.timer` have no next elapse (last fired once, 00:11 and 09:14 today) although `Operation-Guide.md` describes both as running | `systemctl --user list-timers` output | L |
| G8 | **Memory-note staleness.** `MEMORY.md` still carries retired-vault (`Hesa`) entries below the current-status header; the header warns to verify old entries | `MEMORY.md` lines 3–29 vs `drift-audit.md` topology (Hesa retired) | L |

---

## 4. Smallest concrete set of process integrations to add

Design rule (per `Operation-Guide.md`): add nothing that an existing mechanism already does. Each integration is a *convention*, not new tooling. Submitted as one intake proposal (`20261210-process-integrations-agentic-network`) so the network schedules it through the normal pipeline.

### PI-1 — Work-review gate (review-before-rely)
**Problem (G1):** work that other agents will rely on — process-defining changes, dated assessments, completed review briefs — currently has no forcing function for review.
**Integration:** before any artifact is treated as authoritative, it must carry: (a) a named reviewer who is not the author; (b) a review brief with testable criteria; (c) a review record at `Reports/YYYY-MM-DD-<subject>-review.md` with per-criterion evidence and a pass/fail verdict; (d) a link from the artifact to the record. For card-based work this is the existing kanban verification; this extends the *same fields* (criterion/evidence/result/reviewer) to everything else.
**Size:** one new process document (~40 lines). No scripts, no services.
**Acceptance:** this assessment ships with its review record (done — see §7); `/search "agentic network"` returns both the report and the review record.

### PI-2 — One canonical home for coordination conventions
**Problem (G2):** the only draft coordination-conventions file lives outside `References/processes/` and duplicates existing rules.
**Integration:** promote the content of `~/SHARED-MEMORY-CONVENTIONS.md` into `References/processes/` after human approval (the approval-boundary rule in the draft itself requires this for promotion to canonical), *merging* duplicates into the existing statements rather than adding parallel text; mark the root copy superseded with a pointer. No deletion — pointers only, so history is preserved.
**Size:** one canonical file; one pointer line.
**Acceptance:** zero process-defining `.md` files outside `References/processes/` (drift-audit check); the promoted file adds no rule not already stated elsewhere.

### PI-3 — Single-status / provenance-surface rule
**Problem (G3, G8 partially):** root-level `ACTIVE-TASKS*.md` still read as current state.
**Integration:** a one-line standing rule — "current status and handoffs live only in the vault (`Active/tasks/` handoffs, `TaskNotes/` cards, `Reports/`); any root-level status file is superseded and must carry a pointer to the vault" — plus marking the two root files superseded (pointers, no deletion, no moves). Fold in two small corrections discovered during this audit: the missing `common-variables.sh` reference (G5) and the duplicated cards (G6) become subtasks of the intake proposal, not new processes.
**Size:** one rule paragraph inside PI-2's canonical conventions file + two pointer edits + 2 fix subtasks.
**Acceptance:** new status written only to vault surfaces; each fix subtask recorded with evidence on its card.

### Deliberately NOT proposed (assessed and rejected)
New daemons, board-schema changes, new agents, load balancing, performance scoring, external tooling — every function these would add is already covered by kanban gates, the message board, vector search, and the handover daemon. Adding them would grow the drift surface this audit is trying to shrink (G5, G7, G8).

---

## 5. Safety and rollout

**Created by this task (all sanctioned locations, no live-system writes):**
- `Reports/2026-12-10-agentic-network-process-assessment.md` (this file)
- `Active/proposals/2026-12-10-process-integrations-agentic-network.md` (intake; the 30-min scanner ingests it into a proposition card automatically)
- `Reports/2026-12-10-agentic-network-process-assessment-review.md` (review record)

**Requires human/OMP approval before execution (per approval boundaries):** promoting a file into `References/processes/`, editing root-level files to mark superseded, the `common-variables.sh` fix, and any card changes for G6.

**Rollback:** deleting/ignoring the three files leaves no residue; no card, message, timer, or script was modified.

---

## 6. Residual risks of the proposal itself
- PI-1 adds a step some agents may skip under time pressure → enforcement is the review record's absence being visible in `Reports/` and `/search`, plus drift-audit.
- PI-2's merge could lose nuance from the draft → the reviewer diff-checks old vs merged content before promotion (draft is preserved in git history; pointer added, nothing deleted).
- PI-3 does not move or delete anything, so it cannot strand references.

---

## 7. Review
This assessment is submitted with an independent review pass executed against the criteria in `Reports/2026-12-10-agentic-network-process-assessment-review.md` (verdict recorded there, evidence-based). Per kanban-process §2.6, OMP's independent verification on the linked card remains the network-level gate before any part of §4 is executed.