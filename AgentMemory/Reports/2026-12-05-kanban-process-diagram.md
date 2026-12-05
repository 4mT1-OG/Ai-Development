---
title: Kanban Process Diagram (Agent Responsibilities + Weak Spots)
date: 2026-12-05
status: draft-for-review
owner: opencode
---

# Kanban Process Diagram

## Process (detailed)

```mermaid
flowchart TD
  %% Entry / queue
  subgraph PB["Pi-Bolt (Queue owner, 30-min loop)"]
    PB0[Every 30 min: watch queue] --> PB1{Actionable item?\nstatus: tasks/planning/POF}
    PB1 -- No --> PB2[Backoff: 1h -> 2h\nif new item: return 30m]
    PB1 -- Yes --> PB3[Identify card + owner/status]
    PB3 --> PB4{Owner assigned?}
    PB4 -- No --> OC0[Escalate to OpenCode for owner assignment]
    PB4 -- Yes --> R1[Hand off to assigned owner]
  end

  %% Planning
  subgraph PI["Pi (Planning + Research)"]
    PI1[Receive planning task/proposal context] --> PI2[Clarify goal\npi-goal-x / need->goal]
    PI2 --> PI3[Research + evidence gather]
    PI3 --> PI4[Draft consolidated plan:\nproblem, 2 options, recommendation,\nrisks, execution plan]
    PI4 --> OC1[Send draft to OpenCode for confirmation]
  end

  %% Orchestration
  subgraph OC["OpenCode (Orchestrator / Verifier)"]
    OC0 --> OC0a[Assign one owner per task\nupdate TaskNotes card]
    OC1 --> OC2[Review plan\ncheck scope/risks/acceptance]
    OC2 --> OC3{Plan acceptable?}
    OC3 -- No --> PI1[Return blocker/fixes to Pi]
    OC3 -- Yes --> OC4[Split into tasks\nset status/owner/deps\nmove card to tasks/planning/POF]
    OC4 --> OC5[Dispatch handoff to agent\nT1/T2 + evidence contract]
    OC5 --> EX1
    OC6[Verify evidence vs acceptance] --> OC7{Complete?}
    OC7 -- No, 1 blocker --> EX1[Return to owner for fix/polish]
    OC7 -- Yes --> OC8[Prepare final confirmation pack]
    OC8 --> OP1
  end

  %% Execution / reasoning loop
  subgraph EX["Execution (Pi-Bolt / assigned agent)"]
    EX1[Receive assigned task] --> EX2[Pass 2: build big things + evidence]
    EX2 --> OC6a[OpenCode test/review]
    OC6a --> EX3[Pass 4: completion + polish\nsame draft, no scope creep]
    EX3 --> OC6
  end

  %% Operator
  subgraph OP["Operator"]
    OP1[Final confirmation only\napprove/reject] --> OP2{Approved?}
    OP2 -- No --> OC2[Back to OpenCode for revision plan]
    OP2 -- Yes --> DN1[Mark done\narchive/move applied items]
  end

  DN1 --> PB0

  %% Status mapping
  subgraph KB["TaskNotes Kanban statuses"]
    S1[tasks] --> S2[planning]
    S2 --> S3[POF]
    S3 --> S4[validation]
    S4 --> S5[final-confirmation]
    S5 --> S6[done]
  end
```

## Agent responsibilities (RACI-lite)

| Stage / action | Pi-Bolt | Pi | OpenCode | Operator |
|---|---|---|---|---|
| 30-min queue watch / backoff | **Owner** | - | Escalation target | - |
| Identify actionable cards / missing owner | **Owner** | - | Assigns owner | - |
| Goal clarification / research / draft plan | - | **Owner** | Confirms | - |
| Plan confirmation / task split / dispatch | - | Input | **Owner** | - |
| Execute task (vault/work) | **Owner** (default) | only if assigned | Verifies | - |
| Reasoning loop (big things + completion/polish) | **Owner** | when assigned | Tests/reviews/confirms | - |
| Evidence verification | Provides evidence | Provides evidence | **Owner** | - |
| Final confirmation | - | - | Prepares pack | **Owner (approve/reject)** |
| Archive/move applied items, close card | Executes when assigned | - | Confirms | - |

## Weak spots / shortcomings (current)

1. **Backoff not actually automated**: workflow states 30m → 1h → 2h, but automation `aut_2469ba610001ZZpW00BgIumvAV` is fixed every 30 min (and still greps `proposition`). *Risk:* noise or missed cadence rule.
2. **Queue watch is “detect-only”, not dispatch**: automation logs actionable count; it doesn’t create handoffs/assign owners. *Risk:* backlog seen but not acted on.
3. **Pi-Bolt execution reliability**: `pi-bolt -p --no-session` aborted in some runs (same signature observed earlier). *Risk:* stalled execution; needs fallback path (OpenCode/manual) and logging.
4. **AM TUI delivery can queue**: idle Pi TUI messages may remain queued (known issue). *Risk:* false sense of delegation.
5. **Status semantics unclear**: `POF` not defined; `in-progress` used historically but not in schema enum. *Risk:* cards disappear/mis-group in Kanban.
6. **Dual tracking drift**: TaskNotes cards + `ACTIVE-TASKS.md` + proposal frontmatter can diverge. *Risk:* conflicting “truth”.
7. **Proposal→Task sync is manual**: Pi-Bolt is assigned to bring proposals to Kanban, but no proven automated mechanism. *Risk:* stale inbox.
8. **No blocked/escalation state**: schema has no `blocked/needs-review`; blocked items may sit in wrong column. *Risk:* hidden blockers.
9. **Ownership enforcement is social, not mechanical**: “one owner per task / no unowned in-progress” depends on discipline. *Risk:* orphan tasks.
10. **Operator gate can bottleneck final confirmation**: by design only operator confirms, but no SLA/reminder. *Risk:* done work piles up in `final-confirmation`.
11. **Evidence location not standardized in card**: cards may lack path to proof/report/diff. *Risk:* verification slow/incomplete.

## Suggested fixes (minimal, Solution-A style)

- Define statuses: `tasks, planning, POF(proof-of-fit/plan-of-fix - pick one), validation, final-confirmation, done`; add `blocked` or use tag+note rule.
- Replace fixed automation with a small script that enforces backoff and updates a single log line.
- Make queue-watch output a **single report** and create/refresh one “dispatch needed” card when unowned actionable items exist.
- Add card template fields: `owner`, `evidence`, `next_action`, `blocked_reason`.
- Keep TaskNotes as primary; make `ACTIVE-TASKS.md` a compact index only. 
