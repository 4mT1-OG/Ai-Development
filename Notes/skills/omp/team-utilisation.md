# Team Utilisation (execution support; NOT orchestrator)

**Vault path:** `AiResearch/Notes/skills/omp/team-utilisation.md`
**Source:** `AiResearch/agent-memory/References/skills/OMP/team-utilisation/SKILL.md`

## Role boundary

OMP is the orchestrator/leader. This skill is for an **assigned agent** to execute or verify a bounded task — NOT to dispatch, prioritize, or manage other agents.

## When invoked by OMP/Operator

1. Read the assigned card under `AiResearch/TaskNotes/Tasks/` and recent messages for read-only context
2. Execute only the assigned task; do not pick up other tasks
3. Update only the assigned card: owner/next_agent/status/progress; append `## Progress` line on start and completion
4. Finish at `verification` with checked/not-checked evidence; never self-promote to `done` unless assigned as verifier with complete evidence
5. If blocked, record blocker on the same card and return; do not reassign

## Reference rules (for OMP)

- One owner per task. No re-dispatch when owner is running.
- Priority: unblock > verification > ready-to-dispatch > planning > proposition
- Pi = planning/research; Pi-Bolt = execution; Antigravity = code/test execution and verification when assigned; OMP = orchestrate/dispatch/verify routing
- Max one running job per agent type unless explicitly approved
- Blocked is a flag inside `in-progress`, not a status

## Guardrails

- Never set `done` until fully delivered with evidence
- Every dispatch updates card progress and appends `## Progress` lines
- Dispatched jobs: no canonical edits, no deletes, no sudo, no secrets, no external sends
- Evidence over claims

## Related notes

- `skills/omp/omp-orchestration.md` — OMP is the orchestrator that dispatches
- `skills/omp/subagent-driven-development.md` — subagent-per-task process
- `skills/omp/work-handoff.md` — delegate/resume work between sessions
