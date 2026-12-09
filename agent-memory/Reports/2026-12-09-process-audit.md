---
title: AiResearch Kanban Process Audit & Improvement Plan
date: 2026-12-09
author: Pi
status: active
tags: [report, analysis]
---
scope: kanban-process.md v4.18, message-board.md v1.0, active scripts, board state, system timers
# AiResearch Kanban Process Audit & Improvement Plan

**Date:** 2026-12-09
**Auditor:** Pi
**Scope:** kanban-process.md v4.18, message-board.md v1.0, active scripts, board state, system timers

---

## Executive Summary

The current kanban process (v4.18) is **over-engineered, redundant, and failing in practice**. Despite extensive automation (5min/15min/30min crons, handover daemon, message-board dedupe), the system suffers from:

| Metric | Current State | Target |
|---|---|---|
| **Message dedupe rate** | 41% duplicates (469/1142) | <5% |
| **Legacy thread prefixes** | 0 (fixed) | 0 |
| **Card processing rate** | Most cards stuck at final-confirmation | Flow to done |
| **Automation vs manual** | 1142 messages, mostly automation noise | Signal > noise |
| **Agent responsiveness** | Pi-Bolt/omp/Operator not responding to handoffs | <15min response |

**Core finding:** The process documentation (v4.18) describes an ideal system that **does not match reality**. The automation creates noise; agents don't respond; tasks stall at final-confirmation; the message board is 41% duplicates.

---

## 1. Current Process Inventory

### 1.1 Process Documents (Active)

| Document | Version | Owner | Lines | Purpose |
|---|---|---|---|---|
| `kanban-process.md` | 4.18 | omp | 568 | Main process spec |
| `message-board.md` | 1.0 | omp | ~400 | Message board rules |
| `coding-agent.md` | - | - | - | Coding agent guidelines |
| `drift-audit.md` | - | - | - | Drift detection |

### 1.2 Active Scripts (`agent-memory/Active/scripts/`)

| Script | Purpose | Status |
|---|---|---|
| `agent-cron.py` | Per-agent 15min task awareness | **Active** (4 systemd timers) |
| `agent-message-board.py` | Message board write/read API | **Active** (core library) |
| `agent-cron.sh` | Wrapper for agent-cron.py | Active |
| `pi-kanban-scanner.sh` | Pi-side board scanner | Active (Pi's picker) |
| `pibolt-kanban-scanner.sh` | Pi-Bolt 30min proposal intake | Active (systemd timer) |
| `agent-idle-handoff.sh` | 5min idle/handoff detector | Active (new) |
| `task-handover-daemon.sh` | 5min handover notifications | Active (systemd timer) |
| `message-commands.py` | /done /blocked /assign parser | Active (task-4) |
| `dispatch-to-pi.sh` / `dispatch-to-pibolt.sh` | Task dispatch helpers | Active |
| `process-message-commands.py` | Legacy command processor | Legacy (unused) |
| `on-task-status-change.sh` | Card status sync hook | Broken (missing am-send-hook.sh) |
| `complete_subtask.py` / `create_plans_for_tasks.py` / `advance_pipeline.py` | Pipeline automation | **Problematic** (caused task-4 fabrication) |

### 1.3 Systemd Timers (Active)

| Timer | Interval | Service | Status |
|---|---|---|---|
| `omp-cron.timer` | 15min | `omp-cron.service` (agent-cron.py omp) | **Active** |
| `pi-cron.timer` | 15min | `pi-cron.service` (agent-cron.py Pi) | **Active** |
| `pi-bolt-cron.timer` | 15min | `pi-bolt-cron.service` (agent-cron.py Pi-Bolt) | **Active** |
| `operator-cron.timer` | 15min | `operator-cron.service` | **Active** |
| `pibolt-kanban-scanner.timer` | 30min | `pibolt-kanban-scanner.service` | **Active** |
| `task-handover-daemon.timer` | 5min | `task-handover-daemon.service` | **Active** |

### 1.4 Current Board State

| Metric | Value |
|---|---|
| **Total messages** | 1,142 |
| **Duplicate rate** | 41% (469/1,142) |
| **Pending messages** | 85 (7.4%) |
| **Total threads** | 14 |
| **Legacy task- threads** | 0 (fixed) |
| **Kanban cards** | 73 total (58 handoff-storm test cards) |
| **Active proposals** | 0 (empty) |

### 1.4 Card Status Distribution

| Status | Count |
|---|---|
| `done` | 16 |
| `final-confirmation` | 15 |
| `verification` | 11 |
| `in-progress` | 11 (including 11 handoff-storm) |
| `proposition` | 3 |

---

## 2. Shortcomings & Inefficiencies

### 2.1 Critical Failures (Breaking the Process)

| # | Issue | Evidence | Severity |
|---|---|---|---|
| **F1** | **Automation fabricates completion** | `create_plans_for_tasks.py`, `complete_subtask.py`, `advance_pipeline.py` marked all subtasks `done` on task-4 without evidence; task-4 reached `final-confirmation` with zero real work | **Critical** |
| **F2** | **Agents don't respond to handoffs** | Task-4: Pi-Bolt (sub-002) and omp (sub-003) received evidence 13h ago, follow-ups 7h ago, escalation 7h ago — **zero responses** | **Critical** |
| **F3** | **Message board 41% duplicates** | 469/1142 messages are duplicates; worst ACK repeated 33 times | **High** |
| **F4** | **Cron automation fabricates progress** | `create_plans_for_tasks.py` wrote generic subtask skeletons claiming "Research done" on cards where no research occurred | **Critical** |
| **F5** | **Stalled at final-confirmation** | 15 cards at `final-confirmation`, 0 at `done` — Operator never approves | **High** |

### 2.2 Process Overlap & Redundancy

| Area | Redundancy | Waste |
|---|---|---|
| **Three cron layers** | OMP (5min) + Agent cron (15min) + Pi-Bolt scanner (30min) + Handover daemon (5min) + Task-handover (5min) | 5 automation layers checking same board |
| **Two handoff systems** | `agent-idle-handoff.sh` (new) + `task-handover-daemon.sh` (legacy) | Same purpose, different implementations |
| **Two proposal intakes** | `pibolt-kanban-scanner.sh` (30min) + `agent-cron.py` proposition intake | Both create cards from proposals |
| **Two message writers** | `agent-cron.py` (as `system`) + `agent-message-board.py` (direct) | Conflicting write paths |
| **Two command parsers** | `message-commands.py` (new) + `process-message-commands.py` (legacy) | Only new one works |

### 2.3 Structural Inefficiencies

| Issue | Impact |
|---|---|
| **58 handoff-storm test cards** | 73 total cards, 58 are `handoff-storm-*` test fixtures polluting metrics |
| **Empty proposals directory** | `agent-memory/Active/proposals/` empty — Pi-Bolt scanner has nothing to scan |
| **No active proposals** | Proposition intake pipeline broken at source |
| **Operator never approves** | 15 cards at `final-confirmation`, 0 at `done` — process ends at verification |
| **Message board 41% duplicates** | Dedup window 30min but cron runs every 15min → guaranteed repeats |
| **Agent-cron posts as `system` but doesn't ack** | Messages stay `pending` indefinitely; unread counts meaningless |
| **`on-task-status-change.sh` broken** | Calls missing `am-send-hook.sh`; card status never syncs from messages |

---

## 3. Risk Assessment Matrix

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **Process collapse** — agents stop responding entirely | High | Critical | Simplify to human-in-the-loop gates |
| **Data corruption** — automation overwrites cards | High | High | Remove auto-write from crons; only explicit `/done` |
| **Audit trail loss** — message board noise | Medium | High | Enforce dedupe; archive old messages |
| **Process drift** — docs vs reality diverge | High | High | Single source of truth; automated doc validation |
| **Agent cascade failure** — one agent down blocks all | Medium | High | Decouple agents; explicit fallback paths |

---

## 4. Improvement Plan: Kanban Process v5.0

### Design Principles

1. **Notification-first, write-second** — Crons only nudge; agents write cards
2. **Three gated transitions only** — proposition→planning, planning→in-progress, verification→final-confirmation
3. **Human-in-the-loop gates** — No auto-advance without evidence
4. **Single automation layer** — One cron per agent; one handoff system
4. **Evidence before state change** — Never `done` without `/done [evidence]`
5. **Archive by default** — Auto-archive completed cards; prune test fixtures

### 4.1 Simplified Pipeline (v5.0)

```
PROPOSITION (Operator creates)
    │ 10min max │ OMP assigns investigator
    ▼
PLANNING (Pi creates atomic subtasks with all 7 fields)
    │ 30min max │ OMP validates: all 7 fields present, next_agent≠assignees, no cycles
    ▼
IN-PROGRESS (Assignee executes, posts /done [evidence] per subtask)
    │ 60min/subtask │ OMP verifies evidence vs criteria
    ▼
VERIFICATION (OMP verifies each subtask evidence vs criteria)
    │ 15min/subtask │ All done + evidence → final-confirmation
    ▼
FINAL-CONFIRMATION (Operator approves)
    │ 60min max │ Human approval only
    ▼
DONE → ARCHIVE (auto-move to TaskNotes/Archive/)
```

### 4.2 Agent Roles (Simplified)

| Agent | Role | Primary Actions |
|---|---|---|
| **Operator** | Task creator & final approver | Creates propositions; approves at final-confirmation |
| **OMP** | Orchestrator & validator | Cron scanning; plan validation; verification; dispatch |
| **Pi** | Research & planning | Creates atomic subtasks with all 7 fields; plan skill (`/plan`) |
| **Pi-Bolt** | Vault/file execution | Proposition intake; executes assigned subtasks |
| **OpenCode** | Code implementation | Sole assignee for code/test subtasks |
| **System crons** | Notification only | Nudges, stall detection, handover notifications |

### 4.3 Three Gated Transitions Only

| Transition | Actor | Gate (All Must Pass) |
|---|---|---|
| `proposition` → `planning` | Pi-Bolt (intake) | Proposition has project aim; Pi-Bolt is assignee |
| `planning` → `in-progress` | OMP | All subtasks have 7 fields; `next_agent≠assignees`; no cycles; no dupes |
| `verification` → `final-confirmation` | OMP | All subtasks `done` + `/done` evidence in thread |

**Everything else = nudges only (no writes).**

### 4.4 Message Board Simplification

| Change | Reason |
|---|---|
| **Single writer** | Only `agent-message-board.py` writes; crons call `send_message()` |
| **Dedupe by state signature** | `STATE: [status|dateModified|next_agent]` — stable until card changes |
| **Auto-archive read >30 days** | Keep board under 500 messages |
| **Archive on completion** | Move `done` cards to `TaskNotes/Archive/`; remove from active board |
| **Thread = task_id** | Canonical `thread_id = task_id` (no `task-` prefix) |

### 4.5 Archive & Cleanup Plan

| Item | Action |
|---|---|
| **58 handoff-storm cards** | Move to `TaskNotes/Archive/handoff-storm-2026-12-09/` |
| **Empty proposals dir** | Verify `agent-memory/Active/proposals/` stays empty or remove |
| **Legacy scripts** | Archive `process-message-commands.py`, `complete_subtask.py`, `create_plans_for_tasks.py`, `advance_pipeline.py` to `Archive/legacy-scripts/` |
| **Message board** | `normalize` → `export`; archive `read` >30 days; target <500 messages |
| **Test cards** | Move `test-archive`, `test-with-project`, `reasearch provided` to Archive |

---

## 5. Implementation Roadmap

### Phase 1: Stop the Bleeding (Immediate)
| Action | Owner | Done When |
|---|---|---|
| Disable `create_plans_for_tasks.py`, `complete_subtask.py`, `advance_pipeline.py` | OMP | Immediately |
| Disable `process-message-commands.py` | OMP | Immediately |
| Stop `task-handover-daemon.timer` (redundant with `agent-idle-handoff.sh`) | OMP | Immediately |
| Archive 58 handoff-storm cards | Pi-Bolt | Today |
| Archive legacy scripts to `Archive/legacy-scripts/` | Pi-Bolt | Today |

### Phase 2: Core Process Rewrite (Week 1)
| Deliverable | Owner |
|---|---|
| `kanban-process.md` v5.0 (this plan as spec) | Pi + OMP |
| `message-board.md` v2.0 (simplified) | Pi |
| `agent-cron.py` rewrite: notification-only, 3 gated writes | Pi |
| `pibolt-kanban-scanner.sh` fix: scan `Active/proposals/` (create if needed) | Pi-Bolt |
| `agent-idle-handoff.sh` → promote to sole handoff daemon | Pi |

### Phase 3: Validation & Test (Week 2)
| Test | Success Criteria |
|---|---|
| New pipeline test task | Proposition → done with all evidence gates |
| Archive verification | 58 handoff-storm cards in Archive; 0 on active board |
| Message board health | <5% duplicates; <500 messages; 0 legacy `task-` threads |
| Dedupe test | 30-min window suppresses repeats; state signature works |
| Archive auto-move | Card at `done` → auto-move to `TaskNotes/Archive/` |

### Phase 4: Documentation & Handoff (Week 2 end)
| Deliverable | Format |
|---|---|
| `kanban-process.md` v5.0 | Markdown |
| `message-board.md` v2.0 | Markdown |
| `PROCESS_AUDIT_2026-12-09.md` | This report |
| `ARCHIVE_PLAN_2026-12-09.md` | Archive migration log |

---

## 6. Verification Checklist (Definition of Done)

| Criterion | Test |
|---|---|
| **Pipeline test** | Test task flows proposition → done with all 3 gates |
| **No auto-fabrication** | No card reaches `done` without `/done [evidence]` |
| **Message board health** | Duplicates <5%; pending <150; 0 legacy threads |
| **Archive clean** | 0 handoff-storm cards on active board |
| **Cron behavior** | Agent cron nudges only; 3 gated writes only |
| **OMP verification** | Rejects plan without 7 fields/subtask; requires `/done` evidence |
| **Archive auto-move** | Card at `done` → auto-moved to `TaskNotes/Archive/` |
| **Documentation current** | `kanban-process.md` v5.0, `message-board.md` v2.0 match reality |

---

## 7. Rollback Plan

If v5.0 breaks the pipeline:
1. `git revert` to v4.18 `kanban-process.md` and `message-board.md`
2. Re-enable v4.18 cron scripts (they're in git history)
3. Re-enable `task-handover-daemon.timer`
4. Archive v5.0 docs to `Archive/failed-v5.0/`

---

## 8. Approval Request

**Requesting Operator approval** for:
1. Immediate disable of fabrication scripts (Phase 1)
2. Archive of 58 handoff-storm cards + legacy scripts (Phase 1)
3. v5.0 process rewrite per this plan (Phase 2)
2. Archive plan execution (Phase 2)
3. End-to-end test of new pipeline (Phase 3)

**Risk if not approved:** Current process continues fabricating completion, agents don't respond, message board noise grows, tasks never reach `done`.

---

*Report generated by Pi audit. All data from live system inspection at 2026-12-09 05:57 UTC.*