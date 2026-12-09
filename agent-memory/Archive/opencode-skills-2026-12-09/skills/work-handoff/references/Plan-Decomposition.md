---
title: Plan Decomposition (multi-handoff)
date: 2026-12-05
status: active
owner: opencode
---

# Plan: <parent objective>

- plan_id:
- schema_version: work-handoff-plan/v1
- created_at:
- orchestrator:
- global_owner:
- status: pending

## Parent objective / success criteria
- objective:
- success_criteria:

## Global budget / guardrails
- max_handoffs:
- max_handoff_depth: 2
- max_retries_per_step: 2
- no_progress_rounds: 2
- deadline/timeout:
- approvals_required:
- stop/escalation rule: stop after 2 identical failures; escalate with evidence.

## Child handoffs
| handoff_id | owner | objective | depends_on | blocks | join_condition | status | evidence/ref |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  | pending |  |

## Dependencies / concurrency notes
- shared resources/locks:
- non-idempotent shared resources must be serialized or explicitly locked:
- cancel_on_parent_cancel: yes/no

## Verification / close
- [ ] all child acceptance met with evidence
- [ ] no unresolved unknowns/side effects
- [ ] operator confirmation (if required)