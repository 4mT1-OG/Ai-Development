# OMP Orchestration

**Vault path:** `AiResearch/Notes/skills/omp/omp-orchestration.md`
**Source:** `AiResearch/agent-memory/References/skills/OMP/omp-orchestration/SKILL.md`

## Purpose

Lets an agent drive local omp (oh-my-pi) instances toward a user's goal — spin up model "lanes", configure providers, decompose goals into bounded turns, launch/monitor/salvage non-interactive omp runs, verify independently, and account tokens/spend.

**Role boundary:** The agent is the ORCHESTRATOR. The model running inside omp is the BUILDER. The orchestrator never writes the deliverable — sets up work, launches bounded builder turns, verifies results, fixes mechanical slips, keeps an audit trail.

## Key property

**cwd is the contract.** At launch omp loads `<cwd>/.omp/AGENTS.md` (builder's role + project brief), `<cwd>/.omp/RULES.md` (non-negotiables), and `<cwd>/.omp/config.yml`. Always launch from the lane's directory.

## Sections

1. What omp is — CLI coding-agent harness for OpenAI-compatible models
2. From a user goal to a run plan — scaffold lanes, write AGENTS.md, decompose into numbered turn prompts with acceptance criteria
3. Provider configuration (`~/.omp/agent/models.yml`)
4. The canonical turn launch — `omp -p` with `--approval-mode yolo`, `--max-time`, `@file` inputs
5. Failure modes — EXIT codes, deadline exceeded, provider errors, silent process death
6. Verification discipline — verify independently and mechanically every turn
7. Multi-lane orchestration — lanes parallelize, git pathspec per lane, spend gates, token accounting
8. Cross-model bug classes — built-but-never-connected, dual-path event handling, magnitude miscalibration, rewiring regressions, color darkening
9. Quickstart recipe

## Related notes

- `skills/omp/execution-router.md` — routes work to omp lanes
- `skills/omp/subagent-driven-development.md` — subagent-per-task development process
- `skills/omp/team-utilisation.md` — execution support (not orchestrator)
