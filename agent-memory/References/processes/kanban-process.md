---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-08
status: active
owner: omp
version: 4.6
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

**5 linear states** - no duplicate `in-progress`. Each state has max duration (see Section 5).

---

### 2.2 Continuous Task Pipeline - Agent Sequence & Handoffs

```mermaid
flowchart TD
  %% PROPOSITION (Operator only)
  OP_NEW[Operator creates proposition] --> PROP[proposition]
  PROP -->|Project aim defined<br/>in projects field| PROP_READY[Proposition ready]
  
  %% PI-BOLT PICKS UP PROPOSITION (Cron 30min)
  PROP_READY -->|Saved to<br/>agent-memory/Active/proposals/| PROP_FILE[Proposal file]
  CRON30[Cron 30min<br/>Pi-Bolt] -->|Scans proposals/| PICKUP[Pi-Bolt picks up]
  PICKUP -->|Creates Kanban card<br/>+ Message thread| KANBAN[Task in Kanban<br/>status: proposition]
  KANBAN -->|Assignees: Pi-Bolt<br/>next_agent: Pi| PROP_DONE[Proposition in Kanban]
  
  %% PI-AGENT PLANNING & RESEARCH
  PROP_DONE -->|Assigned to Pi| PLAN[planning]
  PLAN -->|Pi: Research + goal clarification<br/>+ plan with atomic subtasks| PLAN_PI[Pi plans]
  PLAN_PI --> SUBTASKS[Atomic subtasks<br/>+ assignees + next_agent + depends_on<br/>+ project link]
  SUBTASKS -->|OMP validates plan| VALID{Plan OK?}
  VALID -->|No| PLAN_PI
  VALID -->|Yes| PLAN_APPROVED[Plan approved by OMP]
  
  %% OMP CREATES SUBTASKS & DELEGATES
  PLAN_APPROVED -->|OMP creates subtask cards| SUBTASK_CARDS[Subtasks in Kanban<br/>status: in-progress]
  SUBTASK_CARDS -->|OMP delegates<br/>assignees + next_agent| DISPATCH[Parallel dispatch<br/>to agents]
  
  %% PARALLEL EXECUTION
  DISPATCH --> EXEC[Execute subtask]
  EXEC -->|Pi-Bolt: vault/file ops| EXEC_PB[Pi-Bolt executes]
  EXEC -->|Pi: research/analysis| EXEC_PI[Pi executes]
  EXEC -->|OMP: coordination| EXEC_OMP[OMP executes]
  EXEC_PB --> DONE1[done evidence]
  EXEC_PI --> DONE1
  EXEC_OMP --> DONE1
  
  %% VERIFICATION (OMP Framework)
  DONE1 --> VERIFY{Auto-verifiable?}
  VERIFY -->|Yes| AUTOV[AUTO-VERIFIED]
  VERIFY -->|No| OMPV[OMP verifies<br/>see OMP Verification Framework]
  AUTOV --> ALL_DONE{All subtasks<br/>verified?}
  OMPV --> ALL_DONE
  ALL_DONE -->|Yes| FINAL[final-confirmation]
  ALL_DONE -->|No| WAIT[Wait for remaining]
  
  %% FINAL CONFIRMATION
  FINAL --> OP[Operator approves]
  OP -->|Yes| ARCHIVE[done → archive]
  OP -->|No| EXEC
  
  %% CRON MONITORS ALL (see 2.3)
  CRON -.-> PROP
  CRON -.-> PLAN
  CRON -.-> SUBTASKS
  CRON -.-> EXEC
  CRON -.-> VERIFY
  CRON -.-> FINAL
```

**Agent Responsibility Chain:**

| Phase | Primary Agent | Fallback Agent | Trigger / Input | Output |
|---|---|---|---|---|
| **Proposition** | Operator (only) | - | Business need | Proposition with project aim in `projects` field |
| **Proposition Intake** | Pi-Bolt (cron 30min) | OMP | `agent-memory/Active/proposals/` | Kanban card + Message thread (assignees: Pi-Bolt, next_agent: Pi) |
| **Planning & Research** | Pi (primary) | OMP / Pi-Bolt | Kanban proposition | Atomic subtasks with `assignees`, `next_agent`, `depends_on`, project link |
| **Plan Validation** | OMP (only) | - | Pi's plan | Approved plan or rejection with blockers |
| **Subtask Creation** | OMP (only) | - | Approved plan | Subtask Kanban cards + Message threads |
| **Execution** | Pi-Bolt (vault) / Pi (research) / OMP (coord) | Each other | Dispatched subtask | `/done [evidence]` in message thread |
| **Verification** | OMP (framework) / Auto (simple) | - | Evidence + acceptance criteria | `verified` or rejection with gap |
| **Final Confirmation** | Operator (only) | - | OMP verification pack | `done` → archive |

**Key Points:**
- **Proposition only by Operator** - defines project aim in `projects` field
- **Pi-Bolt cron (30min)** scans `agent-memory/Active/proposals/`, creates Kanban + message thread
- **Pi-Agent** does planning & research; produces atomic subtasks with `depends_on`
- **OMP validates plan**, creates subtasks, delegates to agents (parallel dispatch)
- **Agents pull from queue** when `depends_on` met; log `/done [evidence]` in message thread
- **OMP Verification Framework** (detailed below) validates evidence against acceptance criteria
- **Parallel by default** - all ready subtasks dispatched simultaneously
- **Message board** - single thread per task (thread_id = task_id), all communication logged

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

**Breakdown Prevention** - All potential breakdowns are detected and prevented by this scan:
| Breakdown | Detection | Action |
|---|---|---|
| Proposition stall | D1: stalled >10m | A1: Auto-assign investigator + planner |
| Planning bottleneck | D2: stalled >30m | A2: Fallback planner (OMP/Pi-Bolt) |
| OMP validation delay | D2/D3: stalled | OMP validates or delegates |
| Sequential dispatch | D8: deps met | A9: Dispatch ALL ready in parallel |
| Agent idle | D6: unassigned | A6: Auto-assign by skill + availability |
| Verification bottleneck | D4: stalled >15m | A4: Auto-verify simple or OMP escalate |
| Stalled subtask | D3: stalled >30m | A3: Re-dispatch to available agent |
| Blocked task hidden | D7: blocked_reason | A7: Escalate to Operator |
| Priority inversion | D9: priority shift | A10: Re-prioritize by priority + aging + deps |
| Operator delay | D5: stalled >60m | A5: Nudge Operator |

---

### 2.4 OMP Verification Framework

```mermaid
flowchart TD
  EVIDENCE[Subtask done evidence] --> CHECK{Auto-verifiable?}
  CHECK -->|Yes: criteria matched| AUTO_PASS[AUTO-VERIFIED]
  CHECK -->|No| OMP_REVIEW[OMP Review]
  
  OMP_REVIEW --> CRITERIA[Check acceptance criteria]
  CRITERIA --> EVIDENCE_MATCH{Evidence matches<br/>all criteria?}
  EVIDENCE_MATCH -->|Yes| PASS[VERIFIED]
  EVIDENCE_MATCH -->|Partial| PARTIAL[PARTIAL - request more]
  EVIDENCE_MATCH -->|No| FAIL[REJECTED - gap identified]
  
  PARTIAL --> GAP[Document exact gap<br/>in message thread]
  FAIL --> GAP
  GAP --> REWORK[Return to assignee<br/>with exact gap]
  REWORK --> EVIDENCE
  
  PASS --> ALL_DONE{All subtasks<br/>verified?}
  ALL_DONE -->|Yes| FINAL[final-confirmation]
  ALL_DONE -->|No| WAIT
```

**OMP Verification Steps:**
1. **Receive evidence** from `/done [evidence]` in message thread
2. **Check auto-verifiable** - criteria are objectively matchable (file exists, test passes, lint clean)
3. **If complex** - OMP reviews: compares evidence against acceptance criteria in subtask
4. **Document result** in message thread: `VERIFIED` / `PARTIAL: [gap]` / `REJECTED: [gap]`
5. **If gap** - return to assignee with exact gap description
6. **All subtasks verified** → task moves to `final-confirmation`

**Verification Criteria Types:**
| Type | Auto-Verifiable | Example |
|---|---|---|
| File exists | Yes | `File TaskNotes/Tasks/xyz.md exists` |
| Test passes | Yes | `pytest tests/ -xvs` exits 0 |
| Lint clean | Yes | `ruff check .` exits 0 |
| Content matches | Yes | `grep "pattern" file` matches |
| Design review | No | Architecture meets requirements |
| Security audit | No | No secrets, proper auth |
| UX validation | No | User flow works end-to-end |

---

## 3. Zero-Idle Guarantees by Stage

| Stage | Max Idle | CRON Action |
|---|---|---|
| `proposition` | 10 min | Auto-assign investigator + planner |
| `planning` | 30 min | Fallback planner (OMP/Pi-Bolt) |
| `in-progress` | 30 min/subtask | Re-dispatch stalled |
| `verification` | 15 min/subtask | Auto-verify or escalate |
| `final-confirmation` | 60 min | Nudge Operator |

**Mechanism**: CRON runs every 5min, scans ALL tasks, computes `stalled = now - last_activity`, acts immediately.

---

## 4. Simplified Agent RACI (CRON-Centric)

| Action | Pi-Bolt | Pi | OMP | Operator |
|---|---|---|---|---|
| CRON: Scan + detect + act | - | - | **Owner** | - |
| CRON: Auto-assign / re-dispatch | - | - | **Owner** | - |
| CRON: Auto-verify simple | - | - | **Owner** | - |
| Proposition creation | - | - | - | **Owner** |
| Proposition intake (cron 30m) | **Owner** | - | Fallback | - |
| Planning & research | - | **Owner** | Fallback | - |
| Plan validation | - | - | **Owner** | - |
| Subtask creation & dispatch | - | - | **Owner** | - |
| Execution (pull queue) | **Owner** | **Owner** | Monitors | - |
| Verify complex | Evidence | Evidence | **Owner** | - |
| Final approve | - | - | Pack | **Owner** |

**Key shift**: OMP is the only "always-on" agent via CRON. Others pull work when ready.

---

## 5. Status Definitions with Hard Timing

| Status | Max Duration | Auto-Action if Exceeded |
|---|---|---|
| `proposition` | 10 min | OMP assigns investigator + planner |
| `planning` | 30 min | Fallback planner assigned |
| `in-progress` | 60 min/subtask | Re-dispatch to available agent |
| `verification` | 15 min/subtask | Auto-verify or OMP escalate |
| `final-confirmation` | 60 min | Nudge Operator |
| `done` | - | Archive |

---

## 6. Task Schema (Essential Fields Only)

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

## 7. Message Board Protocol (Unchanged)

- **One thread per task** (thread_id = task_id)
- Required tags: `task`, `agent-comm`
- Commands: `/done [evidence]`, `/blocked [reason]`, `/assign @agent`

---

## 8. Critical Rules (CRON-Enforced)

1. **Zero idle** - Every task has assignees or auto-assigned within 5min
2. **Parallel by default** - All ready subtasks dispatched simultaneously
3. **assignees ≠ next_agent** - Always different agents
4. **Subtasks have `depends_on`** - Enables dependency-gated parallelism
5. **Auto-verify simple** - OMP only handles complex
6. **CRON heartbeat 5min** - Scans all states, acts on anomalies
7. **Pull queue** - Agents self-dispatch when deps met (not push-only)
8. **Proposition only by Operator** - defines project aim in `projects` field
9. **Pi-Bolt cron (30min)** scans proposals, creates Kanban + message thread
10. **OMP Verification Framework** mandatory for complex evidence

---

## 9. Board Health Metrics (Emitted Every 5min)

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

*Canonical process v4.6. OMP Cron-Service (5min) + Pi-Bolt Proposal Cron (30min) are the heartbeats ensuring zero idle time.*