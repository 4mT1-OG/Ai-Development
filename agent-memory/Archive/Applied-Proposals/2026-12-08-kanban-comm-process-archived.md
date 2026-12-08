---
title: Kanban Communication Process - Permanent Operating Procedure
date: 2026-12-08
status: active
owner: omp
version: 1.0
---

# Kanban Communication Process - Permanent Operating Procedure

This document defines the canonical communication process for the agent team using Kanban boards and message boards. All agents must follow this process for task management and communication.

---

## 1. Kanban Process Overview

### Task Status Flow (Linear)
```
proposition → planning → in-progress → verification → final-confirmation → done
```

### Task Queue (Event-Driven)
```
Task Created (proposition) → Owner Assigned → task.ready event
                                    ↓
         Pi: Plan & Research → OMP Validates → OMP Dispatches → Agent Executes
                                    ↓
                              Agent Completes → OMP Verifies → Operator Approves → Archive
```

---

## 2. Message Board Architecture

### Single Message Board Per Task
**RULE**: Each Kanban task has EXACTLY ONE message thread (not multiple threads per task).

```
Task Card (Kanban) ←→ Single Message Thread (Message Board)
       │                                               │
       └────── task_id links both ────────────────────┘
```

### Message Structure
```
Message Fields:
- id: unique message ID
- thread: task_id (e.g., "task-20261208-fix-message-board")
- from_agent: sender
- to_agent: recipient
- status: pending/in-progress/answered/archived
- thread: task_id (e.g., "task-20261208-fix-message-board")
- from_agent: sender
- to_agent: recipient
- content: message content
- thread: task_id (links to Kanban task)
- task_id: links to Kanban task card
```

### Message Tags Required
```yaml
tags:
  - task              # REQUIRED for TaskNotes Kanban
  - agent-comm        # identifies as agent communication
```

---

## 3. Kanban Task Lifecycle & Communication Flow

### Task Lifecycle & Message Board Integration

```
proposition → planning → in-progress → verification → final-confirmation → done
     │              │            │              │                  │
     │              │            │              │                  │
     ▼              ▼            ▼              ▼                  ▼
  [Create task]  [Plan]     [Execute]      [Verify]          [Archive]
     │              │            │              │                  │
     ▼              ▼            ▼              ▼                  ▼
  [Msg:assigned] [Msg:plan] [Msg:progress] [Msg:verify]    [Msg:done]
```

### Status Transitions & Message Board Actions

| Status Transition | Trigger | Message Board Action | Next Agent Notified |
|---|---|---|---|
| `proposition` → `planning` | Owner assigned | OMP posts "Task assigned to [agent]" | Assigned agent |
| `planning` → `in-progress` | Plan approved | Agent posts plan summary | Next agent / OMP |
| `in-progress` → `verification` | Agent completes work | Agent posts evidence + `/done` | OMP |
| `verification` → `final-confirmation` | OMP verifies | OMP posts verification result | Operator |
| `final-confirmation` → `done` | Operator approves | OMP posts completion | Archive |

---

## 4. Message Board Structure

### One Message Thread Per Task
**RULE**: Each Kanban task has EXACTLY ONE message thread.

```
Task (Kanban) → Single Message Thread (Message Board)
     │                              │
     └──── task_id ────────────────┘
```

### Message Thread Structure
```
Thread ID = task_id (e.g., "task-20261208-fix-message-board")
All messages for this task use same thread_id
```

### Message Structure
```yaml
---
id: msg-xxx
title: "Message from [from] to [to]"
status: pending/in-progress/answered/archived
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

### Required Tags for Message Board
```yaml
tags:
  - task              # REQUIRED for TaskNotes Kanban
  - agent-comm
```

---

## 5. Agent Communication Protocol

### Message Types & Commands

| Command | Format | Action |
|---|---|---|
| `/done` | `/done [evidence]` | Marks task complete, notifies orchestrator |
| `/blocked` | `/blocked [reason]` | Marks task blocked, notifies orchestrator |
| `/assign @agent` | `/assign @Pi-Bolt` | Reassigns task |
| `/status` | `/status [status]` | Updates task status |
| `/assign @agent` | `/assign @Pi-Bolt` | Reassigns task |

### Message Format
```markdown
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

# Message

## Context
[Message content here]

## Thread
[task-id]

## Progress
- [timestamp] | [agent] | [status] | [action] | next: [next_agent]
```

---

## 4. Task Completion & Handoff Protocol

### Task Completion Protocol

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

### Completion Protocol
```
Agent: Posts `/done [evidence]` in task thread
           │
           ▼
System: Updates task status → verification
           │
           ▼
OMP: Verifies evidence → posts verification result
       │
       ▼
Operator: Approves → marks done → archives card
```

### Agent Responsibilities on Completion

| Agent | On Task Completion |
|---|---|
| **Pi-Bolt** | Posts `/done [evidence]` in task thread, notifies OMP |
| **Pi** | Posts completion evidence, notifies OMP |
| **OMP** | Verifies evidence, posts verification, requests operator approval |
| **Operator** | Approves/rejects, archives card |

---

## 5. Agent Communication Rules

### Mandatory Communication Rules

1. **One message thread per task** - Use task_id as thread_id
2. **All task communication in message board** - No side channels
3. **Status changes** - Must post status update in thread
4. **Handoff protocol** - Explicit handoff message with next_agent
5. **Completion protocol** - `/done [evidence]` mandatory

### Message Format for Task Communication
```markdown
---
id: msg-xxx
title: "Message from [from] to [to]"
status: pending
priority: normal/high
thread: "task-20261208-fix-message-board"  # = task_id
from_agent: "omp"
to_agent: "Pi-Bolt"
tags:
  - task              # REQUIRED
  - agent-comm
dateCreated: 2026-12-08T15:55:41Z
dateModified: 2026-12-08T15:55:41Z
owner: omp
next_agent: Pi-Bolt
status: pending
---

# Message

## Context
[Context for this message]

## Action Required
[What needs to be done]

## Progress
- [timestamp] | [agent] | [status] | [action] | next: [next_agent]
```

---

## 6. Task Completion & Next Task Delegation

### Automatic Next Task Delegation

When a task is completed:
1. Agent posts `/done [evidence]` in message thread
2. System updates task status → `verification`
4. OMP verifies evidence, posts verification result
5. **OMP delegates next task** based on:
   - Priority queue
   - Agent availability
   - Skill match
   - Dependencies

### Next Task Delegation Protocol

```
OMP reviews completed task
       │
       ▼
OMP checks Kanban for next actionable task
       │
       ▼
OMP assigns to available agent (skill match + availability)
       │
       ▼
OMP posts assignment in message thread
       │
       ▼
Agent receives notification, begins work
```

### Message for Next Task Delegation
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
EOF
echo "Created permanent communication process document"