---
name: Team Utilisation
description: Execution-support checklist for an assigned agent (not orchestrator). Use only when OMP/Operator assigns a bounded task to execute or verify. Do not use to dispatch, prioritize, or manage other agents.
---

# Team Utilisation (execution support; NOT orchestrator)

**Role boundary (2026-12-09): OMP is the orchestrator/leader.** Antigravity (`agy`) is an execution/review sub-agent only. Antigravity MUST NOT dispatch, assign, prioritize, start/stop agent jobs, or change task ownership/status except the single task card it was explicitly assigned by OMP/Operator. If asked to orchestrate, defer to OMP.

## When invoked by OMP/Operator (bounded execution)
1. Read the assigned card under `AiResearch/TaskNotes/Tasks/` and recent messages (`AiResearch/TaskNotes/Messages/messages.db`) for read-only context.
2. Execute only the assigned task. Do not pick up other tasks.
3. Update only the assigned card: `owner`/`next_agent`/`status`/`progress` and append a `## Progress` line on start and on completion (evidence only).
4. Finish at `verification` with checked/not-checked evidence; never self-promote to `done`/`final-confirmation` except when already assigned as verifier and evidence is complete.
5. If blocked, record blocker on the same card and return; do not reassign.

## Reference rules (for OMP)
- One owner per task. No dispatch/re-dispatch when owner is running.
- Priority: unblock (`in-progress` + `blocked_reason`) > `verification` > `ready-to-dispatch` > `planning` > `proposition`.
- Pi = planning/research (read-only drafts). Pi-Bolt = execution. Antigravity (`agy`) = code/test execution and verification when assigned. OMP = orchestrate/dispatch/verify routing.
- Max **one** running job per agent type unless explicitly approved.
- **Blocked is a flag inside `in-progress`**, not a status. Keep `status: in-progress`, set `blocked_reason`, and name the unblock owner in `next_agent`.
- Update the card; do not create a new note.

## Dispatch template
```
<Role> task (owner: <agent>). Read <task card> and <program/refs>.
Produce <bounded deliverable>. Save ONLY to <output path>.
Do not edit canonical files or create notes.
Return: path + short summary + checked/not-checked.
```

## Guardrails
- **Never set `done` until fully delivered**: every acceptance item must exist and have evidence. Partial delivery stays `in-progress` or `verification`.
- Every dispatch updates the card `progress` and appends a `## Progress` line on start and on completion; run `agent-status.sh --check` before `verification`.
- Dispatched jobs: no canonical edits, no deletes, no sudo, no secrets, no external sends.
- Every dispatch has a bounded deliverable and testable acceptance.
- Evidence over claims: keep the card at `verification` until the artifact is checked.
- No re-dispatch while the same card is owned and a job is running.

## Anti-flood 
- One draft output per job. Queue the rest.
- No per-task reports or extra notes.
