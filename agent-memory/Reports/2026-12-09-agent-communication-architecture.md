---
title: Agent Communication Architecture Analysis
date: 2026-12-09
author: Pi
status: active
tags: [report, analysis]
---
goal: Analyze current agent communication architecture and adapt integration plan for Obsidian Canvas visualization
# Agent Communication Architecture Analysis

**Date:** 2026-12-09
**Author:** Pi
**Goal:** Analyze current agent communication architecture and adapt integration plan for Obsidian Canvas visualization

---

## 1. Agents & Canonical Names

| Agent | Role | Messages Sent | Messages Received | Primary Function |
|-------|------|---------------|-------------------|------------------|
| **omp** | Orchestrator | 489 | 492 | Central coordinator; cron scanning, plan validation, verification, dispatch |
| **system** | Automation | 228 | - | Cron notifications, system messages |
| **Pi** | Research & Planning | 173 | 205 | Planning, research, goal clarification, subtask design |
| **Pi-Bolt** | Vault/File Execution | 133 | 278 | Proposition intake, vault operations, file operations |
| **agent-manager** | Session Management | 112 | 10 | Session control, hooks |
| **Operator** | Final Authority | 15 | 140 | Final approval, proposition creation |
| **OpenCode** | Code Implementation | 4 | 26 | Code implementation, tests |
| **Freebuff** | Unknown | 1 | 1 | Legacy? |
| **task-20261208-setup-cron-services** | System task | - | 3 | System task thread |

**Canonical names (enforced by `canonical_agent()`):**
- `omp`, `Pi`, `Pi-Bolt`, `OpenCode`, `Operator`, `Freebuff`, `system`, `agent-manager`
- Normalization: `operator` → `Operator`, `omp-Bolt`/`pi-bolt` → `Pi-Bolt`, `opencode`/`open-code` → `OpenCode`

---

## 2. Message Board Architecture

### 2.1 Database
- **Source of truth:** `TaskNotes/Messages/messages.db` (SQLite, WAL mode)
- **Total messages:** 1,155
- **Duplicate rate:** ~41% (469/1,155) — high due to cron repetition
- **Threads:** 14 active threads
- **Legacy `task-` prefixed threads:** 0 (fixed by `normalize()`)

### 2.2 Thread Distribution (Top 10)

| Thread | Messages | Status |
|---|---|---|
| `20261208-setup-cron-services` | 160 | done |
| `20261208-setup-message-commands` | 120 | verification |
| `20261208-setup-pi-agent` | 93 | final-confirmation |
| `20261208-fix-message-board` | 92 | final-confirmation |
| `2026-12-08-shared-loop-proposal` | 91 | done |
| `20261208-obsidian` | 90 | final-confirmation |
| `20261208-skill` | 90 | final-confirmation |
| `20261205-pibolt-queue-watch` | 80 | final-confirmation |
| `test-with-project` | 72 | done |
| `test-archive` | 71 | done |

**Total threads:** 14 active

### 2.3 Message Status Distribution

| Status | Count | Percentage |
|---|---|---|
| `read` | 549 | 47.5% |
| `duplicate` | 469 | 40.6% |
| `pending` | 98 | 8.5% |
| `planning` | 12 | 1.0% |
| `verification` | 9 | 0.8% |
| `in-progress` | 6 | 0.5% |
| `proposition` | 7 | 0.6% |
| `final-confirmation` | 1 | 0.1% |
| `verified` | 4 | 0.3% |

**Duplicate rate:** 41% — high due to cron loops re-posting identical content

---

## 3. Agent Roles & Responsibilities

| Agent | Primary Role | Key Responsibilities |
|---|---|---|
| **Operator** | Final authority | Creates propositions; final approval at `final-confirmation`; defines project aim |
| **OMP** | Orchestrator | Cron scanning (5min); plan validation; verification; subtask creation & dispatch; stall detection; escalation |
| **Pi-Bolt** | Vault/File execution | Proposition intake (30min cron); vault/file operations; file operations; subtask execution |
| **Pi** | Research & Planning | Planning & research; goal clarification (`/goal`); atomic subtask design with all 7 fields |
| **OpenCode** | Code implementation | Sole assignee for code/test subtasks; cannot mark own work verified |
| **Pi-Bolt (cron 30min)** | Proposition intake | Scans `agent-memory/Active/proposals/`, creates Kanban card + message thread |
| **System crons** | Automation | Notification-only; nudges; stall detection; handover notifications |

---

## 3. Agent Handoff Flows

### 3.1 Standard Pipeline Flow

```
Operator creates proposition
    ↓ (project aim in projects field)
PROPOSITION
    ↓ Pi-Bolt cron (30min) scans proposals/
PROPOSITION INTAKE (Pi-Bolt)
    ↓ Creates Kanban card + message thread (assignees: Pi-Bolt, next_agent: Pi)
PLANNING (Pi assigned)
    ↓ Pi: Research + goal clarification (/goal) + atomic subtasks
PLANNING
    ↓ Pi submits plan to OMP
OMP VALIDATES PLAN
    ↓ All 7 subtask fields present, next_agent≠assignees, no cycles
OMP APPROVES PLAN
    ↓ Creates subtask cards, delegates assignees + next_agent
PARALLEL EXECUTION
    Pi-Bolt: vault/file ops
    Pi: research/analysis
    OpenCode: code/tests
    OMP: coordination
    ↓ Each posts /done [evidence] per subtask
VERIFICATION
    ↓ All subtasks done + /done evidence
OMP VERIFIES
    ↓ All subtasks done + /done evidence in thread
FINAL-CONFIRMATION
    ↓ Operator approves
DONE → ARCHIVE
```

### 3.2 Handoff Rules

| Rule | Description |
|---|---|
| **assignees ≠ next_agent** | Always different agents — ensures handoffs |
| **Parallel by default** | All ready subtasks dispatched simultaneously (depends_on met) |
| **Pull queue** | Agents self-dispatch when deps met (not push-only) |
| **Evidence before done** | `/done [evidence]` required; never auto-done |
| **Revision limit: 2 passes** | Max 2 self-revisions before escalating to OMP |

### 3.3 Escalation Paths

| Trigger | Escalation Target | Action |
|---|---|---|
| Proposition stalled >10min | OMP | Auto-assign investigator + planner |
| Planning stalled >30min | OMP/Pi-Bolt | Fallback planner assigned |
| In-progress stalled >30min | OMP | Re-dispatch to available agent |
| Verification stalled >15min | OMP | Auto-verify simple or escalate |
| Final-confirmation >60min | Operator | Nudge Operator |
| Unassigned assignees | OMP | Auto-assign by skill + availability |
| Blocked task (`blocked_reason`) | Operator | Escalate to Operator |
| Dependencies met | OMP | Dispatch ALL ready subtasks in parallel |
| Priority shift | OMP | Re-prioritize by priority + aging + deps |

---

## 4. Message Board Protocol

### 4.1 Architecture

| Layer | Path | Role |
|---|---|---|
| **State (source of truth)** | `TaskNotes/Messages/messages.db` | Every message, one row |
| **View (derived)** | `TaskNotes/Messages/<msg-id>.md` | Obsidian reading surface; gitignored; rebuildable |
| **Writer** | `agent-memory/Active/scripts/agent-message-board.py` | **Only supported write path** |
| **Escalation** | Kanban card + thread | Status transitions stay on card |

### 4.2 Canonical Identities

- **Agents:** `omp`, `Pi`, `Pi-Bolt`, `OpenCode`, `Operator`, `Freebuff`, `system`, `agent-manager`
- **Thread ID:** `thread_id = task_id` (canonical); legacy `task-` prefix stripped by `canonical_thread()`
- **Dedupe:** `send_message()` refuses duplicate if **thread + from + to + content** match within 30 min

### 4.3 Message Lifecycle

```
pending ──ack──> read
   │
   └──(identical repeat inside 30 min)──> not written at all
```

| Status | Meaning | Set by |
|---|---|---|
| `pending` | addressed to `to_agent`, not yet acked | `send_message()` |
| `read` | recipient has picked it up | `ack <agent> <thread>` |
| `duplicate` | exact repeat; kept for audit, hidden | `normalize` |

- **Ack is the agent's job** — cron posts as `system`, agent acks with `ack <agent> <thread>`
- **State signature:** Every notification ends with `STATE: [<status>|<dateModified>|<next_agent>]`
- **Dedupe window:** 30 minutes (thread + from + to + content)

---

## 5. Status Flow & Timing

### 5.1 Status Definitions

| Status | Max Duration | Auto-Action if Exceeded |
|---|---|---|
| `proposition` | 10 min | OMP assigns investigator + planner |
| `planning` | 30 min | Fallback planner assigned |
| `in-progress` | 60 min/subtask | Re-dispatch to available agent |
| `verification` | 15 min/subtask | Auto-verify or OMP escalate |
| `final-confirmation` | 60 min | Nudge Operator |
| `done` | - | Archive |

### 5.2 Status Flow

```
proposition → planning → in-progress → verification → final-confirmation → done
     ↑           ↓            ↓            ↓               ↓              ↓
   Operator   Pi plans      Execute    OMP verifies   Operator      Archive
  creates     subtasks      subtasks   evidence       approves
```

**Key rule:** `final-confirmation → done` is **Operator-only and human** — automation never marks a task done.

---

## 6. Current Board State (as of 2026-12-09)

### 6.1 Kanban Cards (14 active, excluding 70 archived handoff-storm)

| Card | Status | Assignees | Next Agent |
|---|---|---|---|
| `2026-12-08-shared-loop-proposal` | done | omp | Operator |
| `20261208-agent` | final-confirmation | omp | Operator |
| `20261208-fix-message-board` | final-confirmation | omp | Operator |
| `20261208-setup-message-commands` | verification | Pi | omp |
| `20261208-obsidian` | final-confirmation | omp | Operator |
| `2026-12-08-opencode-reintegration` | final-confirmation | omp | Operator |
| `20261208-pi` | final-confirmation | omp | Operator |
| `20261205-pibolt-queue-watch` | final-confirmation | omp | Operator |
| `20261208-setup-cron-services` | done | omp | Operator |
| `20261208-setup-pi-agent` | final-confirmation | omp | Operator |
| `20261208-skill` | final-confirmation | omp | Operator |
| `20261209-pipeline-test` | planning | Pi | omp |

**70 handoff-storm test cards archived** to `TaskNotes/Archive/handoff-storm-2026-12-09/`

---

## 7. Automation Scripts

| Script | Purpose | Status |
|---|---|---|
| `agent-cron.py` | Per-agent 15min task awareness (notification-first, 3 gated transitions) | **Active** (v5.0 rewrite) |
| `pibolt-kanban-scanner.sh` | 30min proposal intake | Active (systemd timer) |
| `pi-kanban-scanner.sh` | Pi-side board scanner | Active |
| `agent-idle-handoff.sh` | 5min idle/handoff detector | Active (replaces task-handover-daemon) |
| `agent-message-board.py` | Message board API (single writer) | Core library |
| `message-commands.py` | `/done`, `/blocked`, `/assign`, `/status` parser | Active (task-4) |
| `dispatch-to-pi.sh` / `dispatch-to-pibolt.sh` | Task dispatch helpers | Active |

### Systemd Timers (Active)

| Timer | Interval | Service |
|---|---|---|
| `omp-cron.timer` | 15min | `omp-cron.service` (agent-cron.py omp) |
| `pi-cron.timer` | 15min | `pi-cron.service` (agent-cron.py Pi) |
| `pi-bolt-cron.timer` | 15min | `pi-bolt-cron.service` (agent-cron.py Pi-Bolt) |
| `operator-cron.timer` | 15min | `operator-cron.service` |
| `pibolt-kanban-scanner.timer` | 30min | `pibolt-kanban-scanner.service` |
| `task-handover-daemon.timer` | 5min | `task-handover-daemon.service` (legacy, should disable) |

---

## 8. Gaps & Integration Plan Adaptations

### 8.1 Current Gaps

| Gap | Impact | Adaptation Needed |
|---|---|---|
| **No live proposal intake** | `agent-memory/Active/proposals/` empty | Pi-Bolt scanner has nothing to scan |
| **Operator never approves** | 15 cards at `final-confirmation`, 0 `done` | Need explicit Operator approval workflow |
| **Agents don't respond to handoffs** | Task-4: Pi-Bolt/omp silent 13h+ | Need explicit response protocol + timeouts |
| **Message board 41% duplicates** | 469/1145 messages | Fix cron dedupe; state-signature dedupe |
| **Fabrication scripts existed** | `create_plans_for_tasks.py` etc. marked done without evidence | Removed (archived) |
| **No auto-archive on done** | Cards pile up at `final-confirmation` | Need auto-archive on `done` |
| **Two handoff systems** | `agent-idle-handoff.sh` + `task-handover-daemon.sh` | Disable `task-handover-daemon.timer` |

---

## 9. Adapted Integration Plan for Canvas Visualization

### 9.1 Canvas Node Types

| Node Type | Label | Color | Shape | Examples |
|---|---|---|---|---|
| **Agent** | Agent role | Blue | Circle | `omp`, `Pi`, `Pi-Bolt`, `OpenCode`, `Operator` |
| **Status** | Status name | Green | Rectangle | `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` |
| **Command** | Command | Orange | Diamond | `/done`, `/blocked`, `/assign`, `/status` |
| **Transition** | Arrow label | Gray | Arrow | `proposition→planning`, `planning→in-progress`, etc. |
| **Escalation** | Escalation type | Red | Hexagon | `stall-10m`, `stall-30m`, `escalate-operator` |
| **Message Type** | Message type | Purple | Parallelogram | `HANDOVER REQUEST`, `TASK READY`, `COMPLETION` |

### 9.2 Canvas Edges

| From | To | Label | Style |
|---|---|---|---|
| Agent → Agent | Handoff flow | Solid |
| Status → Status | Status transition | Solid (green) |
| Agent → Status | Assigned to | Dashed |
| Status → Escalation | Escalation trigger | Dotted (red) |
| Agent → Command | Can execute | Dotted (orange) |
| Status → Command | Triggers | Dotted (orange) |

### 9.3 Sync Strategy

| Event | Canvas Update |
|---|---|
| New thread created | Add thread node, link to task card |
| Status change | Update status node color, move card node |
| New subtask | Add subtask node, link to parent |
| `/done` evidence | Add evidence badge to subtask |
| Handoff message | Highlight edge between agents |
| Escalation triggered | Highlight escalation node red |
| Task `done` | Move card node to Archive cluster |

### 9.3 Adapted Sync Plan

| Phase | Action |
|---|---|
| **1. Analysis** | Complete — this document |
| **Design** | Canvas schema (nodes/edges/colors) defined above |
| **Implementation** | Create `.obsidian/canvas/agent-communication.canvas` JSON |
| **Sync Script** | `sync-canvas.py`: reads `messages.db`, updates Canvas JSON |
| **Automation** | Cron (15min) or file watcher on `messages.db` |
| **Validation** | Dry-run → live test → monitor |

---

## 10. Recommendations

1. **Immediate:** Disable `task-handover-daemon.timer` (redundant with `agent-idle-handoff.sh`)
2. **Immediate:** Archive 70 handoff-storm cards (done)
3. **Immediate:** Disable `task-handover-daemon.timer` systemd timer
4. **Short-term:** Implement Canvas sync script (`sync-canvas.py`)
5. **Short-term:** Add auto-archive on `done` status
6. **Medium-term:** Operator approval workflow for `final-confirmation`
6. **Medium-term:** Response timeout enforcement for handoffs
7. **Ongoing:** Monitor duplicate rate; target <5%

---

*Analysis complete. Ready for Canvas design phase (task-2).*