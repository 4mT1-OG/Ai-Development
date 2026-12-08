---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-08
status: active
owner: omp
version: 1.0
---

# Kanban Process - Permanent Operating Procedure

This document defines the canonical Kanban process for the agent team. All agents must follow this process for task management.

## Process Overview

### 1) TaskNotes Kanban (Status Flow)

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

### 2) Task Queue (Event-Driven)

```mermaid
flowchart TD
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

  %% OMP: Validate & Dispatch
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

  %% OMP: Verify & Close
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

## Agent Responsibilities (RACI)

| Stage / Action | Pi-Bolt | Pi | OMP | Operator |
|---|---|---|---|---|
| 30-min queue watch / backoff | **Owner** | - | Escalation target | - |
| Identify actionable cards / missing owner | **Owner** | - | Assigns owner | - |
| On owner assigned: notify Pi + OMP in parallel | **Owner** | Receives context | Receives context | - |
| Goal clarification / research / draft plan | - | **Owner** | Validates | - |
| Plan validation / confirmation / task split / dispatch | - | Revises on blocker | **Owner** | - |
| Execute task (vault/work) | **Owner** (default) | only if assigned | Verifies | - |
| Reasoning loop (big things + completion/polish) | **Owner** | when assigned | Tests/reviews/confirms | - |
| Evidence verification | Provides evidence | Provides evidence | **Owner** | - |
| Final confirmation | - | - | Prepares pack | **Owner (approve/reject)** |
| Archive/move applied items, close card | Executes when assigned | - | Confirms | - |

## Status Definitions

| Status | Meaning | Next Action |
|---|---|---|
| `proposition` | New idea/task proposed | Assign owner → planning |
| `planning` | Plan being created | Pi/Pi-Bolt creates plan → OMP validates |
| `in-progress` | Work actively being done | Owner executes → emits progress |
| `verification` | Work done, awaiting verification | OMP verifies evidence |
| `final-confirmation` | Verified, awaiting operator approval | Operator approves/rejects |
| `done` | Complete, archived | Archive card |

## Kanban Board Configuration

### TaskNotes Kanban Columns (Linear)
```
proposition → planning → in-progress → verification → final-confirmation → done
```

### Message Board (TaskNotes/Messages)
Three Kanban views configured:
1. **Message Board** - grouped by `status`
2. **By Thread** - grouped by `thread`
3. **By Agent** - grouped by `to` (recipient)

### Required Fields on Task Cards
| Field | Required | Description |
|---|---|---|
| `id` | Yes | Unique task identifier |
| `title` | Yes | Human-readable title |
| `status` | Yes | One of: proposition, planning, in-progress, verification, final-confirmation, done |
| `owner` | Yes | Agent responsible |
| `next_agent` | Yes | Who acts next |
| `priority` | Optional | high/normal/low |
| `blocked_reason` | If blocked | Reason for block |
| `evidence` | On completion | Link to evidence |

## Message Board (TaskNotes/Messages)

### Configuration
- **Folder**: `TaskNotes/Messages/`
- **Tag required**: `task` (for TaskNotes Kanban filter)
- **Views**: 3 Kanban views
  1. **Message Board** - grouped by `status`
  - **By Thread** - grouped by `thread`
  - **By Agent** - grouped by `to` (recipient)

### Message Frontmatter Requirements
```yaml
---
id: msg-xxx
title: "Message from A to B"
status: pending
priority: normal
thread: "thread-id"
from: "omp"
to: "Pi-Bolt"
tags:
  - task          # REQUIRED for TaskNotes Kanban
  - agent-comm
dateCreated: 2026-12-08T15:55:41Z
dateModified: 2026-12-08T15:55:41Z
owner: omp
next_agent: Pi-Bolt
status: pending
---
```

## Agent Responsibilities Summary

| Agent | Primary Role | Key Duties |
|---|---|---|
| **OMP** | Orchestrator | Validate plans, dispatch tasks, verify evidence, final confirmation |
| **Pi-Bolt** | Vault Executor | Execute vault/file operations, message board commands |
| **Pi** | Research/Planning | Clarify goals, research, draft plans |
| **Operator** | Final Authority | Approve/reject, canonical decisions |

## Critical Rules

1. **One owner per task** - No shared ownership
2. **No silent status changes** - Every transition logged in `## Progress`
3. **Evidence before done** - Evidence required before `done`
4. **Message board is source of truth** for communication
5. **Pi-Bolt owns vault operations** - default executor
6. **Pi owns research/planning** - reads, analyzes, proposes
4. **OMP orchestrates** - validates, dispatches, verifies
5. **Operator approves** - final authority on `done`

## Weak Spots (Monitor)
1. **Watch ≠ Dispatch** - Queue watch doesn't auto-dispatch
5. **Pi-Bolt execution reliability** - Monitor for silent exits
6. **Dual tracking drift** - TaskNotes + ACTIVE-TASKS + proposals
5. **Blocked handling** - No SLA/escalation automation
6. **Owner/evidence not mechanical** - Requires discipline

## Cron/Automation
- **Pi-Bolt queue watch**: Every 30 min via systemd timer
- **Git auto-backup**: Hourly via obsidian-git plugin
- **Vault watch**: File changes logged

---

*This document is the canonical Kanban process. All agents must follow this procedure.*
