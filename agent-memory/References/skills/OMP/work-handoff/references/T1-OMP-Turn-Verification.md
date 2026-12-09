---
handoff_id: T1-OMP-Turn-Verification
schema_version: work-handoff/v1
created_at: "{{TIMESTAMP}}"
sender: OMP
receiver: OMP-Orchestrator
orchestrator: OMP
owner: OMP
status: pending
---

## Handoff: OMP Turn Verification

### Objective
Mechanically verify a completed OMP turn against its acceptance criteria.

### Why
An OMP lane turn has completed (EXIT 0 or salvaged). The turn's acceptance criteria must be verified mechanically before proceeding to the next turn or marking the lane complete.

### Scope
- Single completed turn of a specific lane
- Verify against acceptance criteria from the turn prompt
- Mechanical checks only (file existence, test pass, API match, etc.)
- Log verification results

### Out of Scope
- Turn execution/monitoring (T1-OMP-Turn-Monitor)
- Lane scaffolding (T1-OMP-Lane-Launch)
- Multi-turn orchestration (T1-OMP-Orchestration-Task)

### Inputs / Context Refs
- Lane object (lane_id, lane_dir, provider, model)
- Turn number (1-based)
- Turn prompt file: `lane_dir/prompts/turns/{turn:02d}-turn.md`
- Turn log: `lane_dir/build/turn-logs/{turn:02d}.log`
- Session jsonl for token accounting
- Acceptance criteria from prompt (extracted via _extract_acceptance_criteria)

### Constraints
- Must run mechanical checks only (no subjective judgment)
- Where prompt gives explicit numbers, the prompt wins
- Must extract criteria from prompt's ACCEPTANCE section
- Must run _check_criterion for each criterion
- Must log to conflict_ledger.md: turn_verified
- Per-lane verification (never shared harnesses)

### Authority
- Sender: OMP (orchestrator)
- Receiver: OMP-Orchestrator (subagent)
- Owner: OMP

### Allowed Tools
- File system (read prompt, log, source files)
- subprocess (run tests if criterion specifies)
- session jsonl (token accounting)

### Forbidden Actions
- No modifying source code during verification
- No subjective "looks good" assessments
- No skipping criteria

### Deliverable
- Verification result dict with:
  - lane_id, turn, criteria list
  - passed criteria list
  - failed criteria list
  - overall pass/fail
  - checked_at timestamp

### Acceptance
- All acceptance criteria from prompt verified
- Verification result: overall=True (all passed) or overall=False (any failed)
- Failed criteria documented with reason
- Logged to conflict_ledger.md with passed/failed counts

### Success Evidence
- Verification result dict with overall=True
- All criteria in passed list, failed list empty
- conflict_ledger.md entry: turn_verified with counts

### Timeout
15 minutes

### Next Step
If overall=True and more turns remain: dispatch T1-OMP-Turn-Monitor for next turn.
If overall=True and all turns complete: lane status = "completed", run token accounting.
If overall=False: log failure, decide whether to fix (relaunch turn) or escalate to OMP.