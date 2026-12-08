---
title: Kanban Process Diagram (Agent Responsibilities + Weak Spots)
date: 2026-12-08
status: active
owner: omp
---

# Kanban Process Diagram

## Process (detailed)

### 1) TaskNotes Kanban (status flow)

```mermaid
flowchart LR
  subgraph K["TaskNotes Kanban (linear)"]
    K1[proposition] --> K2[planning]
    K2 --> K3[in-progress]
    K3 --> K4[in-progress]
    K4 --> K5[verification]
    K5 --> K6[final-confirmation]
    K6 --> K7[done]
  end
```

### 2) Task Queue (event-driven)

```mermaid
flowchart TD
  %% Task Queue (event-driven)
  subgraph Q["Task Queue (event-driven)"]
    Q1["Task created/updated<br/>status: proposition"] --> Q2{Owner assigned?}
    Q2 -- No --> Q3["Auto-assign owner<br/>round-robin / skill match"]
    Q3 --> Q4[Emit task.ready event]
    Q2 -- Yes --> Q4
  end

  Q4 --> P1

  %% Pi: Plan & Research
  subgraph P["Pi: Plan & Research"]
    P1[Receive task.ready] --> P2["Clarify goal<br/>(use skill: pi-goal-x / need-goal)"]
    P2 --> P3[Research + evidence]
    P3 --> P4["Draft plan:<br/>problem, 2 options, recommendation,<br/>risks, exec plan"]
    P4 --> P5[Emit plan.ready + evidence pack]
    P6[Return with specific blockers] --> P2
  end

  P5 --> O1

  %% OMP: Validate & Dispatch (was OpenCode)
  subgraph O["OMP: Validate & Dispatch"]
    O1[Receive plan.ready] --> O2{Plan OK?}
    O2 -- No --> P6
    O2 -- Yes --> O3["Split into atomic tasks<br/>set status/owner/deps"]
    O3 --> O4[Emit task.dispatch per task]
  end

  O4 --> A1

  %% Agent (Pi-Bolt / assigned)
  subgraph A["Agent (Pi-Bolt / assigned)"]
    A1[Receive task.dispatch] --> A2["Execute task<br/>Pass 1: build + evidence"]
    A2 --> A3{Self-check vs acceptance}
    A3 -- Fail/gap --> A4[Return to owner with exact gap]
    A4 --> A2
    A3 -- Pass --> A5["Pass 2: polish + final evidence"]
    A5 --> A6[Emit task.complete + evidence pack]
  end

  A6 --> V1

  %% OMP: Verify & Close (was OpenCode)
  subgraph V["OMP: Verify & Close"]
    V1["task.complete → Verify evidence vs acceptance"] --> V2{Complete?}
    V2 -- No, 1 blocker --> A4
    V2 -- Yes --> V3[Emit task.verified]
  end

  V3 --> OP1

  %% Operator
  subgraph OP["Operator"]
    OP1["task.verified → Approve/Reject"] --> OP2{Approved?}
    OP2 -- No --> O1
    OP2 -- Yes --> OP3["Mark done → archive"]
  end

  OP3 -. updates .-> K7[TaskNotes: done]
```
## Agent responsibilities (RACI-lite)

| Stage / action                                         | Pi-Bolt                | Pi                 | OMP                  | Operator                   |
| ------------------------------------------------------ | ---------------------- | ------------------ | ---------------------- | -------------------------- |
| 30-min queue watch / backoff                           | **Owner**              | -                  | Escalation target      | -                          |
| Identify actionable cards / missing owner              | **Owner**              | -                  | Assigns owner          | -                          |
| On owner assigned: notify Pi + OMP in parallel         | **Owner**              | Receives context   | Receives context       | -                          |
| Goal clarification / research / draft plan             | -                      | **Owner**          | Validates              | -                          |
| Plan validation / confirmation / task split / dispatch | -                      | Revises on blocker | **Owner**              | -                          |
| Execute task (vault/work)                              | **Owner** (default)    | only if assigned   | Verifies               | -                          |
| Reasoning loop (big things + completion/polish)        | **Owner**              | when assigned      | Tests/reviews/confirms | -                          |
| Evidence verification                                  | Provides evidence      | Provides evidence  | **Owner**              | -                          |
| Final confirmation                                     | -                      | -                  | Prepares pack          | **Owner (approve/reject)** |
| Archive/move applied items, close card                 | Executes when assigned | -                  | Confirms               | -                          |

## Weak spots / shortcomings (current)

1. **Backoff script exists, but fixed 30-min automation still triggers it**: v2 automation runs every 30 min; script enforces backoff by skipping. Acceptable but not true scheduler backoff. *Risk:* minor noise/wakeups.
2. **Watch ≠ dispatch**: watcher logs actionable/unowned/blocked but does not create handoffs/assign owners automatically. *Risk:* backlog seen but idle.
3. **Parallel Pi+OMP handoff not automated**: process now requires Pi-Bolt to reach out to Pi and OMP in parallel; no tested mechanism/script. *Risk:* manual drift.
4. **Pi-Bolt execution reliability**: `pi-bolt -p --no-session` has aborted before. *Risk:* stalled execution; needs fallback + evidence.
5. **AM TUI delivery can queue**: idle Pi TUI messages may remain queued (known issue). *Risk:* false sense of delegation.
6. **Status/order semantics**: tab order is by TaskNotes view/config; status keys are clean but "POF" meaning must stay shared (Proof of Fix). *Risk:* misuse.
7. **Dual tracking drift**: TaskNotes cards + `ACTIVE-TASKS.md` + proposal frontmatter can diverge. *Risk:* conflicting truth.
8. **Proposal→Task sync is manual**: 5 acknowledged proposals currently have no TaskNotes cards (batch policy needed). *Risk:* stale inbox.
9. **Blocked handling**: blocked status exists, but no SLA/escalation automation. *Risk:* hidden blockers.
11. **Ownership/evidence not mechanical**: one-owner rule and evidence links depend on discipline; cards lack required fields.
12. **Operator final-confirmation bottleneck**: no reminder/SLA for final confirmation queue. *Risk:* done work piles up.

## Suggested fixes (minimal)

- Add a single "dispatch" script/output: when actionable+owner exists, emit handoff payloads for Pi and OMP.
- Keep TaskNotes as primary; `ACTIVE-TASKS.md` as compact index only.
- Add required card fields: `owner`, `evidence`, `next_action`, `blocked_reason`.
- Define proposal batch rule: one card per active proposal or one batch tracker (no flood).
- Run live dispatch stress test on `Ajustment.md`.

## Updated Weak Spots (reflecting OMP as orchestrator)

1. **Parallel Pi+OMP handoff not automated**: process requires Pi-Bolt to reach out to Pi and OMP in parallel; no tested mechanism/script. *Risk:* manual drift.
2. **Pi-Bolt execution reliability**: `pi-bolt -p --no-session` has aborted before. *Risk:* stalled execution; needs fallback + evidence.
3. **AM TUI delivery can queue**: idle Pi TUI messages may remain queued (known issue). *Risk:* false sense of delegation.
4. **Dual tracking drift**: TaskNotes cards + `ACTIVE-TASKS.md` + proposal frontmatter can diverge. *Risk:* conflicting truth.
9. **Blocked handling**: blocked status exists, but no SLA/escalation automation. *Risk:* hidden blockers.
11. **Ownership/evidence not mechanical**: one-owner rule and evidence links depend on discipline; cards lack required fields.
12. **Operator final-confirmation bottleneck**: no reminder/SLA for final confirmation queue. *Risk:* done work piles up.
