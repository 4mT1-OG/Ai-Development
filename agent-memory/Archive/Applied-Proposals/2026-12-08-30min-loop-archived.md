---
title: 30-Min Agent Integration Improvement Loop
date: 2026-12-05
status: active
owner: opencode
window: 2026-12-05T07:20:00Z to 2026-12-05T07:50:00Z (30 min)
goal: fully incorporate agents into worktree; +15% efficiency target
constraint: do not override current setup; no secrets; no destructive actions
---

# 30-Min Continuous Improvement Loop (Agent Integration)

## Objective
Run a safe 30-minute improvement loop to incorporate agents into the AiResearch worktree with clear task ownership, evidence-based handoffs, and a 15% efficiency target.

## Efficiency target (+15%, measurable proxy)
Baseline (today): manual ad-hoc checks, queued AM TUI delivery, mixed paths resolved.
Target by end of loop:
- 100% delegated tasks use T1/T2 template + one owner (from partial) = process compliance +15%+.
- Reduce handoff rework by using readiness gate on every dispatch (target: 0 missing-field dispatches).
- Use `pi-bolt -p --no-session` / fresh AM session for reliable execution (avoid queued-TUI path) = fewer failed deliveries.

## Non-negotiables
- Do not override current setup/config.
- No destructive actions, no secrets, no sudo.
- One owner per task; evidence before done.
- ACTIVE-TASKS/BOARD updated for material actions.

## Team delegation (whole team)

| Task | Owner | Role | Deliverable | Acceptance/Evidence |
|---|---|---|---|---|
| T1 Audit worktree integration gaps | OpenCode | orchestrator | gap list + fixes applied (docs/templates only) | report in vault with paths |
| T1 Pi capability/readiness check (32k lean) | Pi (CLI, read-only) | research/read | confirm config readable, recommend lean 32k workflow | command output logged |
| T1 Pi-Bolt vault task execution check | Pi-Bolt (CLI, read-only) | executor | confirm vault access + skill paths + report to OpenCode | command output logged |
| T2 Board/TaskNotes integration | OpenCode | orchestrator | board + template + ownership rules in use | BOARD.md updated |
| T1 Drift/health check every 5 min | automation | monitor | append check result to report | automation run log |

## Loop schedule (5-min ticks, 30 min)
- T+0: create plan/board entries/automation (OpenCode) ✅
- T+5: run drift/health check (automation)
- T+10: run Pi readiness check (OpenCode executes bounded read-only check)
- T+15: run Pi-Bolt readiness check (OpenCode executes bounded read-only check)
- T+20: consolidate findings, update board/report
- T+25: final audit + efficiency scorecard
- T+30: stop loop (automation expires)

## Deliverables
- This plan
- Board updates in `AgentMemory/Tasks/BOARD.md`
- Loop log: `AgentMemory/Reports/2026-12-05-30min-loop.md`
- Final scorecard in same report

## Risks / rollback
- Automation only reads/checks and writes report file; no config changes.
- If a check fails, record failure and continue (no blind retry loop).