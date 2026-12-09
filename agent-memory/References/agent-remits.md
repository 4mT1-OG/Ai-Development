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
| **OpenCode** | Implementation | Primary coding agent (`opencode`) for bounded code implementation, multistep development, and test subtasks assigned by OMP/Operator |
| **Freebuff** | Unmanaged executor | No agent-manager tool and no non-TUI mode (no `--acp`, no headless): human-launched sessions only. May read its inbox and post evidence to the message board; never spawned, dispatched or assigned a card by script |

## Model Policy

- **All agents**: Local model `nvidia/nemotron-3-ultra-550b-a55b`
- **No cloud models** for production tasks
- **Operator** may use cloud for validation

## Skill Ownership

Each agent owns specific skills (see `References/skills/index.md`):
- **OMP / OpenCode**: `team-utilisation`, `vault-review-extraction`, `work-handoff` (canonical source `References/skills/OMP/`; loaded by OMP at `~/.omp/agent/skills/` and by OpenCode via `~/.config/opencode/skills/`)
- **Pi-Bolt**: 9 Obsidian skills (`defuddle`, `json-canvas`, `knap`, `obsidian-*`, `ponytail`)
- **Pi**: `archify`, `archify-pr`

Environment note: Freebuff is listed as an agent identity for the message board only. It is
not a selectable coding agent — see
`Reports/2026-12-09-freebuff-agent-manager-integration.md`.

## Task Schema

All tasks use `TaskNotes/Tasks/` with frontmatter:
- `id`, `title`, `status`, `priority`
- `projects`: Main objective (e.g., `[[Agent-Skill-Workflow-Program]]`)
- `assignees`: Current responsible agent(s)
- `next_agent`: Different agent for handoff
- `subtasks`: Atomic work items (created in planning)

Handover between statuses is announced once per task state by the handover daemon (notification-only, does not change status). See `References/processes/kanban-process.md` §2.8.
