---
title: Active Project Registry
date: 2026-12-09
status: active
owner: omp
---

# Active Project Registry

Central registry of all active projects for agent reference.

## Projects

### kanban-process
- **ID**: `kanban-process`
- **Status**: active
- **Objective**: Complete integration of Kanban Process v5.0 with vector database and message board system
- **Lead**: OMP
- **Participants**: OMP, Pi, Pi-Bolt, Operator
- **Tasks**: 6 subtasks (see TaskNotes/Tasks/Integrating-Kanban-Process.md)
- **Message Board**: 1 thread (task-2026-12-09-integrating-kanban-process)
- **Status**: proposition
- **Parent Project**: `agent-skill-workflow-program`

### vectordb
- **ID**: `vectordb`
- **Status**: active
- **Objective**: Vector Database Process v1.0 - ChromaDB with llama.cpp bge-small.en.v1.5 embeddings
- **Lead**: Pi
- **Participants**: Pi, OMP, Operator
- **Tasks**: Maintained via agent-cron sync; indexed collections: task_cards, message_threads, reports, archive_docs
- **Message Board**: Queried via `/search` command
- **Status**: operational
- **Parent Project**: `kanban-process`

### agent-skill-workflow-program (ARCHIVED)
- **ID**: `agent-skill-workflow-program`
- **Status**: archived
- **Objective**: Define agent skill workflow, kanban process, vault structure
- **Lead**: OMP
- **Participants**: OMP, Pi, Pi-Bolt, Operator
- **Tasks**: 10 active tasks (see TaskNotes/Tasks/) - now managed under child projects
- **Message Board**: 11 threads, 43 messages
- **Status**: archived (superseded by kanban-process + vectordb)
- **Archive Location**: `agent-memory/Archive/Agent-Skill-Workflow-Program.md`

---

## Project-Task Mapping

| Project | Task IDs |
|---|---|
| kanban-process | 2026-12-09-integrating-kanban-process (parent) + sub-001 through sub-006 |
| vectordb | Maintained via agent-cron (vector-sync.py); collections: task_cards, message_threads, reports, archive_docs |
| agent-skill-workflow-program (archived) | 20261208-agent, 20261208-fix-message-board, 20261208-setup-message-commands, 20261208-obsidian, 20261208-pi, 20261208-setup-cron-services, 20261208-setup-pi-agent, 20261208-skill, 20261205-pibolt-queue-watch, 20261208-pi-loop-test |

---

## Access Protocol

- All agents read from `agent-memory/Active/projects/registry.md`
- OMP updates on project status changes
- Links to TaskNotes tasks via `projects` field in task frontmatter
- Archived projects moved to `agent-memory/Archive/`