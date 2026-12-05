---
title: Agent Workflow Visual
date: 2026-12-05
status: active
owner: opencode
---

# Agent Workflow (Visual)

```mermaid
flowchart TD
    A[Pi-Bolt 30-min queue watch<br/>checks proposals/tasks] --> B{Actionable item?}
    B -- No --> C[Backoff 1h -> 2h<br/>return to 30m on new item]
    B -- Yes --> D[Pi planning + research<br/>goal/2 solutions/evidence]
    D --> E[OpenCode confirms plan<br/>splits tasks, assigns 1 owner]
    E --> F[Assigned agent executes<br/>Pi-Bolt vault / Pi research / OpenCode ops]
    F --> G[Reasoning loop<br/>1 frame 2 big things 3 test 4 completion+polish 5 confirm]
    G --> H[OpenCode verifies evidence]
    H --> I{Complete?}
    I -- No, 1 blocker --> F
    I -- Yes --> J[Operator final confirmation]
    J --> K[Done: update TaskNotes + log + close]
```

## Roles (one owner per task)
| Role | Owns | Does not own |
|---|---|---|
| Pi-Bolt | queue watch, vault/execution tasks, drafts/polish | plan confirmation, final approval |
| Pi | planning/research drafts, evidence | canonical changes w/o approval, orchestration |
| OpenCode | plan confirm, delegation, verification, final gate | silent execution without evidence |
| Operator | final confirmation only | routine stages |

## Status flow (Kanban)
`proposition → planning-research → POF → tasks → validation → final-confirmation → done` (+ `blocked` when needed) 

## Rules
- If task is `tasks`/`in-progress` and unowned, Pi-Bolt identifies it; OpenCode assigns owner.
- Max 3 revision loops per agent.
- No flood: update same draft/card.