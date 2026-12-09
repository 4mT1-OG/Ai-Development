---
handoff_id: T1-OMP-Lane-Launch
schema_version: work-handoff/v1
created_at: "{{TIMESTAMP}}"
sender: OMP
receiver: OMP-Orchestrator
orchestrator: OMP
owner: OMP
status: pending
---

## Handoff: OMP Lane Launch

### Objective
Scaffold and launch a single OMP lane with given goal, provider, and model.

### Why
A new lane needs to be created for an orchestration task. The lane requires scaffolding (AGENTS.md, RULES.md, config.yml, prompts/turns/) and goal decomposition into numbered turns.

### Scope
- Single lane creation with full scaffolding
- Goal decomposition into numbered turns with acceptance criteria
- Provider/model configuration from task requirements

### Out of Scope
- Running turns (that's T1-OMP-Turn-Monitor)
- Verification (that's T1-OMP-Turn-Verification)
- Multi-lane orchestration (that's T1-OMP-Orchestration-Task)

### Inputs / Context Refs
- Goal statement (string)
- Provider name (from ~/.omp/agent/models.yml)
- Model ID (from provider's models list)
- Lane directory (optional, defaults to base_dir/omp_lanes/<lane_id>)
- Number of turns (default 3)

### Constraints
- Must read provider config from ~/.omp/agent/models.yml
- Must create: .omp/AGENTS.md, .omp/RULES.md, .omp/config.yml
- Must create prompts/turns/ with numbered turn files
- Each turn prompt must have explicit ACCEPTANCE criteria
- Must write to conflict_ledger.md: lane_created, goal_decomposed

### Authority
- Sender: OMP (orchestrator)
- Receiver: OMP-Orchestrator (subagent)
- Owner: OMP

### Allowed Tools
- File system (lane directory creation)
- task_registry (read project context)
- yaml (for config.yml)

### Forbidden Actions
- No running omp CLI
- No network requests
- No git operations

### Deliverable
- Scaffolded lane directory with all required files
- Goal decomposed into N turns with acceptance criteria
- Lane object returned with lane_id, lane_dir, status="created"

### Acceptance
- Lane directory exists with .omp/AGENTS.md, .omp/RULES.md, .omp/config.yml
- prompts/turns/ contains N files (01-turn.md, 02-turn.md, ...)
- Each turn file has ACCEPTANCE section with checkboxes
- .omp/config.yml has correct provider/model
- conflict_ledger.md has lane_created and goal_decomposed entries

### Success Evidence
- Lane object with lane_id, lane_dir, provider, model, goal, status="created"
- All scaffolded files exist and have correct content
- conflict_ledger.md entries created

### Timeout
30 minutes

### Next Step
Dispatch T1-OMP-Turn-Monitor for turn 1 of this lane.