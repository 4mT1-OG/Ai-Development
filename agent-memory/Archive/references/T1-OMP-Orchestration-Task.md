---
handoff_id: T1-OMP-Orchestration-Task
schema_version: work-handoff/v1
created_at: "{{TIMESTAMP}}"
sender: OMP
receiver: OMP-Orchestrator
orchestrator: OMP
owner: OMP
status: pending
---

## Handoff: OMP Orchestration Task

### Objective
Run OMP Orchestrator lane for a complex implementation subtask requiring multi-model comparison or orchestration.

### Why
The parent task has a subtask that is complex enough to warrant multi-model orchestration (multi-file, integration concerns, or design judgment needed). The OMP Orchestrator will run a lane with multiple turns, each verified mechanically.

### Scope
- Single complex subtask from an approved plan
- Subtask must have clear acceptance criteria
- Subtask assigned to 'omp' or marked for orchestration
- Single project context from task's `projects` field

### Out of Scope
- Research/planning subtasks (those go to Pi via T1-Planning-Task)
- Simple implementation subtasks (those go to Pi-Bolt via T1-Execution-Task)
- Proposal intake (that goes to Pi-Bolt via T1-Intake-Task)
- Verification gate (that goes to OMP via T1-Verification-Task)

### Inputs / Context Refs
- Task card: `TaskNotes/Tasks/<task-id>.md`
- Subtask definition from task's `subtasks` array
- Project note: `agent-memory/Active/project/<project-slug>.md`
- OMP Orchestrator skill: `agent-memory/References/skills/OMP/omp-orchestration/SKILL.md`
- Provider config: `~/.omp/agent/models.yml`

### Constraints
- Must use provider/model from task requirements or project defaults
- Must respect spend gates (check billing before each turn)
- Must follow omp-orchestration skill failure mode handling
- Must log to conflict_ledger.md
- Max 3 turns per lane (configurable)

### Authority
- Sender: OMP (orchestrator)
- Receiver: OMP-Orchestrator (subagent)
- Owner: OMP (orchestrator retains ownership)

### Allowed Tools
- omp CLI
- task_registry (read)
- agent_message_board (send_message, notify_agent)
- file system (lane directory)
- git (commit with pathspec)

### Forbidden Actions
- No sudo
- No external network requests outside approved endpoints
- No modifying canonical process files
- No git push without approval
- No spending beyond budget without approval

### Deliverable
- Completed OMP lane with all turns executed
- Turn logs in `lane_dir/build/turn-logs/`
- NOTES.md checkpoints per turn
- Verification results per turn
- Token/cost accounting summary

### Acceptance
- Lane created with AGENTS.md, RULES.md, config.yml, prompts/
- Goal decomposed into numbered turns with acceptance criteria
- Each turn launched, monitored, salvaged if needed
- Each turn verified mechanically against acceptance criteria
- Final token/cost accounting recorded
- Results logged to conflict_ledger.md

### Success Evidence
- Lane status: "completed"
- All turns have EXIT 0 or salvaged with NOTES.md
- Verification results: all criteria passed
- Token accounting: total_tokens, total_cost_usd recorded
- conflict_ledger.md entries for: lane_created, goal_decomposed, turn_launched, turn_completed, turn_verified, lane_completed

### Timeout
180 minutes (3 hours max for 3 turns at 4800s each + monitoring)

### Next Step
If this is the only orchestration task, mark complete. If more orchestration tasks remain, dispatch next T1-OMP-Orchestration-Task.