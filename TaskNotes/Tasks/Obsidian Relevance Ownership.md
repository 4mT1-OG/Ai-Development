---
id: 20261208-obsidian
title: Obsidian Relevance Ownership
status: planning
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.210274Z
dateModified: 2026-12-08T22:52:01Z

subtasks:
  - id: sub-001
    title: Research ownership model for Obsidian vault
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: in-progress
  - id: sub-002
    title: Define ownership boundaries and responsibilities
    assignees: [Pi]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Document ownership model and create handoff protocol
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-002]
    status: pending

---

# Obsidian Relevance — Responsibility (Brainstorm)

## Goal
Keep the AiResearch Obsidian vault relevant: useful structure, working plugins/config, low clutter, current links/notes, and skills/templates aligned with real workflows.

## Detailed plan (2 solutions)

### Solution A (recommended): Owner + batched hygiene (controlled)
- **Per task (omp owner):** completion gate (correct folder, no duplicate, one-line log).
- **Weekly/batched (Pi-Bolt owner, T1 read-only scan):** produce ONE report listing misplaced/stale/duplicate items with proposed action. **Batch size max 10 items per report.** **Do NOT clean when:** items are in active use (open/ACTIVE-TASKS references), unresolved tasks, unreviewed proposals, or under a live migration. Scans are read-only; no move/delete/rewrite happens without approval.
- **Scan evidence format:** each finding as `{id|path}` + `issue` (misplaced/stale/duplicate/broken) + `proposed_action` + `confidence: high|medium|low` + `references` (task/notes). One line per finding; no inline editing of source.
- **Escalation if owner unavailable:** if the responsible owner is offline/blocked, T1 (Pi-Bolt) drafts the proposal and holds it in `AgentMemory/Inbox/` for the next available owner; no autonomous action taken. Do not silently act as an unconfirmed owner.
- **Proposal routing after ack:** acknowledged proposals are moved to `AgentMemory/Inbox/Pending-Actions/` with `{owner, date, ack, action}`, not left untracked in the inbox.
- **Review (omp):** validate evidence; reject vague cleanup.
- **Approval (Operator):** required for delete/merge/canonical moves.
- **Metrics:** inbox count, root clutter count, unresolved proposals >24h.

### Solution B: Real-time autonomous cleanup after every task
- Pi-Bolt auto-moves/rewrites after each task.
- Pros: fast.
- Cons: high flood/churn risk, accidental moves, noisy git history.

### Evaluation (longevity/security/efficiency)
- Longevity: A high / B medium.
- Security/safety: A high (approval gate) / B lower.
- Efficiency: A high (batch) / B low (constant churn).

**Recommendation:** Solution A. Pilot for 1 week, then adjust.

## Recommendation (one responsible owner per task)

| Area | Responsible owner (default) | Support | Trigger |
|---|---|---|---|
| Vault structure/hygiene (clutter, archive, naming) | **Pi-Bolt** (delegated executor) | omp verifies | weekly / drift audit / after migrations |
| Note/content relevance (stale notes, duplicates, broken links) | **Pi-Bolt** for scan + proposal; **Operator** approves deletions/canonical merges | Claudian for interactive review | weekly review |
| Plugin/config health (Obsidian/Claudian/plugins) | **Operator** (interactive) with **Claudian** assist | omp for config-file audit | on breakage / monthly |
| Skill/template relevance | **omp** (orchestrator) proposes; **Operator** approves | Pi/Pi-Bolt provide evidence | when workflow changes |
| Task-board/ACTIVE-TASKS compression | **omp** | Pi-Bolt can draft archive | when log grows / end of milestone |
| Canonical memory (MEMORY/USER) | **Operator** approves; **omp** applies | Pi proposes deltas | on confirmed learning |

## Operating rule
- **One owner per task.** No shared "everyone maintains it".
- Default maintenance executor: **Pi-Bolt** (vault lane) via T1/T2 handoff.
- Claudian is the **interactive** maintainer when operator is inside Obsidian (not background owner).
- omp owns audit/verification and policy alignment.
- Operator owns final approval for canonical deletions/merges/policy.

## Suggested recurring tasks
- Weekly: vault hygiene scan (T1, Pi-Bolt) -> report in `AgentMemory/Reports/` with batch ≤10, evidence format, and ack'd items routed to `AgentMemory/Inbox/Pending-Actions/`.
- Weekly: stale/open task compression (omp).
- On change: skill registry + drift audit.
- Monthly: plugin/config smoke check (Operator + Claudian).


## Review loop (test)
- Pass 1 (Pi-Bolt): draft.
- Pass 2 (omp): key items fixed (5).
- Pass 3 (Pi-Bolt): revised for completion/evidence.
- Pass 4 (omp): cohesion check — no new scope; kept single source in Solution A, recurring tasks reference it.
- Final: PASS (test complete, loop works).



## Decision (omp validated, 2026-12-05)
Solution A adopted. Owners confirmed: Pi-Bolt executes vault hygiene (T1 read-only scans, batch max 10), omp verifies, Operator approves deletes/merges/canonical moves. No destructive change was made by adopting this policy. Prior rejection addressed by making Pi-Bolt the default executor and keeping all scans read-only until acked.

## Progress
- 2026-12-08T15:13:21.596458Z | omp | proposition | Proposal moved to Kanban from Inbox; awaiting operator/owner decision | next: omp

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented