# Kanban Process Integration Project

**Purpose:** Specific project — the kanban integration project (active, critical priority).

**Source:** `agent-memory/References/processes/kanban-process.md` (canonical process definition for this project)

**Key Definitions for Agents:**

## 1. Project Aim (North Star)
> Complete the integration of the Kanban Process v5.0 with the vector database and message board system, enabling all agents to semantically search process documentation, task cards, message threads, reports, and archive documents — following projects-process.md: every proposition tied to a project, clear project aim, traceable decisions, controlled planning/delegation, evidence-based completion.

## 2. Success Vision (What "Done" Looks Like)
- Kanban process v5.0 fully documented and versioned in project note
- Message board v2.0 integrated with vector search (indexed in reports collection)
- Vector DB sync automated via agent-cron (15-min cycles, no orphaned propositions)
- /search command operational for all agents across 4 collections (traceable decisions)
- End-to-end test: new card → auto-embedding → queryable (evidence-based)
- All agents can access process docs via vector search (traceable decisions)
- Parent-task gates aligned: proposition→planning→in-progress→verification→final-confirmation→completed

## 3. Non-Goals (Explicitly Out of Scope)
- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without Operator approval
- External API dependencies (fully local: ChromaDB + llama.cpp)

## 4. Scope and Boundaries

### 3.1 In Scope
- Kanban Process v5.0 documentation → indexed in `reports` ChromaDB collection
- Message Board v2.0 documentation → indexed in `reports` ChromaDB collection
- Vector DB Process v1.0 documentation → indexed in `reports` ChromaDB collection (done)
- Task cards (TaskNotes/Tasks/*.md) → `task_cards` collection (16 vectors, done)
- Message threads (messages.db) → `message_threads` collection (17 vectors, done)
- Reports (agent-memory/Reports/*.md) → `reports` collection (4 vectors, done)
- Archive docs (agent-memory/Archive/**/*.md) → `archive_docs` collection (64 vectors, done)
- Auto-sync via agent-cron on every 15-min run (done)
- Search API `/search` command for all agents (done)
- Parent-task gates aligned with projects-process.md

### 3.2 Out of Scope
- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without Operator approval
- External API dependencies (fully local: ChromaDB + llama.cpp)

### 3.3 Boundaries
| Dimension | Boundary |
|-----------|----------|
| **Technical** | Only modifies `agent-memory/Active/project/kanban-process.md`, `vectordb/`, `scripts/vector-sync.py`; no core agent code changes |
| **Organizational** | Pi owns research/indexing; OMP validates plan and gates; Operator approves aim |
| **Temporal** | Must complete by 2026-12-20; no work after target date without re-planning |
| **Resource** | Local-only embeddings: bge-small.en.v1.5 via llama.cpp (384-dim, GGUF, ~67MB) |

## 5. Related Proposals
- `2026-12-09-integrating-kanban-process` (parent proposal)

## 6. Parent Project
- `agent-skill-workflow-program` (archived; superseded by kanban-process + vectordb)

## 7. Project Lifecycle
- **Proposed** → **Active** (2026-12-09) — operator approved aim, implementation complete
- **Active** — monitoring, tuning, documentation
- **Paused** — if blocked on model upgrade or schema changes
- **Closed** — after operator confirms stable operation

## 8. Next Review
- **2026-12-16** (weekly)

---

**Note:** This project note is the authoritative source for the Kanban Process Integration Project's aim, scope, and success criteria. All proposals, task cards, and message threads must align with this note. Per projects-process.md, the operator approves the aim and any material changes; Pi-Bolt maintains links and metadata but must not change the aim; OMP checks plan alignment.