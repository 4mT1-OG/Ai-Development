---
handoff_id: T1-OMP-Turn-Monitor
schema_version: work-handoff/v1
created_at: "{{TIMESTAMP}}"
sender: OMP
receiver: OMP-Orchestrator
orchestrator: OMP
owner: OMP
status: pending
---

## Handoff: OMP Turn Monitor

### Objective
Monitor a running OMP turn, handle failure modes, and salvage if needed.

### Why
An OMP lane turn has been launched and needs to be monitored for completion. The monitor polls for the EXIT sentinel, checks liveness via session jsonl growth, and handles failure modes per the omp-orchestration skill.

### Scope
- Single turn of a specific lane
- Monitor for EXIT sentinel (poll every ~60s)
- Check liveness via session jsonl growth (stale >20 min = silent death)
- Handle failure modes: deadline_exceeded, provider_error, silent_death, empty_completion
- Salvage landed work or prepare CONTINUE relaunch

### Out of Scope
- Lane scaffolding (T1-OMP-Lane-Launch)
- Turn verification (T1-OMP-Turn-Verification)
- Multi-turn orchestration (T1-OMP-Orchestration-Task)

### Inputs / Context Refs
- Lane object (lane_id, lane_dir, provider, model)
- Turn number (1-based, ≤ lane.total_turns)
- Log file path: `lane_dir/build/turn-logs/{turn:02d}.log`
- Session jsonl: `~/.omp/agent/sessions/--<lane_dir-with-dashes>--/session.jsonl`
- Failure mode table from omp-orchestration skill

### Constraints
- Poll for EXIT sentinel every ~60 seconds (not bare long sleep)
- Hard timeout: 5400 seconds (90 min) per turn
- Liveness check: session jsonl stale >1200 seconds = silent death
- Must handle stdin from /dev/null (mandatory for omp)
- Must log to conflict_ledger.md: turn_launched, turn_completed, salvage_attempted, etc.

### Authority
- Sender: OMP (orchestrator)
- Receiver: OMP-Orchestrator (subagent)
- Owner: OMP

### Allowed Tools
- subprocess (omp launch with stdin=DEVNULL)
- file system (log files, NOTES.md, CONTINUE prompts)
- session jsonl (liveness, token accounting)
- conflict_ledger.md (logging)

### Forbidden Actions
- No manual intervention during monitoring
- No changing lane goal mid-turn
- No bypassing failure mode handling

### Deliverable
- TurnResult with: exit_code, log_path, session_jsonl, duration, tokens, cost, salvage_attempted, notes
- If salvaged: NOTES.md checkpoint or CONTINUE prompt created

### Acceptance
- Turn completes with EXIT 0, OR
- Turn fails but salvage attempted with appropriate failure mode handling:
  - deadline_exceeded: NOTES.md checkpoint written
  - provider_error: CONTINUE prompt created
  - silent_death: NOTES.md checkpoint written
  - empty_completion: noted for relaunch
- All events logged to conflict_ledger.md

### Success Evidence
- TurnResult with exit_code, log_path, salvage_attempted, notes
- If exit_code=0: turn completed normally
- If exit_code!=0: salvage_attempted=True with appropriate notes
- conflict_ledger.md entries: turn_completed, salvage_attempted (if applicable)

### Timeout
90 minutes (5400 seconds) hard cap per turn

### Next Step
If turn completed (exit_code=0): dispatch T1-OMP-Turn-Verification.
If turn salvaged: decide whether to relaunch same turn or proceed to next turn based on salvage notes.
If turn failed and not salvageable: escalate to OMP.