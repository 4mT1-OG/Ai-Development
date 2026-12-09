---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-09
status: active
owner: omp
version: 5.0
supersedes: 4.18
---

# Kanban Process v5.0 - Permanent Operating Procedure

This document defines the canonical Kanban process for the AiResearch agent team.
**All agents must follow this process.** It supersedes all prior versions.

**Core Aim:** Zero idle time — continuous flow from proposition to done with clear evidence gates.
**Design Principle:** Notification-first, write-second. Automation nudges; agents write cards.

---

## 1. Task Schema (Essential Fields Only)

### Required Fields on Task Cards

| Field | Required | Description |
|---|---|---|
| `id` | Yes | Unique task identifier (e.g., `20261209-fix-message-board`) |
| `title` | Yes | Human-readable title |
| `status` | Yes | One of: `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` |
| `priority` | Yes | `high` / `normal` / `low` |
| `projects` | Yes | List of project links (e.g., `[[Agent-Skill-Workflow-Program]]`) - main objective |
| `assignees` | Yes | List of agents **currently responsible** (never empty, never same as `next_agent`) |
| `next_agent` | Yes | Agent who takes over **next** (different from current assignees) |
| `tags` | Yes | Includes `task` (for TaskNotes Kanban) + category tags |
| `subtasks` | In planning | List of atomic subtasks with `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status` |
| `depends_on` | Optional | List of task_ids this task depends on |
| `dateCreated` | Yes | ISO timestamp |
| `dateModified` | Yes | ISO timestamp |
| `startedAt` | Optional | ISO timestamp when moved to in-progress |
| `completedAt` | Optional | ISO timestamp when moved to done |

### Assignees vs Next Agent Rule

- **assignees**: Agent(s) currently doing the work
- **next_agent**: Different agent who takes over after current phase
- **Never the same agent** — ensures handoffs and prevents bottlenecks
- **Multiple assignees allowed** for parallel work

---

## 2. Simplified Pipeline

### 2.1 TaskNotes Kanban (Status Flow) — 5 Linear States

```mermaid
flowchart LR
  K1[proposition] --> K2[planning]
  K2 --> K3[in-progress]
  K3 --> K4[verification]
  K4 --> K5[final-confirmation]
  K5 --> K6[done]
```

**5 linear states** — no duplicate `in-progress`. Each state has max duration (see Section 5).

---

### 2.2 Continuous Task Pipeline — Agent Sequence & Handoffs

```mermaid
flowchart TD
  OP["Operator creates proposition"] --> PROP["proposition"]
  PROP -->|Project aim defined in projects field| PROP_READY["Proposition ready"]
  
  %% PI-BOLT PICKS UP PROPOSITION (Cron 30min)
  PROP_READY -->|Saved to agent-memory/Active/proposals/| PROP_FILE["Proposal file"]
  CRON30["Cron 30min Pi-Bolt"] -->|Scans proposals/| PICKUP["Pi-Bolt picks up"]
  PICKUP -->|Creates Kanban card + Message thread| KANBAN["Task in Kanban status: proposition"]
  KANBAN -->|Assignees: Pi-Bolt next_agent: Pi| PROP_DONE["Proposition in Kanban"]
  
  %% PI-AGENT PLANNING & RESEARCH
  PROP_DONE -->|Assigned to Pi| PLAN["planning"]
  PLAN -->|Pi: Research + goal clarification + plan with atomic subtasks| PLAN_PI["Pi plans"]
  PLAN_PI --> SUBTASKS["Atomic subtasks + assignees + next_agent + depends_on + criteria + status"]
  SUBTASKS -->|OMP validates plan| VALID{"Plan OK?"}
  VALID -->|No| PLAN_PI
  VALID -->|Yes| PLAN_APPROVED["Plan approved by OMP"]
  
  %% OMP CREATES SUBTASKS & DELEGATES
  PLAN_APPROVED -->|OMP creates subtask cards| SUBTASK_CARDS["Subtasks in Kanban status: in-progress"]
  SUBTASK_CARDS -->|OMP delegates assignees + next_agent| DISPATCH["Parallel dispatch to agents"]
  
  %% PARALLEL EXECUTION
  DISPATCH --> EXEC["Execute subtask"]
  EXEC -->|Pi-Bolt: vault/file ops| EXEC_PB["Pi-Bolt executes"]
  EXEC -->|Pi: research/analysis| EXEC_PI["Pi executes"]
  EXEC -->|OMP: coordination| EXEC_OMP["OMP executes"]
  EXEC -->|OpenCode: code implementation/tests| EXEC_OC["OpenCode executes"]
  EXEC_PB --> DONE1["done evidence"]
  EXEC_PI --> DONE1
  EXEC_OMP --> DONE1
  EXEC_OC --> DONE1
  
  %% VERIFICATION (OMP Framework)
  DONE1 --> VERIFY{"All subtasks done + /done evidence?"}
  VERIFY -->|Yes| FINAL["final-confirmation"]
  VERIFY -->|No| WAIT["Wait for remaining"]
  
  %% FINAL CONFIRMATION
  FINAL --> OP["Operator approves"]
  OP -->|Yes| ARCHIVE["done → Archive"]
  OP -->|No| EXEC
```

*CRON monitoring across all states is covered in §2.3 (OMP) and §2.4 (per-agent).*

**Agent Responsibility Chain:**

| Phase | Primary Agent | Fallback Agent | Trigger / Input | Output |
|---|---|---|---|---|
| **Execution** | Pi-Bolt (vault) / Pi (research) / OMP (coord) / **Antigravity (`agy`)** (code/tests) | Each other | Dispatched subtask | `done evidence` in message thread |
126:| **Verification** | OMP (framework) / Auto (simple) | - | Evidence + acceptance criteria | `verified` or rejection with gap |
127:| **Final Confirmation** | Operator (only) | - | OMP verification pack | `done` to archive |
128:
129:**Key Points:**
130:- **Proposition only by Operator** — defines project aim in `projects` field
131:- **Pi-Bolt cron (30min)** scans `agent-memory/Active/proposals/`, creates Kanban + message thread
132:- **Pi-Agent** does planning & research; produces atomic subtasks with `depends_on`
133:- **OMP validates plan**, creates subtasks, delegates to agents (parallel dispatch)
134:- **Agents pull from queue** when `depends_on` met; log `done evidence` in message thread
135:- **Antigravity (`agy`) handles code implementation and test subtasks** — sole assignee while working
136:- **OMP Verification Framework** (detailed below) validates evidence against acceptance criteria
137:- **Parallel by default** — all ready subtasks dispatched simultaneously
139:- **Handover daemon (5min)** nudges idle agents once per task state; notification-only, never sets status (§2.8)
- **Pi-Bolt cron (30min)** scans `agent-memory/Active/proposals/`, creates Kanban + message thread
- **Pi-Agent** does planning & research; produces atomic subtasks with `depends_on`
- **OMP validates plan**, creates subtasks, delegates to agents (parallel dispatch)
- **Agents pull from queue** when `depends_on` met; log `done evidence` in message thread
- **OpenCode (`opencode`) handles code implementation and test subtasks** — sole assignee while working
- **OMP Verification Framework** (detailed below) validates evidence against acceptance criteria
- **Parallel by default** — all ready subtasks dispatched simultaneously
- **Message board** — single thread per task (thread_id = task_id), all communication logged
- **Handover daemon (5min)** nudges idle agents once per task state; notification-only, never sets status (§2.8)

---

### 2.3 OMP Cron-Service Scan Board - Heartbeat

```mermaid
flowchart TD
  CRON["OMP Cron every 5min"] --> SCAN["Scan ALL tasks ALL statuses"]
  SCAN --> COMPUTE["Compute: stalled = now - last_activity"]
  
  COMPUTE --> D1{"stalled > 10m proposition?"}
  D1 -->|Yes| A1["Auto-assign investigator + planner"]
  D1 -->|No| D2
  
  COMPUTE --> D2{"stalled > 30m planning?"}
  D2 -->|Yes| A2["Fallback planner OMP / Pi-Bolt"]
  D2 -->|No| D3
  
  COMPUTE --> D3{"stalled > 30m in-progress?"}
  D3 -->|Yes| A3["Re-dispatch to available agent"]
  D3 -->|No| D4
  
  COMPUTE --> D4{"stalled > 15m verification?"}
  D4 -->|Yes| A4["Auto-verify simple or OMP escalate"]
  D4 -->|No| D5
  
  COMPUTE --> D5{"stalled > 60m final-confirmation?"}
  D5 -->|Yes| A5["Nudge Operator"]
  D5 -->|No| D6
  
  COMPUTE --> D6{"unassigned assignees empty?"}
  D6 -->|Yes| A6["Auto-assign by skill + availability"]
  D6 -->|No| D7
  
  COMPUTE --> D7{"blocked blocked_reason set?"}
  D7 -->|Yes| A7["Escalate to Operator"]
  D7 -->|No| D8
  
  COMPUTE --> D8{"deps met depends_on all verified?"}
  D8 -->|Yes| A9["Dispatch ready subtasks in parallel"]
  D8 -->|No| D9
  
  COMPUTE --> D9{"priority shift high + aging?"}
  D9 -->|Yes| A10["Re-prioritize queue order"]
  D9 -->|No| METRICS
  
  A1 --> METRICS["Emit board_health metrics"]
  A2 --> METRICS
  A3 --> METRICS
  A4 --> METRICS
  A5 --> METRICS
  A6 --> METRICS
  A7 --> METRICS
  A9 --> METRICS
  A10 --> METRICS
  
  METRICS --> ALERT{"alerts?"}
  ALERT -->|Yes| NOTIFY["Notify OMP action items"]
  ALERT -->|No| END["Next cycle in 5min"]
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

### 2.4 Agent Cron-Service - Task Awareness (Every 15min)

**Model: notification-first, three evidence-gated transitions.** The per-agent cron
(`agent-memory/Active/scripts/agent-cron.py`; systemd timers `pi-cron`, `pi-bolt-cron`,
`omp-cron` (runs `agent-cron.py omp`), `operator-cron`) reads the board for threads
addressed to the running agent in the last hour and posts the next required action
**as `system`**, so it lands in that agent's inbox. It never invents work: everything is
either a nudge or a transition whose gate is satisfied.

```mermaid
flowchart TD
  CRON15["Agent Cron every 15min"] --> CHECK["Board: threads with to_agent = me (last 1h)"]
  CHECK -->|none| END["Wait next cycle"]
  CHECK --> GATE{"Which gate is satisfied?"}
  GATE -->|"proposition + Pi-Bolt"| T1["WRITE: proposition -> planning, assignees [Pi], next_agent omp"]
  GATE -->|"planning + omp"| T2{"Plan complete? (7 fields/subtask, next_agent != assignees)"}
  T2 -->|"no"| N2["Post PLAN REJECTED with missing fields - task stays planning"]
  T2 -->|"yes"| T3["WRITE: planning -> in-progress, assignees [subtask owner], next_agent omp"]
  GATE -->|"verification + omp"| T4{"All subtasks done AND /done evidence in thread?"}
  T4 -->|"no"| N4["Post VERIFICATION PENDING with exact gaps - task stays verification"]
  T4 -->|"yes"| T5["WRITE: verification -> final-confirmation, assignees [omp], next_agent Operator"]
  GATE -->|"planning + Pi"| N1["Post PLANNING REQUIRED (goal-skill contract)"]
  GATE -->|"in-progress"| N3["Post ACTION REQUIRED to the subtask owner"]
  GATE -->|"final-confirmation + Operator"| N5["Post OPERATOR APPROVAL REQUIRED (no write)"]
  T1 --> P1["Post next action in thread"]
  T3 --> P1
  T5 --> P1
  N1 --> P1
  N2 --> P1
  N3 --> P1
  N4 --> P1
  N5 --> P1
```

**Only three transitions are ever written, all gated:**

| From | To | Actor | Gate (All Must Pass) |
|---|---|---|---|
| `proposition` | `planning` | Pi-Bolt | Intake: Pi-Bolt is assignee |
| `planning` | `in-progress` | omp | Plan complete: every subtask has `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status`; no duplicate ids; `next_agent` never equals an assignee |
| `verification` | `final-confirmation` | omp | Every subtask `status: done` AND a `/done` + evidence message exists in the thread |

Everything else is a nudge. `final-confirmation → done` is **Operator-only and human** — automation never marks a task done.

**Pi planning contract (goal skill):** Pi is the planning owner. Planning output is defined
with Pi's goal skill (`/goal`): objective, success criteria, then the card's `subtasks`,
each carrying `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status`.
The card's acceptance criteria carry into every subtask's `criteria` (they may be refined,
never silently dropped). OMP's plan-review gate above rejects incomplete plans back to Pi.

**Message Board Protocol - Universal Visibility:**
- **1 taskid = 1 thread = 1 message board** (thread_id = task_id)
- **All agents see ALL messages** on each task thread
- Each agent filters for their own tasks (`to_agent = me` or `assignees` contains me)
- Single source of truth - no hidden context

---

### 2.5 Bounded Prepare to Self-Check to Handoff Loop

Every agent completing a task follows this bounded loop (revision limit: 2 passes):

```mermaid
flowchart TD
  START["Agent receives assigned task"] --> CHECK["Check scope criteria dependencies and status"]
  CHECK --> WORK["Produce or revise deliverable"]
  WORK --> SELF["Self-check every acceptance criterion"]
  SELF --> PASS{"Ready to hand off?"}
  PASS -->|No revisions remain| FIX["Fix gaps record checks"]
  FIX --> SELF
  PASS -->|No revision limit reached| ESCALATE["Post unresolved gaps to thread request OMP decision"]
  PASS -->|Yes| EVIDENCE["Post deliverable evidence checks and limitations"]
  EVIDENCE --> HANDOFF["Update status and ownership for next stage"]
  HANDOFF --> NEXT["Notify next_agent"]
```

**Revision Limit:** Maximum 2 self-revision passes. If criteria still cannot be met after 2 passes, post exact blocker and request OMP decision.

**Guardrail:** The revision loop must NOT silently rewrite the task's goal or acceptance criteria. If those need changing, OMP records the proposed change and obtains appropriate approval before work continues.

---

### 2.6 Agent-Specific Sequences

| Agent | Before Handoff: Improve and Check | Handoff |
|---|---|---|
| **Pi-Bolt - proposition intake** | Confirm proposal is operator-created has clear aim and project link not already ingested. Check required task fields; create/reuse task/thread idempotently. Flag missing info rather than inventing it. | Set status to `planning`; assign Pi-agent; set different `next_agent`. Include proposal source and unanswered questions in thread. |
| **Pi-agent - research and plan** | Check research supports plan; state assumptions and risks; split into atomic subtasks with owners distinct next_agents acceptance criteria and valid dependencies. Check for missing criteria and dependency cycles. Revise within limit. | Send plan to OMP for review. Keep in `planning`; assign OMP; set different `next_agent`. Include plan version and evidence or references in thread. |
| **Implementing agent - subtask work** | Confirm task assigned to you and dependencies met. Implement only scoped subtask; run acceptance checks; inspect result; attach evidence. Fix failures within revision limit. | Set status to `verification`; assign OMP; set different `next_agent`. Post what changed checks run results and known limitations. |
| **OpenCode (`opencode`) - code implementation** | Confirm subtask is code/test implementation. Keep OpenCode as sole assignee while working. Implement changes; run tests; attach evidence (test output, diffs). Do not change acceptance criteria. | Set status to `verification`; assign OMP; set different `next_agent`. Post diffs, test results, known limitations in thread. |
| **OMP - plan review / verification** | For plan: check scope task breakdown ownership dependencies risks testability before approving. For implementation: independently compare evidence with every acceptance criterion; do not rely on implementer's self-check. | If passed: record verification move subtask to `done`. If not: record exact gaps set to `in-progress` assign responsible implementer set different `next_agent`. |

---

### 2.7 OMP Verification Framework

```mermaid
flowchart TD
  EVIDENCE["Subtask done evidence"] --> CHECK{"Auto-verifiable?"}
  CHECK -->|Yes criteria matched| AUTO_PASS["AUTO-VERIFIED"]
  CHECK -->|No| OMP_REVIEW["OMP Review"]
  
  OMP_REVIEW --> CRITERIA["Check acceptance criteria"]
  CRITERIA --> EVIDENCE_MATCH{"Evidence matches all criteria?"}
  EVIDENCE_MATCH -->|Yes| PASS["VERIFIED"]
  EVIDENCE_MATCH -->|Partial| PARTIAL["PARTIAL request more"]
  EVIDENCE_MATCH -->|No| FAIL["REJECTED gap identified"]
  
  PARTIAL --> GAP["Document exact gap in message thread"]
  FAIL --> GAP
  GAP --> REWORK["Return to assignee with exact gap"]
  REWORK --> EVIDENCE
  
  PASS --> ALL_DONE{"All subtasks verified?"}
  ALL_DONE -->|Yes| FINAL["final-confirmation"]
  ALL_DONE -->|No| WAIT
```

**OMP Verification Record** - For every plan and completed task, OMP records **criterion to evidence to result to reviewer**:

| Criterion | Evidence | Result | Reviewer |
|---|---|---|---|
| Proposition quality |  |  | OMP |
| Plan quality |  |  | OMP |
| Execution evidence |  |  | OMP |
| Independent validation |  |  | OMP |
| Integration & coverage |  |  | OMP |
| Operator gate |  |  | Operator |

**Verification Gates (All Must Pass):**

| Gate | Check | If Fail |
|---|---|---|
| **1. Proposition Quality** | Aim clear in scope linked to project testable | Send back to Operator agents must not invent the task |
| **2. Plan Quality** | Each subtask has one owner a bounded deliverable dependencies acceptance criteria and a fallback assumptions and risks visible | Reject plan return to Pi with blockers |
| **3. Execution Evidence** | Artifact/result provided checks performed limitations documented | Done message alone is not evidence request evidence |
| **4. Independent Validation** | OMP runs applicable checks inspects deliverable against each criterion | Implementing agent cannot mark its own work verified |
| **5. Integration & Coverage** | Dependencies satisfied subtasks fit together every original acceptance criterion addressed | Reject return with integration gaps |
| **6. Operator Gate** | Operator acceptance ONLY after OMP verification passes | Operator approval distinct from technical verification |

**OMP Verification Steps:**
1. **Receive evidence** from `/done [evidence]` in message thread
2. **Check auto-verifiable** - criteria are objectively matchable (file exists test passes lint clean)
3. **If complex** - OMP reviews compares evidence against acceptance criteria in subtask
4. **Record verification** in message thread using verification record table:
   - Criterion to Evidence to Result (PASS/FAIL/PARTIAL) to Reviewer (OMP)
5. **If FAIL or PARTIAL** - subtask stays in `verification`; OMP records finding with criterion evidence result reviewer
6. **Rework assigned** - change subtask status to `in-progress`; set `assignees` to responsible agent; set `next_agent` to a different agent; document exact gap in message thread
7. **When rework complete** - agent posts new evidence; cycle repeats from step 1
8. **After all criteria PASS** - mark subtask `done`; store verification result evidence links and reviewer in message thread (or note)
9. **All subtasks VERIFIED** → task moves to `final-confirmation`

**Verification Gates Detail:**

| Gate | Criterion | Required Evidence | Auto-Verifiable |
|---|---|---|---|
| **1. Proposition Quality** | Aim clear in scope linked to project testable | Proposition text project link | No OMP judgment |
| **2. Plan Quality** | Each subtask has one owner a bounded deliverable dependencies acceptance criteria and a fallback assumptions and risks visible | Subtask cards risk register | Partial structure check |
| **3. Execution Evidence** | Artifact/result provided checks run limitations documented | File paths test output logs | Partial file/test existence |
| **4. Independent Validation** | OMP runs checks inspects deliverable | Test output inspection notes | No OMP must run |
| **5. Integration & Coverage** | Deps satisfied subtasks fit all criteria addressed | Dependency graph criteria trace | No OMP review |
| **6. Operator Gate** | Operator acceptance after OMP passes | OMP verification pack | No Operator only |

**Auto-Verifiable Types (OMP still records):**
| Type | Check | Example |
|---|---|---|
| File exists | `test -f path` | `File TaskNotes/Tasks/xyz.md exists` |
| Test passes | Command exits 0 | `pytest tests/ -xvs` exits 0 |
| Lint clean | Command exits 0 | `ruff check .` exits 0 |
| Content matches | `grep pattern file` | `grep pattern file` matches |

---

### 2.8 Task Handover Daemon - Once-Per-State Notifications

The handover daemon (`agent-memory/Active/scripts/agent-idle-handoff.sh`, systemd `task-handover-daemon.timer`) runs every 5 minutes (`OnBootSec=2min`, `OnUnitActiveSec=5min`, `RandomizedDelaySec=30`, oneshot, `TimeoutStartSec=300`). It detects idle agents/tasks and posts handover messages to the message board.

**Notification-only guarantee:** the daemon has no code path that writes task `status`. It never marks a task complete. Status changes remain with the assigned agent and OMP, and completion still requires `/done [evidence]` reviewed against acceptance criteria.

```mermaid
flowchart TD
  TICK["Timer every 5min"] --> IDLE["For each agent: idle = now - last_activity"]
  IDLE --> IDLEQ{"idle over 300s?"}
  IDLEQ -->|No| COMPLETE
  IDLEQ -->|Yes| SCAN["Scan task cards: agent is assignee or next_agent"]
  SCAN --> TIDLE{"thread idle over 600s and status not done?"}
  TIDLE -->|No| COMPLETE
  TIDLE -->|Yes| DEDUP{"STATE already notified?"}
  DEDUP -->|Yes| COMPLETE["Completion / final-confirmation branches"]
  DEDUP -->|No| ROUTE{"assignee or next_agent?"}
  ROUTE -->|assignee| REQ["HANDOVER REQUEST to assignee + HANDOVER NOTIFICATION to next_agent"]
  ROUTE -->|next_agent| READY["TASK READY FOR HANDOVER to next_agent"]
  REQ --> COMPLETE
  READY --> COMPLETE
  COMPLETE --> C1["recent /done within 1h + status done + next_agent: COMPLETION HANDOVER to next_agent, TASK COMPLETED to Operator"]
  COMPLETE --> C2["recent final-confirmation message within 1h + status final-confirmation: FINAL-CONFIRMATION READY to Operator"]
```

**Message types:**

| Trigger | Message | Recipient |
|---|---|---|
| Assignee idle, thread idle > 10 min | `HANDOVER REQUEST` | assignee |
| Same, with a `next_agent` | `HANDOVER NOTIFICATION` | next_agent |
| `next_agent` idle, thread idle > 10 min | `TASK READY FOR HANDOVER` | next_agent |
| `/done` in last hour + status `done` + `next_agent` | `COMPLETION HANDOVER` | next_agent |
| Same | `TASK COMPLETED` | Operator |
| Status `final-confirmation` | `FINAL-CONFIRMATION READY` | Operator |

**Once-per-state dedup:**
- Every notification ends with `STATE: [<status>|<dateModified>|<next_agent>]`.
- Before sending, the daemon checks for an existing system message on the same thread with the same kind and state signature, and skips if found.
- Result: one notification per task state, not one every 10 minutes. Any real card edit bumps `dateModified`, which changes the signature and re-arms exactly one notification.
- A card edit that does not bump `dateModified` will not re-notify.

**Known limitations (pre-existing):**
- Only the first item of a block-style `assignees:` list is parsed, so multi-assignee cards route only to the first.
- Agents are evaluated in order `Pi-Bolt -> Pi -> omp -> Operator -> OpenCode`; the first agent to post resets the thread idle timer, so later agents may skip the task in that cycle.
- `Operator` is skipped until it has sent at least one message.
- Handover messages are written `pending`; no process marks them read, so the board accrues rows at task-edit cadence.

---

## 3. Zero-Idle Guarantees by Stage

| Stage | Max Idle | CRON Action |
|---|---|---|
| `proposition` | 10 min | OMP assigns investigator + planner |
| `planning` | 30 min | Fallback planner assigned |
| `in-progress` | 60 min/subtask | Re-dispatch to available agent |
| `verification` | 15 min/subtask | Auto-verify or OMP escalate |
| `final-confirmation` | 60 min | Nudge Operator |

**Mechanism**: OMP CRON runs every 5min, scans ALL tasks, computes `stalled = now - last_activity`, acts immediately. The handover daemon (also 5min) adds once-per-state idle and completion notifications.

---

## 4. Simplified Agent RACI (CRON-Centric)

| Action                          | Pi-Bolt   | Pi        | OpenCode | OMP       | Operator  |
| ------------------------------- | --------- | --------- | --------- | --------- | --------- |
| CRON: Scan + detect + act       | -         | -         | -         | **Owner** | -         |
| CRON: Auto-assign / re-dispatch | -         | -         | -         | **Owner** | -         |
| CRON: Auto-verify simple        | -         | -         | -         | **Owner** | -         |
| Proposition creation            | -         | -         | -         | -         | **Owner** |
| Proposition intake (cron 30m)   | **Owner** | -         | -         | Fallback  | -         |
| Planning & research             | -         | **Owner** | -         | Fallback  | -         |
| Plan validation                 | -         | -         | -         | **Owner** | -         |
| Subtask creation & dispatch     | -         | -         | -         | **Owner** | -         |
| Execution (pull queue)          | **Owner** | **Owner** | **Owner** | Monitors  | -         |
| Verify complex                  | Evidence  | Evidence  | Evidence  | **Owner** | -         |
| Final approve                   | -         | -         | -         | Pack      | **Owner** |
| Agent cron (15min) task check   | **Owner** | **Owner** | **Owner** | **Owner** | **Owner** |
| Agent cron: gated transitions   | **Owner** | -         | -         | **Owner** | -         |

**Key shift**: OMP is the only "always-on" agent via CRON. Others pull work when ready. OpenCode (`opencode`) is sole assignee for code/test subtasks.

**Handover daemon**: systemd-owned automation, not an agent. It posts once-per-state idle and completion notifications (`HANDOVER REQUEST`, `TASK READY FOR HANDOVER`, `COMPLETION HANDOVER`, `FINAL-CONFIRMATION READY`) and never changes task status.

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

## 5.1 Task Schema (Essential Fields Only)

```yaml
id: "20261209-fix-message-board"
title: "Fix Message Board Visibility"
status: "in-progress"
priority: "high"
projects: ["[[Agent-Skill-Workflow-Program]]"]
assignees: ["Pi-Bolt"]          # current worker
next_agent: "omp"               # different agent for handoff
subtasks:
  - id: "sub-001"
    title: "Add command parser"
    assignees: ["OpenCode"]       # code implementation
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
- `depends_on` enables parallel dispatch when deps met
- `assignees` + `next_agent` (always different) enforced handoff
- `startedAt` / `completedAt` CRON computes stall time

---

## 6. Message Board Protocol (Universal Visibility)

> Canonical detail, lifecycle, dedupe and maintenance commands:
> `References/processes/message-board.md`. Summary below stays authoritative for the rules.

- **1 taskid = 1 thread = 1 message board** (thread_id = task_id)
- **All agents see ALL messages** on each task thread
- Each agent filters for their tasks (`to_agent = me` or `assignees` contains me)
- Single source of truth - no hidden context
- Required tags: `task`, `agent-comm`
- Commands: `/done [evidence]`, `/blocked [reason]`, `/assign @agent`
- On completion/delegation: agent posts update, notifies `next_agent`
- **Shared loop** (A1/A2/B1/B2/C1/D1): see `References/processes/message-board.md` §10

---

## 6.1 Archive on Completion

When a task reaches `done`:
1. Card is moved from `TaskNotes/Tasks/` to `TaskNotes/Archive/`
2. Message board thread is marked `read` in DB
2. Card removed from active Kanban view

---

## 7. Critical Rules (CRON-Enforced)

1. **Zero idle** - Every task has assignees or auto-assigned within 5min
2. **Parallel by default** - All ready subtasks dispatched simultaneously
3. **assignees not next_agent** - Always different agents
4. **Subtasks have `depends_on`** - Enables dependency-gated parallelism
5. **Auto-verify simple** - OMP only handles complex
6. **CRON heartbeat 5min** - Scans all states acts on anomalies
7. **Pull queue** - Agents self-dispatch when deps met (not push-only)
8. **Proposition only by Operator** - defines project aim in `projects` field
9. **Pi-Bolt cron (30min)** scans proposals creates Kanban + message thread
10. **OMP Verification Framework** mandatory for complex evidence
11. **Agent cron (15min)** checks message board for their tasks; notification-first with three evidence-gated transitions (proposition→planning, planning→in-progress, verification→final-confirmation); never marks done
12. **On completion/delegation** - agent posts update notifies `next_agent`
13. **Failed/partial verification** - subtask stays in `verification`; OMP records finding; rework assigned with status to `in-progress` new assignees different next_agent
14. **After all criteria pass** - mark subtask `done`; store verification result evidence links reviewer in message thread
15. **Revision limit: 2 passes** - agents self-revise at most twice before escalating
16. **No silent goal/criteria changes** - OMP must approve any goal or criteria changes
17. **OpenCode sole assignee** - for code/test subtasks; OpenCode cannot mark own work verified
18. **Handover daemon (5min)** - notifies once per task state (`status|dateModified|next_agent`); notification-only, never changes status
19. **Pi planning contract** - Pi plans with the goal skill (`/goal`); every subtask has `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status`; OMP rejects incomplete plans
20. **Archive on completion** - done tasks auto-moved to `TaskNotes/Archive/`

---

## 8. Board Health Metrics (Emitted Every 5min)

```yaml
board_health:
  timestamp: "2026-12-08T18:30:00Z"
  counts: {proposition: 2, planning: 1, in_progress: 3, verification: 1}
  stalled: []
  unassigned: []
  blocked: []
  utilization: {Pi-Bolt: 80%, Pi: 40%, OpenCode: 60%, OMP: 60%}
  aging: {oldest_prop: "5m", oldest_plan: "12m"}
  alerts: []
```

---

*Canonical process v5.0. OMP Cron-Service (5min) + Task Handover Daemon (5min) + Pi-Bolt Proposal Cron (30min) + Agent Task Cron (15min) are the heartbeats ensuring zero idle time. OpenCode config lives at ~/.config/opencode/ and Antigravity config at ~/.gemini/antigravity-cli/ and ~/.gemini/config/.*