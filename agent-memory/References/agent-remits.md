---
title: Agent Remits & Model Policy
date: 2026-12-09
status: active
owner: omp
source: TaskNotes/Tasks/Agent Remits & Model Policy.md
---

# Agent Remits & Model Policy

## Agent Roles (RACI)

| Agent        | Primary Role      | Key Duties                                                                                                                   |
| ------------ | ----------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **OMP**      | Exec / Final Judge | Route and execute work, create subtasks, validate evidence, final confirmation, canonical decisions |
| **Pi**       | Planner / Synthesis | Clarify goals, research, draft plans with atomic subtasks |
| **Pi-Bolt**  | Vault Executor / Verifier | Execute vault/file operations and message board commands, subtasks; verify evidence for dispatched work |

**Roster is exactly three agents: OMP, Pi, Pi-Bolt.** Operator's final-authority duties are absorbed into OMP (Exec / Final Judge). Coding agents as a class (OpenCode, Freebuff, Kilo Code, Aider, or any other coding-agent CLI) are NOT team members: they are never dispatched, never assigned a card, subtask, or verification, and never posted board instructions. A user may still invoke one ad hoc as a tool by explicit request — that is a one-off tool use, not a standing agent role.

## Model Policy

- **All agents**: Local model `nvidia/nemotron-3-ultra-550b-a55b`
- **No cloud models** for production tasks
- **OMP** may use cloud for validation (final-judge validation only)

## Skill Ownership

Each agent owns specific skills (see `References/skills/index.md`):
- **OMP only**: `team-utilisation`, `vault-review-extraction`, `work-handoff`, `execution-router` (canonical source `References/skills/OMP/`; loaded only by OMP at `~/.omp/agent/skills/`)
- **OMP only**: `execution-router` (canonical source `References/skills/OMP/execution-router/`; loaded only by OMP at `~/.omp/agent/skills/` — not to be loaded by OpenCode or any other agent)
- **Pi-Bolt**: 9 Obsidian skills (`defuddle`, `json-canvas`, `knap`, `obsidian-*`, `ponytail`)
- **Pi**: `archify`, `archify-pr`

Retired identities: OpenCode, Operator, and Freebuff may still appear in old cards, board aliases, and cron unit names as historical references. They receive no dispatch and no assignments; re-target such cards to OMP, Pi, or Pi-Bolt. See `Reports/2026-12-09-freebuff-agent-manager-integration.md` for the Freebuff background.

## Task Schema

All tasks use `TaskNotes/Tasks/` with frontmatter:
- `id`, `title`, `status`, `priority`
- `projects`: Main objective (e.g., `[[Agent-Skill-Workflow-Program]]`)
- `assignees`: Current responsible agent(s)
- `next_agent`: Different agent for handoff
- `subtasks`: Atomic work items (created in planning)

Handover between statuses is announced once per task state by the handover daemon (notification-only, does not change status). See `References/processes/kanban-process.md` §2.8.
