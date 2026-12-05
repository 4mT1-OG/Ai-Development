---
title: T2 Handoff Template
date: 2026-12-05
status: active
owner: opencode
---

# T2 Handoff: <title>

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
- [ ] acceptance testable (commands/artifacts/pass criteria where possible)
- [ ] authority sufficient
- [ ] rollback/verify path known
- [ ] approvals identified for risky actions

## Objective / why
- 

## Scope
- 

## Out of scope
- 

## Inputs / context refs
- refs:
- context_version (timestamp/commit/hash):

## Constraints / authority
- no secrets in notes/logs
- no `sudo` unless explicitly approved
- preserve unfamiliar changes
- destructive/irreversible actions require approval (`Action | Why | Risk/rollback | Approve? yes/no`)
- if refs changed since creation, revalidate or reissue handoff
- source of truth on conflict: task record > referenced artifact/path > chat

## Allowed tools / forbidden actions
- allowed_tools:
- forbidden_actions:

## Deliverable
- 

## Acceptance
- 
- verification_commands (optional):
- required_artifacts (optional):
- pass_criteria (optional):

## Success evidence
- paths/commands/output/diff:

## Checkpoint / safe recovery point
- 

## Retry / loop guard
- max_retries_per_step: 2
- no_progress_rounds: 2
- same_signature = same action+target+error/result
- stop after 2 identical failures; change method or escalate

## Timeout / fallback / escalation
- timeout_ms/deadline:
- fallback:
- escalation: report to orchestrator with evidence + next safe step

## Approvals required
- 

## Privacy / dedupe / idempotency
- privacy: no secrets/credentials
- dedupe_key:
- idempotent: yes/no

## Reporting rule (required)
- Executor reports directly to OpenCode (orchestrator) via Agent Manager message/task update.
- Return: status, what changed/found, evidence, checked/not_checked, side effects, unknowns/blockers, next_step, next_owner, safe_recovery_point.
- OpenCode verifies before marking completed.
