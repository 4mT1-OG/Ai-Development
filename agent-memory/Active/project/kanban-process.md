---
title: "Kanban Process Integration Project"
id: kanban-process
status: proposed
owner: Operator
created: 2026-12-09
lifecycle: proposed
---

# Kanban Process Integration Project

## Aim
Provide a unified, searchable knowledge base for all agent processes (kanban, message board, vector DB) so agents can self-serve context without human handoffs.

## Problem / Opportunity
Agents currently lack semantic search over process documentation, task history, and message threads. New agents must be manually briefed on processes. The vector database + `/search` command solves this by making all process knowledge queryable in natural language.

## Success Criteria
1. **No orphaned propositions**: Every accepted proposition links to this project note (projects-process.md §1.1)
2. **Clear project aim**: This note states specific aim, scope, and success criteria (projects-process.md §1.2)
3. **Traceable decisions**: Proposals, task cards, message threads, and project note link to one another (projects-process.md §1.3)
4. **Controlled planning/delegation**: Pi-agent prepares plans; OMP validates; subtasks created with dependencies (projects-process.md §1.4)
5. **Evidence-based completion**: Agents submit evidence; OMP verifies; Operator approves final completion (projects-process.md §1.5)

## Scope
- **Kanban Process v5.0** → indexed in `reports` ChromaDB collection
- **Message Board v2.0** → indexed in `reports` ChromaDB collection
- **Vector DB Process v1.0** → indexed in `reports` ChromaDB collection (done)
- **Task cards** (TaskNotes/Tasks/*.md) → `task_cards` collection (16 vectors, done)
- **Message threads** (messages.db) → `message_threads` collection (17 vectors, done)
- **Reports** (agent-memory/Reports/*.md) → `reports` collection (4 vectors, done)
- **Archive docs** (agent-memory/Archive/**/*.md) → `archive_docs` collection (64 vectors, done)
- **Auto-sync** via agent-cron on every 15-min run (done)
- **Search API** `/search` command for all agents (done)

## Out of Scope
- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without operator approval
- External API dependencies (fully local: ChromaDB + llama.cpp)

## Constraints & Assumptions
- Local-only embeddings: bge-small.en.v1.5 via llama.cpp (384-dim, GGUF, ~67MB)
- One owner per task; evidence before done; no sudo
- Risky actions need approval (Action | Why | Risk/rollback | Approve?)
- Workflow frozen for current ops
- Vector DB path: `/home/amti/AiResearch/vectordb`
- Embedding model: `/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf`

## Operator / Decision Owner
**Operator** — approves project aim and any material changes; final confirmation on parent task completion.

## Current Priorities
1. Create this project note ✓
2. Index kanban-process.md v5.0 to reports collection
3. Index message-board.md v2.0 to reports collection
4. Verify vector-sync.py incremental updates on cron
5. Test `/search` across all 4 collections
6. End-to-end test with evidence

## Known Dependencies
- Parent task: `2026-12-09-integrating-kanban-process` (TaskNotes/Tasks/)
- Subtasks (to be created by OMP after plan approval):
  - sub-001: Create project note (this note)
  - sub-002: Index kanban-process.md v5.0
  - sub-003: Index message-board.md v2.0
  - sub-004: Verify vector-sync auto-updates
  - sub-005: Test /search across collections
  - sub-006: E2E integration test with evidence

## Decisions and Changes
| Date | Decision | Decision Maker | Rationale |
|------|----------|----------------|-----------|
| 2026-12-09 | ChromaDB + bge-small.en.v1.5 for local embeddings | Operator | No API costs, local control, 384-dim sufficient |
| 2026-12-09 | 4 collections: task_cards, message_threads, reports, archive_docs | Operator | Logical separation by source type |
| 2026-12-09 | agent-cron integrates vector-sync.py on every run | Operator | Automated sync, no manual intervention |
| 2026-12-09 | /search command in message-commands.py | Operator | Agent-facing query via message board |
| 2026-12-09 | Project structure follows projects-process.md | Operator | Traceability, controlled planning, evidence-based |

## Related Proposals and Tasks
- **Parent task**: `2026-12-09-integrating-kanban-process` (proposition → planning)
- **Implement-Message-Board-Commands** (`task_20261208-setup-message-commands`)
- **Pi-Bolt Task Queue Watch** (`task_20261205-pibolt-queue-watch`)
- **vectordb-process.md** (`agent-memory/References/processes/vectordb-process.md`)
- **kanban-process.md** v5.0 (`agent-memory/References/processes/kanban-process.md`)
- **message-board.md** v2.0 (`agent-memory/References/processes/message-board.md`)

## Project Lifecycle
- **Proposed** (current) — awaiting Pi-Bolt intake, operator approval of aim
- **Active** — after operator approves aim, parent task moves to planning
- **Paused** — if blocked on external decisions
- **Closed** — after operator final-confirmation on parent task

---

*This project note is the authoritative source for the Kanban Process Integration Project's aim, scope, and success criteria. All proposals, task cards, and message threads must align with this note. Per projects-process.md, the operator approves the aim and any material changes; Pi-Bolt maintains links and metadata but must not change the aim; OMP checks plan alignment.*