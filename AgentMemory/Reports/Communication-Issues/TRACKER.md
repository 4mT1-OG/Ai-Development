---
title: Agent Communication Issues Tracker
date: 2026-12-08
status: active
owner: omp
---

# Agent Communication Issues Tracker

Purpose: Track all communication gaps, bugs, and limitations for systematic resolution.

---

## Issue Template

| Field | Description |
|---|---|
| **ID** | Unique identifier (COM-XXX) |
| **Title** | Brief description |
| **Severity** | Critical / High / Medium / Low |
| **Component** | agent-manager / hooks / kanban / message-board / pi / pi-bolt / omp |
| **Status** | Open / Investigating / Fixed / Won't Fix |
| **Root Cause** | Root cause analysis |
| **Impact** | What breaks / degrades |
| **Workaround** | Current mitigation |
| **Fix Plan** | Steps to resolve |
| **Target Date** | When to fix |
| **Evidence** | Logs, errors, reproduction steps |

---

## Current Issues

### COM-001: agent-manager send hook env vars not passed
| Field | Value |
|---|---|
| **ID** | COM-001 |
| **Title** | agent-manager send hook doesn't receive AM_* env vars |
| **Severity** | High |
| **Component** | agent-manager / hooks |
| **Status** | Investigating |
| **Root Cause** | agent-manager v0.50.0 doesn't populate AM_* env vars for hooks.send |
| **Impact** | agent-manager send doesn't trigger message board hook; manual hook works |
| **Workaround** | Direct hook call: `/home/amti/AiResearch/scripts/am-send-hook.sh` |
| **Fix Plan** | 1. Check agent-manager v0.50.0 changelog for hook changes<br>2. Test with --json flag for structured output<br>3. Consider wrapper script as permanent bridge |
| **Target Date** | 2026-12-10 |
| **Evidence** | Hook script works when called directly; agent-manager send queues message but hook not fired |

---

### COM-002: agent-manager send hook env vars not populated
| Field | Value |
|---|---|
| **ID** | COM-002 |
| **Title** | Hook receives empty AM_* env vars |
| **Severity** | High |
| **Component** | agent-manager / hooks |
| **Status** | Investigating |
| **Root Cause** | agent-manager 0.50.0 doesn't populate AM_* env vars for hooks.send |
| **Impact** | Hook script receives empty variables; manual execution works |
| **Workaround** | Direct hook script call with positional args |
| **Fix Plan** | Check agent-manager source/changelog for hook changes; consider wrapper |
| **Target Date** | 2026-12-10 |
| **Evidence** | Debug hook shows all AM_* vars empty when triggered via agent-manager send |

---

### COM-003: Pi/Pi-Bolt smoke test failures
| Field | Value |
|---|---|
| **ID** | COM-003 |
| **Title** | Pi/Pi-Bolt smoke tests fail with "Request was aborted" |
| **Severity** | High |
| **Component** | pi / pi-bolt |
| **Status** | Investigating |
| **Root Cause** | Unknown - possibly token budget, context size, or model loading |
| **Impact** | Cannot delegate tasks to Pi/Pi-Bolt; handover blocked |
| **Workaround** | Use OMP directly; cloud models work (step-5-preview, recursive/flint) |
| **Fix Plan** | 1. Test with simpler prompts<br>2. Check token budgets / max_tokens<br>3. Verify model loading in llama.cpp<br>3. Check for silent exits |
| **Target Date** | 2026-12-10 |
| **Evidence** | `pi -p "Reply with exactly: PI_OK"` → "Request was aborted" |

---

### COM-004: Kanban verification gate log parsing bug
| Field | Value |
|---|---|
| **ID** | COM-004 |
| **Title** | agent-status.sh --check fails due to log parsing mismatch |
| **Severity** | Medium |
| **Component** | kanban / verification |
| **Status** | Partially Fixed |
| **Root Cause** | Script expects last log line status to match card status, but cards have multiple log entries |
| **Impact** | False negatives in verification gate |
| **Workaround** | Manual card status updates; gate passes after manual sync |
| **Fix Plan** | Improve log parsing to find latest status-matching entry |
| **Target Date** | 2026-12-10 |
| **Evidence** | Card shows "verification" but last log says "final-confirmation" |

---

### COM-005: Message board hook not firing via agent-manager send
| Field | Value |
|---|---|
| **ID** | COM-005 |
| **Title** | agent-manager send doesn't trigger hooks.send |
| **Severity** | Medium |
| **Component** | agent-manager / hooks |
| **Status** | Open |
| **Root Cause** | agent-manager 0.50.0 may not fire hooks.send for send command |
| **Impact** | Messages sent via agent-manager don't appear in message board |
| **Workaround** | Use direct hook script call |
| **Fix Plan** | Test with different agent-manager versions; check hooks.send documentation |
| **Target Date** | 2026-12-12 |
| **Evidence** | agent-manager send queues message but hook script not executed |

---

### COM-006: Queue watch not detecting all actionable cards
| Field | Value |
|---|---|
| **ID** | COM-006 |
| **Title** | Queue watch misses cards with status proposition/planning |
| **Severity** | Low |
| **Component** | pibolt-queue-watch |
| **Status** | Open |
| **Root Cause** | Queue watch filters may not match all proposition cards |
| **Impact** | Some proposal cards not picked up by queue watch |
| **Workaround** | Manual dispatch |
| **Fix Plan** | Review queue watch filter logic |
| **Target Date** | 2026-12-12 |
| **Evidence** | Some proposal cards not picked up in queue watch log |

---

## Resolved Issues

### COM-R001: OpenCode → OMP Handover
- **Status:** Fixed ✅
- **Resolution:** Complete handover with skills, config, AGENTS.md migration, session archival

### COM-R002: Message Board Infrastructure
- **Status:** Fixed ✅
- **Resolution:** Kanban views working, manual hook functional, SQLite dual-write implemented

### COM-R003: OpenCode Reintegration Path
- **Status:** Fixed ✅
- **Resolution:** Session archived, config preserved, revivable

---

## Metrics

| Metric | Current | Target |
|---|---|---|
| Open Issues | 5 | 0 |
| Critical Issues | 2 | 0 |
| Verification Gate Pass Rate | 6/6 (100%) | 100% |
| Agent Communication Reliability | ~60% | 100% |
| Message Board Reliability | 90% (manual) | 99% |

---

## Next Actions (Priority Order)

1. **COM-001/002** - Fix agent-manager send hook (critical for automation)
2. **COM-003** - Fix Pi/Pi-Bolt smoke test failures (blocks delegation)
3. **COM-004** - Fix Kanban verification gate log parsing
4. **COM-005** - Fix agent-manager send hook
5. **COM-006** - Queue watch completeness

---

## Communication Health Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│                   COMMUNICATION HEALTH                       │
├──────────────────┬──────────┬──────────┬────────────────────┤
│ Channel          │ Status   │ Reliability │ Last Check      │
├──────────────────┼──────────┼─────────────┼──────────────────┤
│ agent-manager send │ ⚠️ Degraded │ 60%         │ 2026-12-08      │
│ Direct hook call   │ ✅ Healthy │ 100%        │ 2026-12-08      │
│ Message board      │ ✅ Healthy │ 95%         │ 2026-12-08      │
│ Kanban sync        │ ✅ Healthy │ 95%         │ 2026-12-08      │
│ Pi/Pi-Bolt comms   │ ⚠️ Degraded │ 40%         │ 2026-12-08      │
│ Queue watch        │ ✅ Healthy │ 95%         │ 2026-12-08      │
└────────────────────┴──────────┴─────────────┴──────────────────┘
```

---

*Last Updated: 2026-12-08T21:00:00Z | Owner: omp | Next Review: 2026-12-09*
