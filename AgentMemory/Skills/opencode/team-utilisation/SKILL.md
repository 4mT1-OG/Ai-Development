---
name: Team Utilisation
description: Leader loop for keeping Pi, Pi-Bolt, and OpenCode busy. Use when acting as orchestrator/leader, when an agent is idle, or when asked to "keep the team utilised". Checks the Kanban, dispatches the next actionable task to the right agent, and verifies completion.
---

# Team Utilisation

You (OpenCode) are the leader. An idle agent while actionable work exists is a defect. Fix it by dispatching, not by waiting.

## Every leader turn
1. Run `AiResearch/AgentMemory/Reports/team-status.sh`.
2. If an agent has no running `pi -p` / `pi-bolt -p` job and an actionable task exists, dispatch it now:
   - Executor: `timeout 300 pi-bolt -p --no-session "<scoped prompt>"` (background).
   - Planner/researcher: `timeout 300 pi -p --no-session "<scoped prompt>"` (background).
   - Prompt must name: task card path, exact output path, acceptance, and `do not edit canonical files or create notes`. Require `checked / not-checked` in the return.
3. Update the card: `owner`, `next_agent`, `status: in-progress`, one-line `progress`, and a `## Progress` log line.
4. When a job finishes: set `verification`, check the artifact, then `final-confirmation` (Operator) or `done`.
5. If no actionable work: say so and back off. Never invent tasks to look busy.

## Assignment rules
- One owner per task. Never dispatch a task that is already owned and running.
- Priority: unblock (`in-progress` + `blocked_reason`) > `verification` > `ready-to-dispatch` > `planning` > `proposition`.
- Pi = planning/research (read-only drafts). Pi-Bolt = execution. OpenCode = leader, verify, integrate.
- Max **one** running job per agent type unless a task explicitly needs parallel work.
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
