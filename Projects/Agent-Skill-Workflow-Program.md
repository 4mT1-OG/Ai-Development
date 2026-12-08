---
title: Agent Skill & Workflow Program
date: 2026-12-05
status: planning
owner: omp
orchestrator: omp
notes: "2026-12-08: OMP is orchestrator; OpenCode is execution/review sub-agent only."
related:
  - "[[../AgentMemory/Inbox/Agent-Proposals/work-handoff-set-v2-proposal]]"
  - "[[../AgentMemory/Inbox/Agent-Proposals/2026-12-05-skill-vault-audit-integration-plan]]"
  - "[[../AgentMemory/Inbox/Agent-Proposals/2026-12-05-skill-registry]]"
  - "[[../AgentMemory/Reports/2026-12-05-setup-audit]]"
dateModified: 2026-12-05T16:45:26.386+00:00
priority: high
tags:
  - agent-loop
  - task
id: 966aeef2-bf5e-4eeb-8349-32201641543a
"":
blockedBy:
  - uid: "[[Be direct and clear]]"
    reltype: FINISHTOSTART
tasknotes_manual_order: tnbceiririri
---

Audit by Orchestration Attribute
Attribute	Rating	Evidence in work-handoff	Gaps / Risks
Clear goals & success criteria	Strong	Requires objective, deliverable, acceptance, success_evidence; T2 adds why; result must report evidence/checked vs not checked.	Acceptance is free-form text; no machine-verifiable schema or test command field.
Task decomposition	Partial	Enforces “one bounded objective” and scope/out_of_scope; budgets include max_handoff_depth.	No guidance for decomposing a large goal into multiple handoffs, mapping dependencies, or defining parent/child plan structure (beyond parent_run_id in T2).
Explicit roles & ownership	Strong	sender/receiver/orchestrator/owner; “One owner at a time”; atomic transfer (offered → accepted/rejected → owner_changed); no silent acceptance/scope/ownership drift; role duties defined.	Small ambiguity in solo/small setups where sender=orchestrator (acceptable, but could be stated explicitly).
Structured handoffs & interfaces	Strong	Versioned contract (work-handoff/v1), required fields, T0/T1/T2 tiers, templates for handoff and result, canonical status taxonomy, explicit acceptance responses.	T1 omits some T2 fields (context_version, dedupe/idempotency, checkpoint) by design; borderline cases may be under-specified if mis-tiered.
Shared context & state	Adequate	Requires inputs/context_refs; T2 adds context_version; protocol rejects stale/missing/contradictory required info; requires re-reading state before risky retry; records in ACTIVE-TASKS.md and AgentMemory/Tasks/<id>.md.	No explicit “source of truth” rule for conflicting refs; no artifact registry/checksum/version freshness mechanism; T0/T1 can pass stale refs with less guardrail.
Control flow & scheduling	Adequate	Agent Manager mapping (task, send_session, wait_for_session, read_session); “one agent per workstream”; timeouts/budgets; max handoff depth/retries/no-progress rounds.	No explicit DAG/parallel-join model, priority/queueing, cancellation propagation, or global orchestrator run budget across related handoffs.
Observability & traceability	Strong	ACTIVE-TASKS tracking row, T2 task record, round ledger, escalation packet, message_status/read_session verification, result must include side effects/partial work/unknowns/safe recovery point.	Ledger format is manual/Markdown; no required structured IDs for artifacts/commands, which limits automated auditing.
Verification & quality gates	Strong	“Evidence over claims”; completed only when acceptance met with evidence; risky changes require independent verification owner (not producer alone); reviewer role gives PASS/FAIL/REVIEW on real artifacts.	No standard verification checklist by task type (code/test/docs/data mutation); “evidence” quality can vary unless acceptance is concrete.
Robust error handling & recovery	Strong	Retry taxonomy, backoff/idempotency for transient errors, verify-before-retry for unknown outcomes, no blind retry for non-idempotent work, same-signature stop rule, partial-side-effect handling, checkpoint/safe recovery point, fallback/escalation.	Depends on disciplined agent behavior; runtime enforcement is described as a role but not guaranteed by this skill alone.
Governance, safety & human escalation	Strong	T2 approvals (`Action	Why
High-Priority Recommendations
Add a decomposition/coordination template for multi-handoff work.
Include: parent objective, child handoff IDs, dependencies (blocks/blocked_by), join condition, and global budget/owner.

Make context freshness explicit.
Require context_version (or commit/hash/timestamp) for T1 when inputs can change; add a rule: “if ref changed since handoff creation, revalidate or reissue handoff.”

Strengthen acceptance into verifiable checks.
Add optional fields: verification_commands, required_artifacts, expected_schema, pass_criteria. This makes orchestrator/reviewer checks less subjective.

Define concurrency/conflict rules beyond files.
Cover shared docs, external systems, deploy targets, and message channels; require a lock/resource owner or serialized execution for non-idempotent shared resources.

Add a compact “handoff readiness” gate.
Before dispatch: objective bounded, owner set, inputs resolvable, acceptance testable, authority sufficient, rollback/verify path known. Reject/escalate if any fail.

Bottom Line
work-handoff aligns well with successful agent orchestration: it is strongest where orchestration usually fails—ownership, handoff clarity, verification, and safe recovery. To make it excellent for larger multi-agent runs, add first-class support for plan decomposition, dependency tracking, and machine-checkable acceptance.# Agent Skill & Workflow Program (Continuous)

## Mission
Continuously identify, implement, and validate the skills/tools/workflows agents need so delegated work is completed to a high standard with safe, efficient, durable operation.

## Success criteria
- [ ] Every delegated task has a clear contract (owner, scope, acceptance, evidence, next step).
- [ ] Agents receive tasks matched to their role and available skills/tools.
- [ ] Handoffs are explicit (no silent scope/ownership drift); progress is visible in task records.
- [ ] Completed work is **validated and tested** before operator confirmation.
- [ ] Failures are handled safely (no blind retry; stop after 2 identical failures; unknown != success).
- [ ] Skills are auditable (registry + vault copies) and changes are reversible/traceable.
- [ ] Efficiency/longevity/safety are treated as primary goals, not afterthoughts.

## Agent roles (current)

**Policy (2026-12-05):** Pi and Pi-Bolt may use cloud or local models as needed; local-model integration alternatives will be explored. Model choice does not change remit. **Only 1 responsible party for task completion per task.**
**Operator involvement (2026-12-05):** Operator participates in **planning** and **final confirmation** only. Agents complete all other stages end-to-end with evidence.
| Agent | Role | Default scope | Guardrails |
|---|---|---|---|
| OMP | Orchestrator / reviewer / integrator | plan, delegate, verify, integrate, report | evidence over claims; approvals for risky actions; no sudo without approval |
| OpenCode | Execution / review sub-agent (not orchestrator) | execute or verify only tasks explicitly assigned by OMP/Operator | no dispatch/prioritise/reassign/start jobs; update only assigned card; evidence required |
| Pi (main) | Read/research | read/search/analyze, propose | read-only by default; no hidden writes |
| Pi-Bolt | Vault executor | implement vault/file changes per handoff; report directly to OMP | proposals by default; canonical only with explicit approval; evidence required |
| Operator (human) | Authority | approve risky/canonical decisions; final confirmation | control/approve/cancel |
| Agent Manager | Control plane | sessions, tasks, send/wait/read, reservations | not source of truth; use for coordination |
| Hermes | Isolated (excluded for now) | none in this workflow | do not integrate/migrate skills now |

## Operating workflow (work-handoff v2)

**Agreed flow:**
1. **Pi-Bolt (30-min queue loop):** checks proposals/tasks every 30 min, brings actionable items to Kanban.
2. **Owner assigned/actionable:** Pi-Bolt reaches out to **Pi** and **OMP** in parallel with the same task context.
3. **Pi (planning + research):** uses `pi-goal-x` / `need → goal` to clarify, brainstorm 2 solutions, and deliver consolidated draft/proposal with evidence (no canonical changes without approval).
4. **OMP (validate/confirm + delegate):** validates Pi plan, confirms, splits into tasks, assigns one owner each, dispatches.
5. **Pi-Bolt / assigned agents (execute):** complete tasks via reasoning loop; update cards/logs with evidence.
6. **OMP (verify):** verifies evidence/completion; prepares final confirmation. (OpenCode may be assigned as verifier sub-agent.)
7. **Operator:** final confirmation only (approve/reject).

**Enforcement (non-negotiable): one owner per task/handoff.**
- Every task/handoff names exactly one `owner` before dispatch.
- Only the owner executes; others advise/review.
- Ownership transfer is explicit (recorded status/owner change), never silent.
- If two agents might touch same files, reserve/serialize (`reserve_files` or one-at-a-time) and keep one owner.
- OMP verifies; "done" requires evidence.
1. **Intake**: capture request as T0/T1/T2 with acceptance criteria.
2. **Plan**: smallest safe step; identify owner, dependencies, risks, rollback.
3. **Skill check**: confirm agent has required skill/tool; if missing, create “skill gap” item.
4. **Delegate**: send explicit handoff (Agent Manager send/wait) + record.
5. **Execute**: owner performs only in-scope work; reports evidence/progress/blockers.
6. **Validate**: orchestrator tests/verifies against acceptance (commands, file reads, diffs, smoke tests).
7. **Record**: update ACTIVE-TASKS / T2 task note; log outcome + follow-up.
8. **Close**: only after validation passes; operator confirms canonical/risky decisions.

## Live task board
- **Kanban (default view):** `/home/amti/AiResearch/TaskNotes/Views/kanban-default.base` (TaskNotes). Task files: `TaskNotes/Tasks/*.md` (tag `task`, status-driven).
- Legacy/compact board: `AgentMemory/Tasks/BOARD.md` (do not use as primary).
- Audit log: `/home/amti/ACTIVE-TASKS.md` (append-only evidence trail).
- T2 detail records: `AgentMemory/Tasks/<handoff_id>.md`.
- Rule: when delegating, orchestrator stays available for review/unblock/next delegation; update board status with evidence.

## Progress tracking (required)
Every active task card carries two things, updated in place — **no new notes**:
- `progress:` frontmatter: one line, latest state (shown on the Kanban card).
- `## Progress` in the body: append-only log, one line per event:
  `- <ISO> | <agent> | <status> | <what> | next: <agent/action>`

Update at **start**, at **every status change**, and at **end**. The last log line's status must equal the card's `status`.
Enforcement: `AgentMemory/Reports/agent-status.sh --check` lists active cards missing `progress`, missing a log, or whose last log line does not match the current status. A card cannot pass `verification` while the check fails.

## Validation gate (before “done”)
- **Never mark `done` until fully delivered**: every acceptance item must exist and be verified. Partial delivery stays `in-progress` or `verification`.
- Evidence attached (paths/commands/output/diff).
- Checked vs not-checked stated.
- Tests/smoke checks run where applicable.
- No unresolved unknowns for critical claims.
- Rollback/backup noted for risky changes.

## Completion gate (after task, before close) — anti-flood
- [ ] **Fully delivered**: each acceptance item exists and has evidence; otherwise not `done`.
- [ ] Artifact in correct folder (vault format); no note in wrong area.
- [ ] No duplicate created; update the existing note instead of adding a new one.
- [ ] **Overlap check:** compare against existing notes/scripts/drafts; keep **one canonical entry** per fact/process. If an overlap exists, merge into the canonical note and remove the duplicate (destructive → operator approval).
- [ ] Scratch/temp moved to `AgentMemory/Archive/` or removed only with approval.
- [ ] ACTIVE-TASKS: one-line entry only. BOARD updated. No extra report unless required.
- [ ] If misplaced/flood found: create **one** proposal in `AgentMemory/Inbox/Agent-Proposals/` (batch items), not many notes.

## Document review & extraction (required)
When reviewing a document (any completed-task artifact):
1. **Identify the creator:** find the agent responsible for the document (task card `owner`/`assignees`, handoff record, git author, or document frontmatter).
2. **Discuss takeaways:** with that agent — or from their handoff/completion evidence if unavailable — confirm the most important takeaways from the completed task; record creator + takeaways in the review.
3. **Initiate extraction:** once context is identified, extract the takeaways (≤5-bullet "what matters" into the owning Reference/project note) and apply storage tiers. Do not leave takeaways buried in the reviewed document.
4. **Overlap check:** before extracting, search for an existing note that already covers the same context; extend that canonical note instead of creating a second entry.

## Reasoning loop (draft polish, required)
Use for non-trivial deliverables (plans/proposals/docs). One owner per pass; same draft (no flood).
1. **OMP (frame):** define objective/acceptance/risks; delegate.
2. **Pi-Bolt (big things):** build draft covering key items + evidence.
3. **OMP (test/review):** test claims, find gaps, give concrete fixes (max 5). (OpenCode may assist if assigned.)
4. **Pi-Bolt (completion + polish):** fill gaps, make acceptance pass-ready, polish for presentation (no new scope).
5. **OMP (confirm):** query task completeness, verify evidence, confirm plan completion; only then present/mark done. If not complete -> one blocker + return to step 4.

Rules: max 3 revision loops per agent; no scope creep; evidence before done.

## Status definitions (Kanban)
- `proposition` = intake idea/proposal.
- `planning` = Pi/OMP shaping plan, options, evidence.
- `in-progress` = being executed by assigned owner. **Blocked is not a status**: keep `status: in-progress`, set `blocked_reason`, and leave `next_agent` as the unblock owner. Never create a `blocked` column/status.
- `verification` = evidence/acceptance verification in progress.
- `final-confirmation` = awaiting Operator approve/reject.
- `done` = verified/confirmed complete.

## Queue cadence (Pi-Bolt)
- Always active loop.
- 30 min when projects/tasks available.
- If no actionable projects/tasks: back off to 1 hour, then 2 hours.
- On new actionable item: return to 30 min.
- If a task is in `tasks`/`in-progress` (or actionable), Pi-Bolt identifies it on watch; OMP delegates/assigns owner if unclear. No unowned in-progress tasks.

## Continuous audit (controlled, Solution B)
- **Per completion:** OMP runs Completion gate (owner: OMP; may assign OpenCode to verify).
- **Batched cleanup:** Pi-Bolt runs read-only vault hygiene scan on schedule/milestone (owner: Pi-Bolt) -> one report in `AgentMemory/Reports/`.
- **Review/integrate:** OMP verifies; Operator approves destructive merges/deletes/moves of canonical content.
- **No auto-flood:** no agent creates new notes per task beyond required record + optional single proposal.

## Proposal workflow (required)
- Agent creates proposal in `AgentMemory/Inbox/Agent-Proposals/` with: problem, 2 options, recommendation, risk/rollback, **ask/decision needed**, owner, due-for-ack time.
- **Pi-Bolt (queue owner):** every 30 min checks `Inbox/Agent-Proposals/` and brings proposals into TaskNotes Kanban as cards (`tasks`), with owner + due-for-ack.
- **OMP (planning frame):** turns acknowledged proposal into plan + task cards (one owner each), using reasoning loop.
- **Dispatch:** once plan/tasks are ready, OMP sends tasks to relevant agents (Pi research, Pi-Bolt execution) for completion; OMP verifies evidence.
- **Acknowledge SLA:** bring to Operator for validation/ack within **24h** (or same day for active blockers). If no ack by due time, mark `needs_review` and escalate in ACTIVE-TASKS (no silent drift).
- Status: `draft` -> `proposed` -> `acknowledged` -> `approved/rejected/superseded`.
- After decision: move/apply; do not leave stale proposals in Inbox.

## Skill lifecycle (continuous)
1. **Detect gap** (task failed/slow/unsafe/manual).
2. **Define** skill need (trigger, inputs, outputs, guardrails, owner).
3. **Draft** skill/proposal in `AgentMemory/Inbox/Agent-Proposals/`.
4. **Review** (security, overlap, source of truth).
5. **Implement** (vault copy/registry first; runtime path only when approved).
6. **Proof test** (T1/T2 smoke test with evidence).
7. **Adopt** (mark active in registry) or **reject/archive**.

## Metrics (track)
- % tasks with complete handoff contract
- % tasks validated before operator confirmation
- Lead time (assign -> validated)
- Rework rate / repeated-failure incidents
- # skill gaps opened/closed
- # unsafe actions blocked by guardrails

## Change log
- 2026-12-05: Project created. Migration to AiResearch completed; smoke tests passed (Pi/Pi-Bolt); skill registry started; Archify integrated as workflow; hourly vault git auto-push automation enabled.
- 2026-12-05: Added required document-review & extraction rule (identify creating agent → discuss key takeaways → initiate extraction).



## Essentials (reviewed 2026-12-05)
- One owner per task; agents execute, Operator plans and gives final confirmation.
- Six statuses only (`proposition → planning → in-progress → verification → final-confirmation → done`). Blocked is a flag, not a column.
- Every active card carries `owner`, `next_agent`, `progress:` and an append-only `## Progress` log.
- Completion gate: evidence, one canonical note per context, no flood. Never mark done until fully delivered.
- When reviewing, extend the existing canonical entry; never create a second entry for the same context.

> The long audit table above is historical reference (tier: Reference), not current policy.

> **2026-12-06 (Phase 1 archive):** the `[[Be direct and clear]]` card referenced in `blockedBy` above has moved to `TaskNotes/Archive/Be direct and clear.md`. Wikilinks resolve by basename vault-wide, so no edit was needed; this note records the move.
