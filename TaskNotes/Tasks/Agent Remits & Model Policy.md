---
id: 20261208-agent
title: 20261208-agent
status: final-confirmation
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi
next_agent: Operator
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.209914Z
dateModified: 2026-12-09T01:57:45Z
subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: done
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: done
---
# Agent Remits & Model Policy

## Problem
Agent remit/model choices can drift, causing overlap and unclear ownership.

## Proposed solutions
### Option A (recommended): Fixed remits + model flexibility
- Keep remits fixed (OpenCode orchestrates/verifies, Pi researches/read-only, Pi-Bolt vault executor).
- Allow cloud/local model per agent/task; model does not change remit.
- Enforce one owner per task + readiness gate.

### Option B: Model-based role switching
- Let whichever model/agent is available take any role.
- Risk: overlap, unclear ownership, audit gaps. Not recommended.

**Recommendation:** Option A. 

## Decisions (2026-12-05, operator)
- **Pi-agent:** cloud model allowed (in addition to local option).
- **Pi-Bolt:** cloud model allowed (in addition to local option).
- **Local model:** alternative integration to be explored (not the only path).
- **Ownership:** only **1 responsible party for task completion** per task (one owner). Others support/review.

## Remits (clear)

| Agent     | Remit                                | Owns                                                                                                | Must not do                                                                                                 |
| --------- | ------------------------------------ | --------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| OMP       | Orchestrator / verifier / integrator | planning, delegation, acceptance verification, final integration, risk/approval gates               | no silent writes without evidence; no claiming done without verification                                    |
| Pi (main) | Planning/research support            | clarification, goal/plan drafts, research/evidence, consolidated proposal for OpenCode confirmation | no canonical changes without approval; no task completion ownership unless assigned; no orchestration drift |
| Pi-Bolt   | Vault executor / writer              | delegated vault/file changes, Obsidian-skill execution, reporting evidence to OpenCode              | no independent task ownership beyond assigned task; no canonical promotion without approval                 |
| Operator  | Final authority                      | approvals, priorities, canonical decisions                                                          | n/a                                                                                                         |

## Shared-skill rule
- Pi-Bolt: may use Obsidian skills only for delegated vault/Obsidian tasks.
- Pi (main): does not use shared Obsidian vault skills/extensions by default; read/research only.
- OpenCode: uses its own skills; does not load Obsidian executor skills.

## Enforcement
- Every task/handoff has exactly one `owner`.
- OpenCode verifies before completion.
- Cloud/local model choice is per agent/task, but remit does not change with model.

## Progress
- 2026-12-08T15:13:21.595809Z | omp | proposition | Proposal moved to Kanban from Inbox; awaiting operator/owner decision | next: operator

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented