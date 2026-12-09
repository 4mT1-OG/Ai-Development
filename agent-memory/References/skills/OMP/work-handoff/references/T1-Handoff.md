---
title: T1 Handoff Template
date: 2026-12-05
status: active
owner: opencode
---

# T1 Handoff: <title>

- handoff_id:
- schema_version: work-handoff/v1
- created_at:
- sender: opencode
- receiver: <agent/session>
- orchestrator: opencode
- owner: <one owner> (solo mode: sender may equal orchestrator)
- status: pending

## Readiness gate (must pass before dispatch)
- [ ] objective bounded (one outcome)
- [ ] owner set
- [ ] inputs/context refs resolvable
- [ ] acceptance testable
- [ ] authority sufficient
- [ ] rollback/verify path known (or N/A for read-only)

## Objective
- 

## Scope / out of scope
- scope:
- out_of_scope:

## Inputs / context refs
- refs:
- context_version (timestamp/commit/hash, if inputs can change):

## Constraints
- read-only / no external side effects (unless stated)
- no secrets
- if refs changed since creation, revalidate or reissue handoff

## Deliverable / acceptance
- deliverable:
- acceptance:
- verification_commands (optional):
- required_artifacts (optional):
- pass_criteria (optional):

## Timeout / next step
- timeout_ms:
- next_step:

## Reporting rule
- Report back to OpenCode with findings + evidence (paths/commands/output), checked/not_checked, blockers, next step.
