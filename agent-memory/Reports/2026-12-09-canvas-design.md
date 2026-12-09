---
---
title: "Obsidian Canvas Design: Agent Communication Visualization"
date: 2026-12-09
author: Pi
status: active
tags: [report, analysis]
---

goal: Design Canvas layout for agent handoff protocol visualization
# Obsidian Canvas Design: Agent Communication Visualization

**Date:** 2026-12-09
**Author:** Pi
**Goal:** Design Canvas layout for agent handoff protocol visualization
**Source:** Based on architecture analysis in `2026-12-09-agent-communication-architecture.md`

---

## 1. Canvas Overview

**File:** `.obsidian/canvas/agent-communication.canvas`
**Format:** Obsidian Canvas JSON (nodes + edges)
**Purpose:** Visual map of agent handoff protocols, message board commands, status flow, escalation paths

---

## 2. Node Specifications

### 2.1 Node Types

| Type | Label Prefix | Color | Shape | Size | Examples |
|---|---|---|---|---|---|
| **agent** | Agent | `#3b82f6` (blue) | circle | 120x120 | `omp`, `Pi`, `Pi-Bolt`, `OpenCode`, `Operator` |
| **status** | Status | `#22c55e` (green) | rectangle | 140x80 | `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` |
| **command** | Command | `#f97316` (orange) | diamond | 100x100 | `/done`, `/blocked`, `/assign`, `/status` |
| **escalation** | Escalation | `#ef4444` (red) | hexagon | 110x110 | `stall-10m`, `stall-30m`, `stall-15m`, `stall-60m`, `blocked` |
| **message** | Message Type | `#a855f7` (purple) | parallelogram | 140x80 | `HANDOVER REQUEST`, `TASK READY`, `COMPLETION`, `FINAL-CONFIRMATION` |
| **agent-cron** | Cron Job | `#64748b` (slate) | circle | 100x100 | `agent-cron (Pi)`, `agent-cron (Pi-Bolt)`, `agent-cron (omp)`, `operator-cron` |
| **board** | Board State | `#8b5cf6` (violet) | rectangle | 160x90 | `Message Board DB`, `Kanban Board` |

### 2.2 Node Definitions

#### Agent Nodes (5)

| ID | Label | Position | Metadata |
|---|---|---|---|
| `node-omp` | OMP<br>Orchestrator | (100, 100) | role: orchestrator; cron: 5min scan |
| `node-pi` | Pi<br>Research & Planning | (100, 300) | role: planner; goal-skill |
| `node-pibolt` | Pi-Bolt<br>Vault/File Ops | (100, 500) | role: executor; proposition intake |
| `node-opencode` | OpenCode<br>Code Impl | (100, 700) | role: code/tests; sole assignee |
| `node-operator` | Operator<br>Final Authority | (100, 900) | role: final approval |

#### Status Nodes (6)

| ID | Label | Position | Color |
|---|---|---|---|
| `status-prop` | proposition<br>(10 min max) | (350, 100) | `#22c55e` |
| `status-plan` | planning<br>(30 min max) | (350, 250) | `#22c55e` |
| `status-iprog` | in-progress<br>(60 min/subtask) | (350, 400) | `#22c55e` |
| `status-verify` | verification<br>(15 min/subtask) | (350, 550) | `#22c55e` |
| `status-final` | final-confirmation<br>(60 min max) | (350, 700) | `#22c55e` |
| `status-done` | done<br>→ Archive | (350, 850) | `#22c55e` |

#### Command Nodes (4)

| ID | Label | Position |
|---|---|---|
| `cmd-done` | `/done [evidence]` | (600, 100) |
| `cmd-blocked` | `/blocked [reason]` | (600, 250) |
| `cmd-assign` | `/assign @agent` | (600, 400) |
| `cmd-status` | `/status <status>` | (600, 550) |

#### Escalation Nodes (5)

| ID | Label | Position | Trigger |
|---|---|---|---|
| `esc-prop` | Proposition stall >10m | (850, 100) | OMP assigns investigator |
| `esc-plan` | Planning stall >30m | (850, 250) | Fallback planner (OMP/Pi-Bolt) |
| `esc-iprog` | In-progress stall >30m | (850, 400) | Re-dispatch to available agent |
| `esc-verify` | Verification stall >15m | (850, 550) | Auto-verify or OMP escalate |
| `esc-final` | Final-confirmation >60m | (850, 700) | Nudge Operator |

#### Message Type Nodes (4)

| ID | Label | Position | Trigger |
|---|---|---|---|
| `msg-handover-req` | HANDOVER REQUEST | (1100, 200) | Assignee idle >10min |
| `msg-handover-notif` | HANDOVER NOTIFICATION | (1100, 350) | To next_agent |
| `msg-completion` | COMPLETION HANDOVER | (1100, 500) | /done + status=done |
| `msg-final` | FINAL-CONFIRMATION READY | (1100, 700) | Status=final-confirmation |

#### System Nodes

| ID | Label | Position |
|---|---|---|
| `sys-message-board` | Message Board DB | (600, 750) |
| `sys-kanban` | Kanban Board | (600, 850) |
| `cron-omp` | OMP Cron (5min) | (100, -100) |
| `cron-pi` | Pi Cron (15min) | (100, 300) |
| `cron-pibolt` | Pi-Bolt Cron (15min) | (100, 500) |
| `cron-operator` | Operator Cron (15min) | (100, 900) |
| `cron-pibolt-30` | Pi-Bolt Proposal (30min) | (100, 500) |
| `daemon-handover` | Handover Daemon (5min) | (1100, 900) |

---

## 3. Edge Specifications

### 3.1 Handoff Flow Edges (Agent → Agent)

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `node-omp` | `node-pibolt` | "proposition intake" | solid | `#3b82f6` |
| `node-pibolt` | `node-pi` | "planning handoff" | solid | `#3b82f6` |
| `node-pi` | `node-omp` | "plan submission" | solid | `#3b82f6` |
| `node-omp` | `node-pibolt` | "subtask dispatch" | solid | `#3b82f6` |
| `node-omp` | `node-pi` | "research dispatch" | solid | `#3b82f6` |
| `node-omp` | `node-opencode` | "code/test dispatch" | solid | `#3b82f6` |
| `node-pibolt` | `node-omp` | "/done evidence" | dashed | `#22c55e` |
| `node-pi` | `node-omp` | "/done evidence" | dashed | `#22c55e` |
| `node-opencode` | `node-omp` | "/done evidence" | dashed | `#22c55e` |
| `node-omp` | `node-operator` | "verification pack" | solid | `#ef4444` |
| `node-operator` | `node-archive` | "archive" | solid | `#8b5cf6` |

### 3.2 Status Flow Edges (Status → Status)

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `status-prop` | `status-plan` | "proposition→planning (Pi-Bolt intake)" | solid | `#22c55e` |
| `status-plan` | `status-iprog` | "planning→in-progress (OMP approves)" | solid | `#22c55e` |
| `status-iprog` | `status-verify` | "in-progress→verification (all /done)" | solid | `#22c55e` |
| `status-verify` | `status-final` | "verification→final-confirmation (OMP)" | solid | `#ef4444` |
| `status-final` | `status-done` | "Operator approves" | solid | `#8b5cf6` |
| `status-done` | `archive` | "auto-archive" | dashed | `#8b5cf6` |

### 3.3 Gated Transition Edges (Agent Cron)

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `cron-pibolt` | `node-pibolt` | "proposition intake (30min)" | dashed | `#64748b` |
| `cron-pi` | `node-pi` | "planning nudge (15min)" | dashed | `#64748b` |
| `cron-omp` | `node-omp` | "stall scan (5min)" | dashed | `#64748b` |
| `cron-pi` | `node-pi` | "PLANNING REQUIRED nudge" | dotted | `#64748b` |
| `cron-omp` | `node-omp` | "PLAN REJECTED/APPROVED" | solid | `#3b82f6` |
| `cron-pibolt` | `node-pibolt` | "ACTION REQUIRED nudge" | dotted | `#64748b` |
| `cron-omp` | `node-omp` | "VERIFICATION PENDING/PASSED" | solid | `#ef4444` |

### 3.4 Escalation Edges

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `status-prop` | `esc-prop` | "stall >10m" | dotted | `#ef4444` |
| `esc-prop` | `node-omp` | "auto-assign investigator" | solid | `#ef4444` |
| `status-plan` | `esc-plan` | "stall >30m" | dotted | `#ef4444` |
| `esc-plan` | `node-omp` | "fallback planner" | solid | `#ef4444` |
| `esc-plan` | `node-pibolt` | "fallback planner" | solid | `#ef4444` |
| `status-iprog` | `esc-iprog` | "stall >30m" | dotted | `#ef4444` |
| `esc-iprog` | `node-omp` | "re-dispatch" | solid | `#ef4444` |
| `status-verify` | `esc-verify` | "stall >15m" | dotted | `#ef4444` |
| `esc-verify` | `node-omp` | "auto-verify/escalate" | solid | `#ef4444` |
| `status-final` | `esc-final` | "stall >60m" | dotted | `#ef4444` |
| `esc-final` | `node-operator` | "nudge Operator" | solid | `#ef4444` |

### 3.5 Command Edges

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `node-pi` | `cmd-done` | "executes /done" | dotted | `#f97316` |
| `node-pibolt` | `cmd-done` | "executes /done" | dotted | `#f97316` |
| `node-opencode` | `cmd-done` | "executes /done" | dotted | `#f97316` |
| `node-omp` | `cmd-blocked` | "executes /blocked" | dotted | `#f97316` |
| `node-omp` | `cmd-assign` | "executes /assign" | dotted | `#f97316` |
| `node-omp` | `cmd-status` | "executes /status" | dotted | `#f97316` |
| `cmd-done` | `status-verify` | "triggers verification" | solid | `#f97316` |
| `cmd-blocked` | `esc-blocked` | "triggers escalation" | dotted | `#ef4444` |
| `cmd-assign` | `agent` | "reassigns subtask" | dotted | `#f97316` |

### 3.6 Message Flow Edges

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `daemon-handover` | `msg-handover-req` | "assignee idle >10m" | solid | `#a855f7` |
| `daemon-handover` | `msg-handover-notif` | "notifies next_agent" | solid | `#a855f7` |
| `msg-handover-req` | `msg-handover-notif` | "pair" | dashed | `#a855f7` |
| `node-omp` | `msg-completion` | "/done + status=done" | solid | `#a855f7` |
| `msg-completion` | `node-archive` | "completion handover" | solid | `#8b5cf6` |
| `status-final` | `msg-final` | "final-confirmation ready" | solid | `#a855f7` |
| `msg-final` | `node-operator` | "notifies Operator" | solid | `#a855f7` |

### 3.6 System Edges

| From | To | Label | Style | Color |
|---|---|---|---|---|
| `sys-message-board` | `sys-kanban` | "sync" | dashed | `#8b5cf6` |
| `sys-message-board` | `cron-pi` | "reads threads" | dashed | `#64748b` |
| `sys-message-board` | `cron-pibolt` | "reads threads" | dashed | `#64748b` |
| `sys-message-board` | `cron-omp` | "reads threads" | dashed | `#64748b` |
| `sys-message-board` | `cron-operator` | "reads threads" | dashed | `#64748b` |
| `daemon-handover` | `sys-message-board` | "reads threads" | dashed | `#64748b` |

---

## 4. Canvas Layout Zones

| Zone | X Range | Y Range | Contents |
|---|---|---|---|
| **Cron Zone** | 0-200 | -150 to 0 | System crons |
| **Agent Column** | 0-200 | 0-1000 | 5 agent nodes |
| **Status Column** | 300-500 | 0-1000 | 6 status nodes |
| **Commands** | 550-700 | 0-600 | 4 command nodes |
| **Escalations** | 800-950 | 0-800 | 5 escalation nodes |
| **Message Types** | 1050-1200 | 150-750 | 4 message nodes |
| **System Nodes** | 550-700 | 700-950 | Board, DB |
| **Cron Nodes** | 0-200 | -100 to 900 | Cron jobs |
| **Handover Daemon** | 1050-1200 | 150-950 | Handover messages |

---

## 5. Styling Rules

| Property | Value |
|---|---|
| **Node border** | 2px solid matching node color |
| **Node text** | White on colored background, black on light |
| **Edge width** | 2px (solid), 1.5px (dashed), 1px (dotted) |
| **Edge arrows** | Arrowhead on target end |
| **Labels on edges** | Centered, 11px, same color as edge |
| **Node padding** | 12px horizontal, 8px vertical |
| **Font** | System UI, 12px |
| **Selection highlight** | 3px outline, `#fbbf24` (amber) |

---

## 6. Implementation Notes

### 6.1 Canvas JSON Structure

```json
{
  "nodes": [
    {"id": "node-omp", "type": "text", "x": 100, "y": 100, "width": 120, "height": 120, "color": "#3b82f6", "text": "OMP\nOrchestrator"},
    ...
  ],
  "edges": [
    {"id": "edge-1", "fromNode": "node-omp", "toNode": "node-pibolt", "label": "proposition intake", "color": "#3b82f6", "style": "solid"},
    ...
  ]
}
```

### 6.2 Sync Update Rules

| Trigger | Canvas Update |
|---|---|
| Card status change | Update status node highlight; move task indicator |
| New subtask | Add subtask indicator on parent card |
| `/done` evidence | Add ✓ badge to subtask |
| Handoff message | Highlight edge between agents (pulse) |
| Escalation triggered | Highlight escalation node red (pulse) |
| Task `done` | Move task node to Archive cluster |

---

*Design complete. Ready for implementation (task-3).*