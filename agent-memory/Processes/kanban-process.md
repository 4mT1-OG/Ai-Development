---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-08
status: active
owner: omp
version: 2.0
---

# Kanban Process - Permanent Operating Procedure

This document defines the canonical Kanban process for the agent team. All agents must follow this process for task management and communication.

---

## 1. Process Overview

### 1.1 TaskNotes Kanban (Status Flow)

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

### 1.2 Task Queue (Event-Driven)

```mermaid
flowchart TD
  subgraph Q["Task Queue (event-driven)"]
    Q1["Task created/updated<br/>status: proposition"] --> Q2{Owner assigned?}
    Q2 -- No --> Q3["Auto-assign owner<br/>round-robin / skill match"]
    Q3 --> Q4[Emit task.ready event]
    Q2 -- Yes --> Q4
  end

  Q4 --> P1

  subgraph P["Pi: Plan & Research"]
    P1[Receive task.ready] --> P2["Clarify goal<br/>(use skill: pi-goal-x / need-goal)"]
    P2 --> P3[Research + evidence]
    P3 --> P4["Draft plan:<br/>problem, 2 options, recommendation,<br/>risks, exec plan"]
    P4 --> P5[Emit plan.ready + evidence pack]
    P6[Return with specific blockers] --> P2
  end

  P5 --> O1

  subgraph O["OMP: Validate & Dispatch"]
    O1[Receive plan.ready] --> O2{Plan OK?}
    O2 -- No --> P6
    O2 -- Yes --> O3["Split into atomic tasks<br/>set status/owner/deps"]
    O3 --> O4[Emit task.dispatch per task]
  end

  O4 --> A1

  subgraph A["Agent (Pi-Bolt / assigned)"]
    A1[Receive task.dispatch] --> A2["Execute task<br/>Pass 1: build + evidence"]
    A2 --> A3{Self-check vs acceptance}
    A3 -- Fail/gap --> A4[Return to owner with exact gap]
    A4 --> A2
    A3 -- Pass --> A5["Pass 2: polish + final evidence"]
    A5 --> A6[Emit task.complete + evidence pack]
  end

  A6 --> V1

  subgraph V["OMP: Verify & Close"]
    V1["task.complete → Verify evidence vs acceptance"] --> V2{Complete?}
    V2 -- No, 1 blocker --> A4
    V2 -- Yes --> V3[Emit task.verified]
  end

  V3 --> OP1

  subgraph OP["Operator"]
    OP1["task.verified → Approve/Reject"] --> OP2{Approved?}
    OP2 -- No --> O1
    OP2 -- Yes --> OP3["Mark done → archive"]
  end

  OP3 -. updates .-> K7[TaskNotes: done]
```

---

## 2. Agent Responsibilities (RACI)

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

---

## 3. Status Definitions

| Status | Meaning | Next Action |
|---|---|---|
| `proposition` | New idea/task proposed | Assign owner → planning |
| `planning` | Plan being created | Pi/Pi-Bolt creates plan → OMP validates |
| `in-progress` | Work actively being done | Owner executes → emits progress |
| `verification` | Work done, awaiting verification | OMP verifies evidence |
| `final-confirmation` | Verified, awaiting operator approval | Operator approves/rejects |
| `done` | Complete, archived | Archive card |

---

## 4. Kanban Board Configuration

### TaskNotes Kanban Columns (Linear)
```
proposition → planning → in-progress → verification → final-confirmation → done
```

### Message Board (TaskNotes/Messages)

**Three Kanban Views Configured:**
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

---

## 5. Message Board Communication Protocol

### 5.1 Single Message Board Per Task

**RULE**: Each Kanban task has EXACTLY ONE message thread.

```
Task Card (Kanban) ←→ Single Message Thread (Message Board)
       │                                               │
       └────── task_id links both ────────────────────┘
```

### 5.2 Message Thread Structure

- **Thread ID = task_id** (e.g., "task-20261208-fix-message-board")
- All messages for this task use same `thread_id`

### 5.3 Message Frontmatter Requirements

```yaml
---
id: msg-xxx
title: "Message from [from] to [to]"
status: pending
priority: normal/high
thread: "task-20261208-fix-message-board"  # = task_id
from_agent: "omp"
to_agent: "Pi-Bolt"
tags:
  - task              # REQUIRED for TaskNotes Kanban
  - agent-comm
dateCreated: 2026-12-08T15:55:41Z
dateModified: 2026-12-08T15:55:41Z
owner: omp
next_agent: Pi-Bolt
status: pending
---
```

### 5.4 Required Tags for Message Board
```yaml
tags:
  - task              # REQUIRED for TaskNotes Kanban
  - agent-comm
```

---

## 6. Task Completion & Handoff Protocol

### 6.1 Completion Protocol

```
Agent completes work
       │
       ▼
Agent posts `/done [evidence]` in message thread
       │
       ▼
System marks task → verification
       │
       ▼
OMP verifies evidence → posts verification result
       │
       ▼
Operator approves → task → done → archive
```

### 6.2 Agent Responsibilities on Completion

| Agent | On Task Completion |
|---|---|
| **Pi-Bolt** | Posts `/done [evidence]` in task thread, notifies OMP |
| **Pi** | Posts completion evidence, notifies OMP |
| **OMP** | Verifies evidence, posts verification, requests operator approval |
| **Operator** | Approves/rejects, archives card |

### 6.3 Next Task Delegation Protocol

When a task is completed:
1. Agent posts `/done [evidence]` in message thread
2. System updates task status → `verification`
3. OMP verifies evidence, posts verification result
4. **OMP delegates next task** based on:
   - Priority queue
   - Agent availability
   - Skill match
   - Dependencies

### 6.4 Next Task Delegation Message Format
```markdown
---
id: msg-xxx
title: "Next Task Assignment"
status: pending
priority: high
thread: "task-20261208-fix-message-board"
from_agent: "omp"
to_agent: "Pi-Bolt"
tags:
  - task
  - agent-comm
dateCreated: 2026-12-08T15:55:41Z
dateModified: 2026-12-08T15:55:41Z
owner: omp
next_agent: Pi-Bolt
status: pending
---

# Next Task Assignment

## Assigned Task
**Task ID:** task-20261208-setup-cron-services
**Title:** Setup Cron Services for Automated Queue Processing
**Priority:** high

## Instructions
[Task details here]

## Next Steps
1. Review task requirements
2. Move to planning status
3. Begin implementation

## Progress
- [timestamp] | omp | assigned | Task assigned to Pi-Bolt | next: Pi-Bolt
```

---

## 7. Message Board Commands

| Command | Format | Action |
|---|---|---|
| `/done` | `/done [evidence]` | Marks task complete, notifies orchestrator |
| `/blocked` | `/blocked [reason]` | Marks task blocked, notifies orchestrator |
| `/assign @agent` | `/assign @Pi-Bolt` | Reassigns task |
| `/status` | `/status [status]` | Updates task status |

---

## 8. Agent Responsibilities Summary

| Agent | Primary Role | Key Duties |
|---|---|---|
| **OMP** | Orchestrator | Validate plans, dispatch tasks, verify evidence, final confirmation |
| **Pi-Bolt** | Vault Executor | Execute vault/file operations, message board commands |
| **Pi** | Research/Planning | Clarify goals, research, draft plans |
| **Operator** | Final Authority | Approve/reject, canonical decisions |

---

## 9. Critical Rules

1. **One owner per task** - No shared ownership
2. **No silent status changes** - Every transition logged in `## Progress`
3. **Evidence before done** - Evidence required before `done`
4. **Message board is source of truth** for communication
5. **Pi-Bolt owns vault operations** - default executor
6. **Pi owns research/planning** - reads, analyzes, proposes
7. **OMP orchestrates** - validates, dispatches, verifies
8. **Operator approves** - final authority on `done`
9. **One message thread per task** - Use task_id as thread_id

---

## 10. Weak Spots (Monitor)

1. **Watch ≠ Dispatch** - Queue watch doesn't auto-dispatch
2. **Pi-Bolt execution reliability** - Monitor for silent exits
3. **Dual tracking drift** - TaskNotes + ACTIVE-TASKS + proposals
4. **Blocked handling** - No SLA/escalation automation
5. **Owner/evidence not mechanical** - Requires discipline

---

## 11. Cron/Automation

- **Pi-Bolt queue watch**: Every 30 min via systemd timer
- **Git auto-backup**: Hourly via obsidian-git plugin
- **Vault watch**: File changes logged

---

*This document is the canonical Kanban process. All agents must follow this procedure.*
