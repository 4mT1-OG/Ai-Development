---
id: 20261205-obsidian-ownership-draft
title: Obsidian relevance ownership — consolidated planning draft
status: done
owner: opencode
source: AgentMemory/Inbox/Agent-Proposals/2026-12-05-obsidian-relevance-ownership.md
prepared_by: OpenCode
next_agent: "none"
---

# Obsidian Relevance Ownership — Consolidated Planning Draft

## Problem
The AiResearch Obsidian vault needs to stay relevant: useful structure, working plugins/config, low clutter, current links/notes, and skills/templates aligned with real workflows. Today there is no single accountable owner per area, and uncontrolled cleanup risks churn and mistakes.

## Option A — Owner + batched, controlled hygiene (recommended)
- **One owner per task.** Default maintenance executor: **Pi-Bolt** (via T1/T2 handoff). OpenCode audits/verifies and aligns to policy. Operator owns final approval for canonical deletions/merges.
- **Per task (OpenCode):** completion gate — correct folder, no duplicate, one-line log.
- **Weekly/batched (Pi-Bolt, read-only):** ONE report listing misplaced/stale/duplicate items, **batch ≤ 10 items/report**. No move/delete/rewrite while items are in active use, under unresolved tasks, unreviewed proposals, or a live migration.
- **Scan evidence format:** `{id|path}` + `issue` + `proposed_action` + `confidence: high|medium|low` + `references`. One line per finding; no inline editing of source.
- **Escalation:** if owner offline/blocked, T1 drafts the proposal and holds it in `AgentMemory/Inbox/` for the next owner; no autonomous action.
- **Routing:** acknowledged proposals → `AgentMemory/Inbox/Pending-Actions/` with `{owner, date, ack, action}`.
- **Metrics:** inbox count, root clutter count, unresolved proposals >24h.

## Option B — Real-time autonomous cleanup after every task
- Pi-Bolt auto-moves/rewrites after each task.
- **Pros:** fast. **Cons:** high flood/churn risk, accidental moves, noisy git history.

## Recommendation
**Adopt Option A.** Longevity high / safety high (approval gate) / efficiency high (batched). Option B: longevity medium, safety lower, efficiency low. Pilot 1 week, then adjust.

### Ownership matrix
| Area | Owner (default) | Support | Trigger |
|---|---|---|---|
| Vault structure/hygiene | Pi-Bolt | OpenCode verifies | weekly / drift audit / after migrations |
| Note/content relevance | Pi-Bolt (scan+propose); Operator approves deletes/canonical merges | Claudian for interactive review | weekly |
| Plugin/config health | Operator (interactive) + Claudian | OpenCode config audit | on breakage / monthly |
| Skill/template relevance | OpenCode (proposes) | Pi/Pi-Bolt provide evidence | workflow change |
| Task-board compression | OpenCode | Pi-Bolt can draft archive | log grows / end of milestone |
| Canonical memory (MEMORY/USER) | Operator approves; OpenCode applies | Pi proposes deltas | confirmed learning |

**Operating rules:** one owner per task; default executor Pi-Bolt (vault lane); Claudian = interactive maintainer when operator is inside Obsidian; OpenCode owns audit/verification; Operator owns final canonical approval.

### Recurring tasks
- **Weekly:** vault hygiene scan (T1/Pi-Bolt) → report in `AgentMemory/Reports/` (batch ≤10), ack'd items routed to `AgentMemory/Inbox/Pending-Actions/`.
- **Weekly:** stale/open task compression (OpenCode).
- **On change:** skill registry + drift audit.
- **Monthly:** plugin/config smoke check (Operator + Claudian).

## Risks
- **Over-aggressive cleanup:** moves/deletes of actively used or unreviewed items → mitigated by read-only scans, ≤10 batch, active-use guard, and Operator approval gate.
- **Owner ambiguity / shared ownership:** → one owner per task, default Pi-Bolt, escalation to Inbox (no silent action).
- **Noisy git history:** → batched reports + approval gate instead of per-task churn.
- **Stale proposals piling up:** → route ack'd items to Pending-Actions and track unresolved >24h.
- **Autonomous drift without review:** → OpenCode verifies; vague cleanup rejected.

## Decision needed from operator
1. **Approve Option A** as the ownership model (reject/supersede with reasons)?
2. **Confirm the ownership matrix** (esp. Pi-Bolt as default executor for vault hygiene; OpenCode audit; Operator final approval for canonical deletions/merges).
3. **Approve the recurring task cadence** (weekly hygiene scan + task compression, monthly plugin/config smoke, on-change skill/drift audits) and the batch ≤10 / read-only guard rules.

## Execution plan (3 steps)
1. **Formalize & route:** Write the approved ownership doc to the vault (`AgentMemory/`), log the task completion, and open the recurring-task definitions.
2. **Pilot (1 week):** Pi-Bolt runs the first read-only hygiene scan → report in `AgentMemory/Reports/` (batch ≤10, evidence format); OpenCode audits/verifies; Operator approves any canonical moves.
3. **Measure & adjust:** Track inbox count, root clutter count, and unresolved proposals >24h; review results after the pilot and finalize cadence/owners.

completedDate: 2026-12-05
