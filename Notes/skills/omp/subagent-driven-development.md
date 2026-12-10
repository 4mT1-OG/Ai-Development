# Subagent-Driven Development

**Vault path:** `AiResearch/Notes/skills/omp/subagent-driven-development.md`
**Source:** `AiResearch/agent-memory/References/skills/OMP/subagent-driven-development/SKILL.md`

## Purpose

Execute implementation plans by dispatching a fresh implementer subagent per task, a task review after each, and a broad whole-branch review at the end.

## Core principle

Fresh subagent per task + task review (spec + quality) + broad final review = high quality, fast iteration.

## Four stop conditions

1. Irreversible or destructive operation
2. Security-sensitive action
3. Side effect outside worktree needing human approval (merge, push, publish)
4. Plan so broken every path is a guess

## Process (per task)

Setup → Dispatch implementer → Implement → Test → Commit → Self-review → Generate review package → Dispatch task reviewer → Review (spec + quality) → Approved? → Done / Fix loop → More tasks? → Final review → Finish

## Model selection

- Mechanical (1-2 files): cheap model
- Integration/judgment: standard model
- Architecture/design: most capable model
- Review: scaled to diff size/risk

Always specify the model explicitly.

## Related notes

- `skills/omp/omp-orchestration.md` — OMP drives the lanes
- `skills/omp/execution-router.md` — routes work to subagents
- `skills/omp/team-utilisation.md` — execution support
