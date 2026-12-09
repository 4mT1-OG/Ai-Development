# Work Handoff Protocol (reference)

Full contract for T2 / disputed / high-risk handoffs. The operational skill is `../SKILL.md`.

## Status
- **Canonical:** `pending, in_progress, blocked, needs_review, completed, cancelled, failed, unknown`
- **Optional extended (only if tracked):** `created, accepted, accept_with_conditions, clarify, reject_invalid, reject_stale, reject_capability, reject_authority, reject_capacity, escalate, returned, transfer_failed`
- Acceptance responses: `accept | accept_with_conditions | clarify | reject_invalid | reject_stale | reject_capability | reject_authority | reject_capacity | escalate`. No silent acceptance. Invalidates on material change (scope/artifact/receiver/deadline/permission/approval/sensitive data/policy).

## T2 contract fields (all required unless marked optional)
`handoff_id, schema_version, parent_run_id, task_id, created_at, sender, receiver, orchestrator, owner, objective, why, scope, out_of_scope, inputs, context_refs, context_version, constraints, authority, allowed_tools, forbidden_actions, deliverable, acceptance, success_evidence, status, next_step, open_questions, assumptions, risks, approvals_required, retry_policy, loop_guard, checkpoint, safe_recovery_point, timeout_ms, deadline, fallback, escalation, notification, privacy, history_strategy, dedupe_key, idempotent`.

Unknowns = `unknown`/`not_provided` (never inferred). Missing/stale/contradictory/unverifiable required info => clarify/reject/escalate.
Readiness gate before dispatch: objective bounded, owner set, inputs resolvable, acceptance testable, authority sufficient, rollback/verify path known.
Context freshness: include `context_version` (timestamp/commit/hash) when inputs can change; if refs changed since creation, revalidate or reissue. Source-of-truth on conflict: task record > referenced artifact/path > chat.
Promote to T2 when any side effect, shared-state mutation, uncertain idempotency, or risky/irreversible action exists.

## Retry taxonomy
- Retry only when: correctable + no prior side effect (or verified) + safe + within budget + changed condition.
- **No retry:** non-idempotent (`max_retries=0`), terminal/policy denial, unknown outcome (verify first), same signature after fix.
- Transient (5xx/timeout/reset): limited + backoff + idempotency key + verify no prior changes. Rate limit: wait/backoff/reschedule.
- Correctable invocation: exact correction only. Missing evidence: fetch/ask. Stale plan: re-read state/replan.
- Partial side effect: verify, compensate, resume, or escalate. Unknown: authoritative readback; record `unknown`.

## Loop detection & stop
- **Same signature** = same action + same target + same error/result. **Progress** = new artifact/evidence/state change or resolved acceptance item.
- Detect: exact repetition, same call+error, semantic churn, stagnation, A→B→A oscillation, ping-pong, handoff bounce, retry loop, format retry, planner loop, scope drift, silent partial success, unknown outcome, conflicting requirements, permission loop.
- Budgets: `max_turns, max_tool_calls, max_retries_per_step, max_handoffs, max_handoff_depth, max_token_budget, max_time_budget, max_cost_budget, timeout_ms, deadline`.
- **Hard stop:** two identical failures; same signature after fix; no progress K rounds; budget/timeout/deadline; terminal/policy denial; unknown unverifiable; conflict/missing authority; irreversible without approval.

## Escalation ladder
1. Inform (factual repetition).
2. Constrain (remove repeated action; require different method).
3. Reflect + replan once (list hypotheses NOT tried).
4. Fork from last good checkpoint (different strategy/tool/receiver/model; re-read state; re-check budgets).
5. Escalate/stop gracefully (partial result, evidence, ledger, safe recovery, human handoff).
6. Hard budget backstop + durable parking.

## Round ledger (append)
`Round i | trigger=... | action=... | result=new_signature|same_signature|green|partial|unknown | evidence=... | progress=before->after`

## Escalation packet (minimum)
Original goal (verbatim); current state (completed/in_progress/blocked/unverified separated); side effects + pending/partial; why stopped (trigger+evidence); round ledger ref; tried/not tried/hypotheses ruled out; preserved inputs/tool results; what is needed (specific); resume instructions (checkpoint+safe recovery); safe_to_retry yes/no + why; owner.

## Roles (strict)
- **Orchestrator:** clarify outcome (10–20% clear), package contract, one owner, atomic transfer, enforce budgets/loop rules, verify evidence, replan (first step 90%, <=30% ahead, 10 back/10 forward), track, escalate. No silent scope/owner/permission change. Solo mode: sender may equal orchestrator; owner must still be named.
- **Colleague:** validate; explicit accept/reject; stay in scope; allowed tools only; preserve inputs/results; verify before retry; stop after two identical; structured result + safe recovery. No hidden retry/scope expansion.
- **Reviewer:** independent PASS/FAIL/REVIEW on real artifacts; no self-comparison/modify-to-pass.
- **Human:** control/approve/cancel/resolve conflicts.
- **Runtime:** enforce schema, least privilege, caps, retry rules, no non-idempotent retry, loop detection, atomic ownership, checkpoints, audit.

## Multi-handoff plans
For large work use a plan record: parent objective, child handoff IDs, depends_on/blocks, join condition, global budget/owner, shared-resource locks. Keep child handoffs small (one owner each).

## Record locations (default)
- **T1:** ACTIVE-TASKS tracking row (+ handoff message).
- **T2:** `agent-memory/Active/tasks/<handoff_id>.md` or task note + ACTIVE-TASKS tracking row.
- Never store secrets. Prefer paths/IDs over transcript dumps.