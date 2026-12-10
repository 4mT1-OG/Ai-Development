# Self-Improving Agent Contract

Purpose: define the closed feedback loop — every completed task feeds back into
improving the relevant skill/process doc, so the agent network gets better at
its own work over time.

## What triggers a skill update

| Trigger | Condition | Action |
|---|---|---|
| Task reaches `done` with evidence | `/done` posted, all subtasks done, evidence in thread | Run `post_completion_feedback()`, record lessons in the touched skill doc |
| Task blocked > 24h | `status == blocked` and no state change for 24 hours | Create a `proposition` task card titled "Fix: <failure mode>" and link it from the blocked task's thread |
| Task failed 2+ times | Same task or same failure mode appears on 2+ cards | Annotate the skill doc with the failure mode; create a blocker card if a process change is needed |
| New capability needed | A task was manual, unsafe, or slow | File a Skill Gap proposal (see `References/skills/index.md`) |

## Who owns skill updates

- **Pi-Bolt (Vault Executor/Verifier)** — owns file operations: writes skill docs, process docs, and task-card frontmatter changes. Runs `post_completion_feedback()` and persists lessons.
- **OMP (Exec/Final Judge)** — owns coordination: verifies evidence, moves cards through verification → done, triggers the hook, creates blocker/proposition cards.
- **Pi (Planner/Synthesis)** — owns plan quality: reviews rejected plans, authors subtask plans, ensures `/plan` skill stays accurate.

## How a skill update is validated

1. Pi-Bolt appends the lesson (what worked / failed / unclear) to the skill's
   "Learned Patterns" section, templated as in `workflow-guide/SKILL.md`.
2. The next similar task references the updated skill before execution.
3. Acceptance: the next task of that type completes with no repeat of the
   recorded failure, and its `/done` evidence passes verification.
4. If validation fails, the skill entry is corrected or a blocker card is filed.

## How a skill is retired

A skill is retired when no task has used it for 30 days. Pi-Bolt:
1. Checks `dateModified` on the skill file and references in task cards.
2. Marks the skill `status: retired` in `References/skills/index.md`.
3. Leaves the file in place (read-only reference) but removes it from the active ownership map.

## Evidence required

Every skill update must cite: the task ID, the thread, and the exact message(s)
that produced the lesson. No lesson is recorded without a `/done` evidence
message or a linked blocker card.
