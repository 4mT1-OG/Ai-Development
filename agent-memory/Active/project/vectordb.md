---
title: "Vector Database Integration Project"
id: vectordb
status: active
owner: Operator
created: 2026-12-09
lifecycle: active
---

# Vector Database Integration Project

## Aim
Provide a local, semantic search layer over all agent knowledge (task cards, message threads, reports, archive documents) using ChromaDB with llama.cpp bge-small.en.v1.5 embeddings, accessible to all agents via the `/search` command on the message board.

## Problem / Opportunity
Agents lack semantic search over institutional knowledge. Context must be manually passed between agents. A local vector DB eliminates external API dependencies while enabling natural-language queries across all collections.

## Success Criteria (from projects-process.md §9)
1. **No orphaned propositions**: Every accepted proposition links to this project note
2. **Clear project aim**: This note states specific aim, scope, and success criteria
3. **Traceable decisions**: Proposals, task cards, message threads, and project note link to one another
4. **Controlled planning/delegation**: Pi-agent prepares plans; OMP validates; subtasks created with dependencies
5. **Evidence-based completion**: Agents submit evidence; OMP verifies; Operator approves final completion

## Scope
### Completed (2026-12-09)
- ChromaDB v1.5.9 initialized at `/home/amti/AiResearch/vectordb`
- bge-small.en.v1.5 model loaded via llama.cpp (384-dim, GGUF, ~67MB)
- 4 collections created and populated:
  - `task_cards`: 18 vectors (TaskNotes/Tasks/*.md)
  - `message_threads`: 17 vectors (messages.db threads)
  - `reports`: 5 vectors (Reports/ + Active/project/)
  - `archive_docs`: 64 vectors (Archive/**/*.md)
- **Total**: 104 vectors
- `vector-sync.py` created with incremental update logic (change detection via content hash)
- `agent-cron.py` integrates vector-sync on every 15-min run
- `/search` command implemented in `message-commands.py`
- `vectordb-process.md` documentation at `agent-memory/References/processes/`

### In Progress
- End-to-end verification of auto-embedding on new cards
- Query quality tuning (score thresholds, result formatting)

### Planned
- Hybrid search (keyword + vector) for exact ID lookups
- Collection-specific search aliases
- Automated re-index on model upgrade

## Out of Scope
- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without operator approval
- External API dependencies (fully local)
- GPU acceleration (CPU-only for portability)

## Constraints & Assumptions
- Local-only: ChromaDB file-based + llama.cpp embeddings
- One owner per task; evidence before done; no sudo
- Risky actions need approval (Action | Why | Risk/rollback | Approve?)
- Workflow frozen for current ops
- Model: bge-small.en.v1.5 (384-dim) — dimension changes require full rebuild

## Operator / Decision Owner
**Operator** — approves project aim and material changes; final confirmation on parent task completion.

## Current Priorities
1. Monitor auto-sync reliability on cron cycles
2. Validate /search result quality across collections
3. Document query patterns for agent onboarding
4. Plan for model upgrade path (dimension changes)

## Known Dependencies
- Parent task: `2026-12-09-integrating-kanban-process` (includes vectordb subtasks)
- Related: kanban-process project (consumer of vector search)
- Depends on: llama.cpp, ChromaDB Python client, PyYAML

## Decisions and Changes
| Date | Decision | Decision Maker | Rationale |
|------|----------|----------------|-----------|
| 2026-12-09 | ChromaDB + bge-small.en.v1.5 for local embeddings | Operator | No API costs, local control, 384-dim sufficient |
| 2026-12-09 | 4 collections by source type | Operator | Logical separation, independent scaling |
| 2026-12-09 | agent-cron integrates vector-sync.py | Operator | Automated sync, zero manual intervention |
| 2026-12-09 | /search command in message-commands.py | Operator | Agent-facing query via existing message board |
| 2026-12-09 | Project notes indexed in reports collection | Operator | Aligns with projects-process.md structure |

## Related Proposals and Tasks
- **Parent task**: `2026-12-09-integrating-kanban-process` (includes vectordb integration)
- **vectordb-process.md** (`agent-memory/References/processes/vectordb-process.md`)
- **kanban-process.md** v5.0 (`agent-memory/References/processes/kanban-process.md`)
- **message-board.md** v2.0 (`agent-memory/References/processes/message-board.md`)

## Project Lifecycle
- **Proposed** → **Active** (2026-12-09) — operator approved aim, implementation complete
- **Active** — monitoring, tuning, documentation
- **Paused** — if blocked on model upgrade or schema changes
- **Closed** — after operator confirms stable operation

---

*This project note is the authoritative source for the Vector Database Integration Project's aim, scope, and success criteria. All proposals, task cards, and message threads must align with this note. Per projects-process.md, the operator approves the aim and any material changes; Pi-Bolt maintains links and metadata but must not change the aim; OMP checks plan alignment.*