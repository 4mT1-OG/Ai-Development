---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-08
status: active
owner: omp
version: 4.2
---

# Kanban Process - Permanent Operating Procedure

This document defines the canonical Kanban process for the agent team. All agents must follow this process for task management and communication.

**Core Aim**: Zero idle time - continuous flow from proposition to done with OMP as proactive orchestrator ensuring every task is always being processed by the right agent.

---

## 1. Task Schema (Frontmatter)

### Required Fields on Task Cards

| Field | Required | Description |
|---|---|---|
| `id` | Yes | Unique task identifier (e.g., `20261208-fix-message-board`) |
| `title` | Yes | Human-readable title |
| `status` | Yes | One of: `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` |
| `priority` | Yes | `high` / `normal` / `low` |
| `projects` | Yes | List of project links (e.g., `[[Agent-Skill-Workflow-Program]]`) - main objective |
| `assignees` | Yes | List of agents **currently responsible** (never empty, never same as `next_agent`) |
| `next_agent` | Yes | Agent who takes over **next** (different from current assignees) |
| `tags` | Yes | Includes `task` (for TaskNotes Kanban) + category tags |
| `subtasks` | In planning | List of atomic subtasks with `assignees`, `next_agent`, `depends_on` |
| `depends_on` | Optional | List of task_ids this task depends on |
| `dateCreated` | Yes | ISO timestamp |
| `dateModified` | Yes | ISO timestamp |
| `startedAt` | Optional | ISO timestamp when moved to in-progress |
| `completedAt` | Optional | ISO timestamp when moved to done |

### Assignees vs Next Agent Rule

- **assignees**: Agent(s) currently doing the work
- **next_agent**: Different agent who takes over after current phase
- **Never the same agent** - ensures handoffs and prevents bottlenecks
- **Multiple assignees allowed** for parallel work

---

## 2. Process Overview

### 2.1 TaskNotes Kanban (Status Flow) - Simplified

```mermaid
flowchart LR
  K1[proposition] --> K2[planning]
  K2 --> K3[in-progress]
  K3 --> K4[verification]
  K4 --> K5[final-confirmation]
  K5 --> K6[done]
```

**5 linear states** - no duplicate `in-progress`. Each state has max duration (see Section 6).

---

### 2.2 Continuous Task Pipeline - Streamlined

```mermaid
flowchart TD
  %% CRON HEARTBEAT - drives everything
  CRON[OMP Cron<br/>every 5min] --> SCAN[Scan Board]
  SCAN --> DETECT{Detect}
  DETECT -->|Stalled >30m| REDISPATCH[Re-dispatch]
  DETECT -->|Unassigned| ASSIGN[Auto-assign]
  DETECT -->|Blocked| ESCALATE[Escalate]
  DETECT -->|Deps met| DISPATCH[Dispatch ready]
  DETECT -->|Simple verify| AUTOVERIFY[Auto-verify]
  DETECT -->|Priority shift| REPRIORITIZE[Re-prioritize]

  %% EVENT-DRIVEN FLOW
  NEW[New Task] --> PROP[proposition]
  PROP -->|auto-assign investigator| PLAN[planning]
  PLAN -->|parallel planners| SUBTASKS[Atomic subtasks<br/>+ depends_on]
  SUBTASKS -->|OMP validates| READY{deps met?}
  READY -->|Yes| PARALLEL[Parallel dispatch<br/>to assignees]
  READY -->|No| WAIT[Queue until deps met]
  PARALLEL --> EXEC[Execute<br/>Pass 1 + 2]
  EXEC --> DONE[done evidence]
  DONE --> VERIFY{Auto-verifiable?}
  VERIFY -->|Yes| AUTOV[AUTO-VERIFIED]
  VERIFY -->|No| OMPV[OMP verifies]
  AUTOV --> ALL_DONE{All subtasks<br/>verified?}
  OMPV --> ALL_DONE
  ALL_DONE -->|Yes| FINAL[final-confirmation]
  ALL_DONE -->|No| WAIT
  FINAL --> OP[Operator approve]
  OP -->|Yes| ARCHIVE[done → archive]
  OP -->|No| EXEC

  %% CRON MONITORS ALL STATES
  CRON -.-> PROP
  CRON -.-> PLAN
  CRON -.-> SUBTASKS
  CRON -.-> EXEC
  CRON -.-> VERIFY
  CRON -.-> FINAL
```

**Key Simplifications:**
- Single CRON heartbeat drives everything (detection + action)
- Parallel by default: planning pool, execution pool, verification pool
- Auto-verify simple tasks, OMP only for complex
- Dependency-gated dispatch (`depends_on`) enables true parallelism
- CRON monitors all states continuously

---

### 2.3 OMP Cron-Service Scan Board - Heartbeat

```mermaid
flowchart TD
  CRON[OMP Cron<br/>every 5min] --> SCAN[Scan ALL tasks<br/>ALL statuses]
  SCAN --> COMPUTE[Compute: stalled = now - last_activity]
  
  COMPUTE --> D1{stalled > 10m<br/>proposition?}
  D1 -->|Yes| A1[Auto-assign<br/>investigator + planner]
  D1 -->|No| D2
  
  COMPUTE --> D2{stalled > 30m<br/>planning?}
  D2 -->|Yes| A2[Fallback planner<br/>OMP / Pi-Bolt]
  D2 -->|No| D3
  
  COMPUTE --> D3{stalled > 30m<br/>in-progress?}
  D3 -->|Yes| A3[Re-dispatch to<br/>available agent]
  D3 -->|No| D4
  
  COMPUTE --> D4{stalled > 15m<br/>verification?}
  D4 -->|Yes| A4[Auto-verify simple<br/>or OMP escalate]
  D4 -->|No| D5
  
  COMPUTE --> D5{stalled > 60m<br/>final-confirmation?}
  D5 -->|Yes| A5[Nudge Operator]
  D5 -->|No| D6
  
  COMPUTE --> D6{unassigned<br/>assignees empty?}
  D6 -->|Yes| A6[Auto-assign by<br/>skill + availability]
  D6 -->|No| D7
  
  COMPUTE --> D7{blocked<br/>blocked_reason set?}
  D7 -->|Yes| A7[Escalate to<br/>Operator]
  D7 -->|No| D8
  
  COMPUTE --> D8{deps met<br/>depends_on all verified?}
  D8 -->|Yes| A9[Dispatch ready<br/>subtasks in parallel]
  D8 -->|No| D9
  
  COMPUTE --> D9{priority shift<br/>high + aging?}
  D9 -->|Yes| A10[Re-prioritize<br/>queue order]
  D9 -->|No| METRICS
  
  A1 --> METRICS[Emit board_health<br/>metrics]
  A2 --> METRICS
  A3 --> METRICS
  A4 --> METRICS
  A5 --> METRICS
  A6 --> METRICS
  A7 --> METRICS
  A9 --> METRICS
  A10 --> METRICS
  
  METRICS --> ALERT{alerts?}
  ALERT -->|Yes| NOTIFY[Notify OMP<br/>action items]
  ALERT -->|No| END[Next cycle<br/>in 5min]
```

**OMP Cron-Service** runs every 5 minutes, scans all tasks across all statuses, computes stall time, and takes immediate action. Emits `board_health` metrics each cycle.

---

## 3. Potential Breakdowns & Prevention

| Breakdown Point | Risk | Prevention (CRON-enforced) |
|---|---|---|
| **Proposition stall** | Task created but no investigator | CRON detects >10min → auto-assign |
| **Planning bottleneck** | Only Pi can plan | Parallel planners (Pi, OMP, Pi-Bolt); CRON timeout 30m → fallback |
| **OMP validation delay** | Plan sits waiting for OMP | CRON detects >15min → OMP validates or delegates |
| **Sequential dispatch** | Subtasks sent one-by-one | Dependency graph → dispatch ALL ready in parallel |
| **Agent idle** | Agent waits for push | Pull queue: agents self-dispatch when deps met |
| **Verification bottleneck** | OMP verifies everything | Auto-verify simple (evidence matches criteria); OMP only complex |
| **Stalled subtask** | No progress >30min | CRON detects → re-dispatch to available agent |
| **Blocked task hidden** | `blocked_reason` not acted on | CRON detects → escalate to Operator |
| **Priority inversion** | Low-priority blocks high | CRON re-prioritizes by priority + aging + deps |
| **Operator delay** | final-confirmation sits | CRON nudges at 60min |

---

## 4. Zero-Idle Guarantees by Stage

| Stage | Max Idle | CRON Action |
|---|---|---|
| `proposition` | 10 min | Auto-assign investigator + planner |
| `planning` | 30 min | Fallback planner (OMP/Pi-Bolt) |
| `in-progress` | 30 min/subtask | Re-dispatch stalled |
| `verification` | 15 min/subtask | Auto-verify or escalate |
| `final-confirmation` | 60 min | Nudge Operator |

**Mechanism**: CRON runs every 5min, scans ALL tasks, computes `stalled = now - last_activity`, acts immediately.

---

## 5. Simplified Agent RACI (CRON-Centric)

| Action | Pi-Bolt | Pi | OMP | Operator |
|---|---|---|---|---|
| CRON: Scan + detect + act | - | - | **Owner** | - |
| CRON: Auto-assign / re-dispatch | - | - | **Owner** | - |
| CRON: Auto-verify simple | - | - | **Owner** | - |
| Plan (fallback) | **Owner** | **Owner** | **Owner** | - |
| Execute (pull queue) | **Owner** | **Owner** | Monitors | - |
| Verify complex | Evidence | Evidence | **Owner** | - |
| Final approve | - | - | Pack | **Owner** |

**Key shift**: OMP is the only "always-on" agent via CRON. Others pull work when ready.

---

## 6. Status Definitions with Hard Timing

| Status | Max Duration | Auto-Action if Exceeded |
|---|---|---|
| `proposition` | 10 min | OMP assigns investigator + planner |
| `planning` | 30 min | Fallback planner assigned |
| `in-progress` | 60 min/subtask | Re-dispatch to available agent |
| `verification` | 15 min/subtask | Auto-verify or OMP escalate |
| `final-confirmation` | 60 min | Nudge Operator |
| `done` | - | Archive |

---

## 7. Task Schema (Essential Fields Only)

```yaml
id: "20261208-fix-message-board"
title: "Fix Message Board Visibility"
status: "in-progress"
priority: "high"
projects: ["[[Agent-Skill-Workflow-Program]]"]
assignees: ["Pi-Bolt"]          # current worker
next_agent: "omp"               # different agent for handoff
subtasks:
  - id: "sub-001"
    title: "Add command parser"
    assignees: ["Pi-Bolt"]
    next_agent: "omp"
    depends_on: []              # no deps = dispatch immediately
    status: "dispatched"
  - id: "sub-002"
    title: "Integrate with board"
    assignees: ["Pi-Bolt"]
    next_agent: "omp"
    depends_on: ["sub-001"]     # waits for sub-001 verified
    status: "pending"
```

**Critical fields for zero-idle:**
- `depends_on` → enables parallel dispatch when deps met
- `assignees` + `next_agent` (always different) → enforced handoff
- `startedAt` / `completedAt` → CRON computes stall time

---

## 8. Message Board Protocol (Unchanged)

- **One thread per task** (thread_id = task_id)
- Required tags: `task`, `agent-comm`
- Commands: `/done [evidence]`, `/blocked [reason]`, `/assign @agent`

---

## 9. Critical Rules (CRON-Enforced)

1. **Zero idle** - Every task has assignees or auto-assigned within 5min
2. **Parallel by default** - All ready subtasks dispatched simultaneously
3. **assignees ≠ next_agent** - Always different agents
4. **Subtasks have `depends_on`** - Enables dependency-gated parallelism
5. **Auto-verify simple** - OMP only handles complex
6. **CRON heartbeat 5min** - Scans all states, acts on anomalies
7. **Pull queue** - Agents self-dispatch when deps met (not push-only)

---

## 10. Board Health Metrics (Emitted Every 5min)

```yaml
board_health:
  timestamp: "2026-12-08T18:30:00Z"
  counts: {proposition: 2, planning: 1, in_progress: 3, verification: 1}
  stalled: []
  unassigned: []
  blocked: []
  utilization: {Pi-Bolt: 80%, Pi: 40%, OMP: 60%}
  aging: {oldest_prop: "5m", oldest_plan: "12m"}
  alerts: []
```

---

*Canonical process v4.2. OMP Cron-Service (5min) is the heartbeat ensuring zero idle time.*