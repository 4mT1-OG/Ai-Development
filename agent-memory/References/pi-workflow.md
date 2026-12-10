---
title: pi-workflow
date: 2026-12-10
tags:
  - pi
  - workflow
  - pi-workflow
---

# pi-workflow

> [!note] Scope
> This note is a vault summary of the pi-workflow system. The authoritative copies live in the git clone at `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow`; this note condenses them because `docs/usage.md` is very large.

## What pi-workflow is

`pi-workflow` lets Pi run named, repeatable multi-step workflows: research, code review, spec conformance checks, impact review, and project-specific team routines. It is built on `@agwab/pi-subagent` and coordinates Pi subagent workers across workflow steps, passes results between them, and records the run so it can be inspected, stopped, and resumed. You choose a workflow and describe the task in natural language (e.g. `/workflow run deep-review "Review the current diff ..."`).

## Installed from

- Source (git): `https://github.com/AgwaB/pi-workflow` — clone at `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow`
- Registered in the Pi settings packages as `https://github.com/AgwaB/pi-workflow`
- Requires Node.js >= 22.19.0 on macOS/Linux (WSL2 on Windows)

## Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| pi-workflow engine | `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow` | Orchestration: compiles workflow specs into stage graphs, schedules subagent tasks, manages runs (status/stop/resume), worktrees, usage records, and the final report. Provides the `/workflow` extension and tools like `workflow_list`, `workflow_run`, `workflow_dynamic`, `workflow_wait`. |
| `@agwab/pi-subagent` | `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/node_modules/@agwab/pi-subagent` (v0.8.4) | Runtime worker layer: executes each subagent task (launches model workers with the agent definition's prompt/tools), sandbox/worktree behavior, usage accounting. |
| execution-router (skill) | Upstream: `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/skills/execution-router/SKILL.md`; vault copy: `/home/amti/AiResearch/agent-memory/References/skills/OMP/execution-router/SKILL.md` | Advisory-only routing: picks the execution path (handle directly / use an existing workflow / use a targeted verifier or subagent / separate workflow authoring). Never executes anything. |
| workflow-guide (skill) | Upstream: `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/skills/workflow-guide/`; vault copy: `/home/amti/AiResearch/agent-memory/References/skills/pi-bolt/workflow-guide/` | Authoring guidance for workflow specs: core rules, authoring intake, scaffold usage, quality design patterns, control schema rules, validation readiness. |
| Bundled workflows | `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/workflows/` | `deep-research`, `deep-review`, `spec-review`, `impact-review`, `goal-example` (each with `spec.json`, `schemas/`, `helpers/`). |
| Built-in agents | `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/agents/` | `scout` (read-only explorer), `researcher`, `goal-coder`. |
| Custom agents (project) | `/home/amti/.pi/agents/` | `pi` (planner/synthesis), `pi-bolt` (verification), `omp` (execution/final-judgment). |

## Vault copies status

- `workflow-guide` is copied to the vault under `References/skills/pi-bolt/workflow-guide/` and indexed in the skill registry (`agent-memory/References/skills/index.md`).
- `execution-router` is copied (adapted for OMP) under `References/skills/OMP/execution-router/`; indexed in the same registry.
- The pi-workflow docs (`README.md`, `docs/usage.md`, `workflows/README.md`) are not copied verbatim (too large); this note summarizes them. The authoritative text remains in the git clone.
