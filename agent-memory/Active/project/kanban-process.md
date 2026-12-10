---
id: kanban-process
title: Kanban Process Integration Project Note
status: active
projects:
  - kanban-process
dateCreated: 2026-12-10T03:15:00Z
dateModified: 2026-12-10T03:15:00Z
---

# Kanban Process Integration — Project Note

## Aim
Provide a unified, searchable knowledge base for all agent processes (kanban, message board, vector DB) so agents can self-serve context without human handoffs. Following projects-process.md §9: every proposition tied to a project, clear project aim, traceable decisions, controlled planning/delegation, evidence-based completion.

## Scope
- Kanban Process v5.0 documentation → vector DB (reports collection)
- Message Board v2.0 documentation → vector DB (reports collection)
- Vector DB Process v1.0 documentation → vector DB (done)
- Task cards, message threads, reports, archive → vector DB (done)
- Auto-sync via agent-cron (done)
- /search command for all agents (done)

## Out of Scope
- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without operator approval

## Constraints & Assumptions
- Local-only: ChromaDB + llama.cpp bge-small.en.v1.5 (384-dim, GGUF)
- One owner per task; evidence before done; no sudo
- Risky actions need approval (Action | Why | Risk/rollback | Approve?)
- Workflow frozen for current ops

## Success Criteria
- Every accepted proposition links to this project note
- Project note states clear aim, scope, success criteria
- Plans and subtasks trace back to aim and preserve acceptance criteria
- Each active task has owner, valid status, visible next action
- Completion decisions supported by recorded evidence and review
- Project outcomes and decisions reflected in project note

## Operator / Decision Owner
Operator

## Decisions and Changes
- 2026-12-09: ChromaDB + bge-small.en.v1.5 chosen for local embeddings
- 2026-12-09: 4 collections defined (task_cards, message_threads, reports, archive_docs)
- 2026-12-09: agent-cron integrates vector-sync.py on every run
- 2026-12-09: /search command implemented in message-commands.py

## Related Proposals and Tasks
- Implement-Message-Board-Commands.md (task_20261208-setup-message-commands)
- Pi-Bolt Task Queue Watch (task_20261205-pibolt-queue-watch)
- vectordb-process.md (agent-memory/References/processes/)
- message-board.md v2.0 → vector DB (reports/process_message-board.md) [indexed]

## Project Lifecycle
Proposed → Active
