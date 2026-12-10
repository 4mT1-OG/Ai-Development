---
title: Agent Role Boundaries Plan
date: 2026-12-10
status: draft
owner: omp
---

# Agent Role Boundaries Plan

## Phase 1: Team Composition and Model Policy

The agent team consists of exactly three agents: **OMP** (Exec / Final Judge), **Pi** (Planner / Synthesis), **Pi-Bolt** (Vault Executor / Verifier).

Model Policy:
- All agents use local model `nvidia/nemotron-3-ultra-550b-a55b`
- No cloud models for production tasks
- OMP may use cloud for validation (final-judge validation only)

## Phase 2: Skill Ownership

Each agent owns specific skills:

- **OMP only**: `team-utilisation`, `vault-review-extraction`, `work-handoff`, `execution-router`
- **Pi-Bolt**: 9 Obsidian skills (`defuddle`, `json-canvas`, `knap`, `obsidian-*`, `ponytail`)
- **Pi**: `archify`, `archify-pr`

## Phase 3: Task Schema and Workflow

All tasks use `TaskNotes/Tasks/` with frontmatter:
- `id`, `title`, `status`, `priority`
- `projects`: Main objective
- `assignees`: Current responsible agent(s)
- `next_agent`: Different agent for handoff
- `subtasks`: Atomic work items

Workflow follows the Kanban process defined in `References/processes/kanban-process.md`.

## Phase 4: Handoff Protocol

### 4.1 Sending a Handoff

```
send_message(from_agent=current, to_agent=next, thread=task_id, content=<details>, priority="normal")
```

- `to_agent` becomes the new `next_agent` on the card
- `to_agent` is the recipient, never a CC list

### 4.2 Receiving a Handoff

Agent checks pending handoffs:

```
get_messages(to_agent=me, status='pending')
# or
get_pending_handoffs(me)
```

- Acts on oldest first
- Acknowledges with:

```
mark_message_read(message_id, me)
```

### 4.3 Escalation

If no response after 3 handoff passes:
- OMP posts to task thread
- OMP makes final-judge decision
- Rationale is recorded

### 4.4 Status Transition Rules

- No agent may change another agent's card status directly
- All status transitions go through `agent-cron.py` gates
- Handoffs are recorded in the task thread before status changes

### 4.5 Handoff Wrapper

```
post_handoff(from_agent, to_agent, task_id, content)
```

This wrapper enforces:
- `to_agent != from_agent` (prevents no-op handoffs)
- Sets `next_agent` on the thread
- Records the handoff in the message board

## Phase 5: Verification and Finalization

- Subtask owner sets status to `done` and posts `/done [evidence]`
- OMP independently verifies each criterion
- Failed verification returns subtask with recorded gaps
- OMP moves parent from `verification` to `final-confirmation` only after all subtasks pass
- OMP alone moves parent to `completed`