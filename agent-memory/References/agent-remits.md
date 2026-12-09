---
title: Agent Remits & Model Policy
date: 2026-12-09
status: active
owner: operator
source: TaskNotes/Tasks/Agent Remits & Model Policy.md
---

# Agent Remits & Model Policy

## Agent Roles (RACI)

| Agent        | Primary Role      | Key Duties                                                                                                                   |
| ------------ | ----------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **OMP**      | Orchestrator      | Validate plans, create subtasks, dispatch, verify evidence, final confirmation                                               |
| **Pi-Bolt**  | Vault Executor    | Execute vault/file operations, message board commands, subtasks                                                              |
| **Pi**       | Research/Planning | Clarify goals, research, draft plans with atomic subtasks                                                                    |
| **Operator** | Final Authority   | Approve/reject, canonical decisions, define projects                                                                         |
| **Antigravity** | Implementation  | Primary coding agent (`agy`) for bounded code implementation, multistep development, and test subtasks assigned by OMP/Operator |

## Model Policy

- **All agents**: Local model `nvidia/nemotron-3-ultra-550b-a55b`
- **No cloud models** for production tasks
- **Operator** may use cloud for validation

## Skill Ownership

Each agent owns specific skills (see `References/skills/index.md`):
- **OMP / Antigravity**: `team-utilisation`, `vault-review-extraction`, `work-handoff` (canonical source `References/skills/OMP/`; loaded by OMP at `~/.omp/agent/skills/` and by Antigravity via `~/.gemini/config/skills.json`)
- **Pi-Bolt**: 9 Obsidian skills (`defuddle`, `json-canvas`, `knap`, `obsidian-*`, `ponytail`)
- **Pi**: `archify`, `archify-pr`

## Task Schema

All tasks use `TaskNotes/Tasks/` with frontmatter:
- `id`, `title`, `status`, `priority`
- `projects`: Main objective (e.g., `[[Agent-Skill-Workflow-Program]]`)
- `assignees`: Current responsible agent(s)
- `next_agent`: Different agent for handoff
- `subtasks`: Atomic work items (created in planning)

Handover between statuses is announced once per task state by the handover daemon (notification-only, does not change status). See `References/processes/kanban-process.md` §2.8.
