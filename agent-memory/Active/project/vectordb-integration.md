---
title: Vector Database Integration Project
id: vectordb-integration
slug: vectordb-integration
status: proposition
priority: high
created: 2026-12-10
started: N/A
target_completion: 2026-12-20
actual_completion: N/A
owner: OMP
participants: Pi, Pi-Bolt, OMP, Operator
tags: vector-db, chromadb, embeddings, semantic-search, integration
related_proposals:
  - 2026-12-09-integrating-kanban-process
parent_project: kanban-process
child_projects: []
lifecycle_framework: project-process.md
---

# Vector Database Integration Project

**Lifecycle Framework:** This project follows the canonical lifecycle defined in `project-process.md` (§6 Project lifecycle stages, §7 Stage transitions, §9 Validation gates). The project note is the authoritative source for aim, scope, and success criteria per §3.

---

## 1. Project Name and ID

| Field | Value |
|-------|-------|
| **Project Name** | Vector Database Integration Project |
| **Project ID** | `vectordb-integration` |
| **Slug** | `vectordb-integration` |
| **Status** | `proposition` |
| **Priority** | `High` |
| **Created** | 2026-12-10 |
| **Started** | N/A |
| **Target Completion** | 2026-12-20 |
| **Owner** | OMP |
| **Participants** | Pi, Pi-Bolt, OMP, Operator |
| **Parent Project** | `kanban-process` |
| **Child Projects** | — |

---

## 2. Aim

**Outcome Statement:**

> Establish and operationalize a local-first vector database (ChromaDB + llama.cpp bge-small.en.v1.5) that provides semantic search across all agent knowledge sources — task cards, message threads, reports, and archive documents — enabling every agent to retrieve relevant context in natural language without external API dependencies.

**Beneficiaries:**
- **Pi**: Task planning, research, and context retrieval across all collections
- **OMP**: Process verification, audit trails via `task_cards` and `reports` collections
- **Pi-Bolt**: Intake triage and proposition analysis via `task_cards` and `message_threads`
- **Operator**: Oversight and decision support via `reports` and `archive_docs`

---

## 3. Problem or Opportunity

**Why this project is needed:**

1. **Knowledge fragmentation**: Agent knowledge is scattered across `TaskNotes/Tasks/`, `TaskNotes/Messages/`, `agent-memory/Reports/`, and `agent-memory/Archive/` with no unified semantic search.
2. **No semantic retrieval**: Agents currently rely on exact-match grep or manual reading; they cannot "ask a question" of the knowledge base.
3. **Orphaned propositions risk**: Without vector search, Pi-Bolt cannot efficiently detect duplicate proposals or link new work to existing projects.
4. **Evidence-based completion blocked**: OMP cannot verify completion claims against acceptance criteria without searchable history.
5. **Local-only requirement**: The architecture mandates zero external API dependencies (ChromaDB file-based, bge-small.en.v1.5 via llama.cpp GGUF ~67MB).

**Opportunity**: A single vector store with 4 collections (task_cards, message_threads, reports, archive_docs) indexed by a 15-min cron sync enables `/search` for all agents, turning the vault into a queryable knowledge graph.

---

## 4. Success Criteria (Measurable Acceptance Criteria)

> Each criterion is verifiable via automated check, manual test, or observable artifact. Format: `Given [context], When [action], Then [observable outcome]`

| ID   | Criterion                                                                                                                           | Verification Method                                                                                                                             | Status  |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| SC-1 | Project note exists at `agent-memory/Active/project/vectordb-integration.md` with aim, scope, success criteria, decisions           | File exists + content review                                                                                                                    | Pending |
| SC-2 | ChromaDB running at `/home/amti/AiResearch/vectordb` with 4 collections: `task_cards`, `message_threads`, `reports`, `archive_docs` | `python -c "import chromadb; c=chromadb.PersistentClient('/home/amti/AiResearch/vectordb'); print([col.name for col in c.list_collections()])"` | Pending |
| SC-3 | bge-small.en.v1.5 GGUF model available at `/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf` (384-dim, ~67MB)                  | `ls -la /home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf`                                                                                  | Pending |
| SC-4 | `vector-sync.py` incremental sync works: new task card → auto-embedded within 15-min cron cycle                                     | Create test card → wait 15 min → `/search` finds it                                                                                             | Pending |
| SC-5 | `/search` command operational for all agents across all 4 collections                                                               | Each agent runs `/search "kanban process"` and gets relevant results                                                                            | Pending |
| SC-6 | End-to-end test passes: create test proposition → auto-embedding → queryable → evidence recorded                                    | Message board thread shows full trace                                                                                                           | Pending |
| SC-7 | Zero external API calls for embeddings or vector operations                                                                         | Network monitor during sync/search; all local                                                                                                   | Pending |
| SC-8 | Vector DB sync integrated with agent-cron (15-min cycles, no orphaned propositions)                                                 | Cron logs show successful runs; Pi-Bolt intake uses search                                                                                      | Pending |

**Definition of Done (project-level):**
- [ ] All Success Criteria `Verified`
- [ ] Code reviewed and approved by OMP
- [ ] Documentation complete and linked from this project doc
- [ ] Retrospective captured (Section 12)
- [ ] Project status set to `done` in registry

---

## 5. Scope

### 5.1 In Scope

- [ ] ChromaDB initialization and persistence at `/home/amti/AiResearch/vectordb`
- [ ] 4 collections: `task_cards`, `message_threads`, `reports`, `archive_docs`
- [ ] Embedding model: bge-small.en.v1.5 via llama.cpp (GGUF, 384-dim, CPU-only)
- [ ] `vector-sync.py` incremental sync (add/upsert/skip logic with stable IDs)
- [ ] `agent-cron.py` integration: runs `vector-sync.py` every 15 minutes
- [ ] `/search` command via message board (`message-commands.py`)
- [ ] Initial bulk indexing of all 4 source directories
- [ ] Deduplication: thread ID canonicalization (`task-123` → `123`)
- [ ] Project note lifecycle management per `project-process.md`

### 5.2 Out of Scope

- [ ] Changing frozen kanban statuses or message board DB schema
- [ ] Modifying Pi/Pi-Bolt/OMP core agent code
- [ ] Adding new statuses/fields without Operator approval
- [ ] External API dependencies (OpenAI, Cohere, etc.)
- [ ] Hesa memory store import (separate sqlite-vec; optional future collection)
- [ ] GPU acceleration for embeddings (CPU-only for portability)
- [ ] Real-time sync (cron-based incremental only)
- [ ] Multi-tenancy or access control (single local user)

### 5.3 Boundaries

| Dimension | Boundary |
|-----------|----------|
| **Technical** | Only modifies `agent-memory/Active/project/vectordb-integration.md`, `vectordb/`, `agent-memory/Active/scripts/vector-sync.py`, `agent-memory/Active/scripts/agent-cron.py`, `agent-memory/Active/scripts/message-commands.py`; no core agent code changes |
| **Organizational** | Pi owns indexing and search testing; Pi-Bolt owns intake integration; OMP validates plan and gates; Operator approves aim |
| **Temporal** | Must complete by 2026-12-20; no work after target date without re-planning |
| **Resource** | Local-only embeddings: bge-small.en.v1.5 via llama.cpp (384-dim, GGUF, ~67MB); ChromaDB file-based (no server) |

---

## 6. Constraints and Assumptions

### Constraints

| Constraint | Description |
|------------|-------------|
| **Local-only** | Zero external API calls; all embeddings and vector ops on local hardware |
| **Model fixed** | bge-small.en.v1.5 GGUF (384-dim); no model swapping without Operator approval |
| **Collections fixed** | 4 collections defined in `vectordb-process.md`; no new collections without ADR |
| **Cron interval** | 15 minutes for sync; 30-min backoff for Pi-Bolt queue watch |
| **Single user** | File-based ChromaDB; no concurrent writer protection needed |

### Assumptions

| Assumption | Risk if False |
|------------|---------------|
| llama.cpp with GGUF model loads successfully on target hardware | Embedding generation fails; fallback to CPU-only confirmed |
| ChromaDB v1.5.9 compatible with Python environment | Sync script crashes; version pin in requirements |
| Source directories (`TaskNotes/Tasks/`, `TaskNotes/Messages/`, `agent-memory/Reports/`, `agent-memory/Archive/`) stable paths | Sync misses files; paths hardcoded in vector-sync.py |
| Agent-cron runs reliably every 15 minutes | Stale vectors; systemd timer or cron must be active |
| Operator available for aim approval and final confirmation | Gate delays; escalation path defined in kanban-process.md |

---

## 7. Operator / Decision Owner

- **Primary Owner**: OMP (orchestration, gate enforcement, plan validation)
- **Decision Owner for Aim/Scope Changes**: Operator (per project-process.md §3: "The operator approves the project aim and any material change to it")
- **Technical Lead**: Pi (vector-ops role: indexing, search testing, E2E validation)
- **Intake Lead**: Pi-Bolt (proposal intake, duplicate detection via search)

---

## 8. Current Priorities and Known Dependencies

### Priorities (Ranked)

1. **P0**: ChromaDB + model verified operational (SC-02, SC-03)
2. **P0**: `vector-sync.py` incremental sync working (SC-04)
3. **P1**: `/search` command functional for all agents (SC-05)
4. **P1**: End-to-end integration test with evidence (SC-06)
4. **P2**: Cron integration verified, no orphaned propositions (SC-08)
5. **P2**: Documentation and retrospective complete

### Dependencies

| Dependency | Type | Status | Notes |
|------------|------|--------|-------|
| `kanban-process` parent project | Parent project | Active | Provides lifecycle framework and message board |
| `vectordb-process.md` | Reference doc | Complete | Technical spec for vector DB |
| `agent-memory/Active/scripts/vector-sync.py` | Implementation | Exists | Needs verification |
| `agent-memory/Active/scripts/agent-cron.py` | Cron integration | Exists | Runs vector-sync.py |
| `agent-memory/Active/scripts/message-commands.py` | `/search` handler | Exists | Message board v2.0 |
| ChromaDB Python client | Library | Installed | `pip list | grep chromadb` |
| llama.cpp with GGUF support | Runtime | Installed | `llama-cli --version` |

---

## 9. Decisions and Changes (ADR Log)

| ADR ID | Title | Status | Date | Decision | Rationale | Consequences |
|--------|-------|--------|------|----------|-----------|--------------|
| ADR-001 | Local embeddings: ChromaDB + bge-small.en.v1.5 | Accepted | 2026-12-09 | Use llama.cpp GGUF (384-dim, ~67MB) | No API costs, local control, sufficient quality | Requires local model file; GPU optional |
| ADR-002 | 4 ChromaDB collections by source type | Accepted | 2026-12-09 | task_cards, message_threads, reports, archive_docs | Logical separation, targeted search | Must maintain sync for each |
| ADR-003 | Agent-cron integrates vector-sync.py on every run | Accepted | 2026-12-09 | Automated incremental sync | No manual intervention, no orphaned propositions | Cron must run reliably |
| ADR-004 | Message board commands in message-commands.py | Accepted | 2026-12-09 | Parser with guards (evidence gate, ownership) | Single source, testable, dogfoodable | Replaces legacy file-based process-message-commands.sh |
| ADR-005 | Thread ID canonicalization for deduplication | Accepted | 2026-12-09 | `task-123` → `123` in vector-sync.py | Prevents duplicate embeddings for same thread | Sync logic must normalize IDs |

---

## 10. Related Proposals and Tasks

| Reference | Type | Status | Link |
|-----------|------|--------|------|
| `2026-12-09-integrating-kanban-process` | Parent task | proposition | TaskNotes/Tasks/Integrating-Kanban-Process.md |
| `sub-002` | Subtask | pending | Document kanban-process v5.0 in vector DB (reports collection) |
| `sub-003` | Subtask | pending | Integrate message-board.md v2.0 with vector search |
| `sub-004` | Subtask | pending | Verify vector-sync.py incremental updates work |
| `sub-005` | Subtask | pending | Test /search command across all collections |
| `sub-006` | Subtask | pending | End-to-end integration test (evidence-based completion) |

---

## 11. Project Lifecycle

| Stage | Status | Entry Criteria | Exit Criteria | Owner |
|-------|--------|----------------|---------------|-------|
| **proposition** | Current | Idea/proposal exists | Project doc created + linked in task card `projects` field | OMP |
| **planning** | Pending | Project doc exists + proposition linked | Project doc has: aim, scope, acceptance criteria, subtasks, role assignments | Pi (lead) + OMP (validate) |
| **in-progress** | Pending | Plan approved, subtasks assigned | All subtasks complete + evidence recorded in project doc | Pi-Bolt (impl) + Pi (design) |
| **verification** | Pending | All subtasks marked complete | Evidence maps to acceptance criteria; no open blockers | OMP (gate) |
| **final-confirmation** | Pending | Verification passed | Operator signs off against project aim | Operator |
| **done** | Pending | Operator approval | Project doc marked done/archived; task cards closed | OMP |

**Gate Checklists** (from `project-process.md §9`):

### Proposition Gate (Current)
- [x] Project note exists at `agent-memory/Active/project/vectordb-integration.md`
- [x] `aim` field populated
- [x] `scope` (in/out) defined
- [x] `acceptance_criteria` (measurable) defined
- [ ] Task card `projects` field includes slug `vectordb-integration`
- [x] Status = `proposition`

### Planning Gate (Next)
- [ ] Project note has: aim, scope, acceptance criteria, subtasks, role assignments
- [ ] Subtasks complete with assignee roles and dependencies
- [ ] No circular dependencies
- [ ] OMP approval recorded
- [ ] Status = `planning`

---

## 12. Retrospective (To be completed at Done)

*To be filled when project reaches `done` stage.*

| Area | What Worked | What Didn't | Action for Next Time |
|------|-------------|-------------|---------------------|
| Planning | | | |
| Execution | | | |
| Verification | | | |
| Coordination | | | |
## sub-001: Configure free-tier model providers

**Task**: Configure free-tier model providers (sub-001)
**Owner**: Pi
**Date Completed**: 2026-12-09

**Outcome**: 
Research task completed with evidence. See task thread for full details.

**Key Takeaways**:
- Original task: Configure free-tier model providers
- Criteria addressed: m, o, d, e, l, s, ., y, m, l,  , u, p, d, a, t, e, d,  , w, i, t, h,  , w, o, r, k, i, n, g,  , f, r, e, e, -, t, i, e, r,  , e, n, d, p, o, i, n, t, s,  , (, O, l, l, a, m, a, /, O, p, e, n, R, o, u, t, e, r,  , f, r, e, e, ), ;,  , O, M, P,  , c, r, o, n,  , c, o, m, p, l, e, t, e, s,  , w, i, t, h,  , r, e, a, l,  , m, o, d, e, l,  , c, a, l, l, s
- Evidence recorded in message thread: `task-20261209-agent-network-persistence`

**Sources**:
- Task card: `TaskNotes/Tasks/20261209-agent-network-persistence.md`
- Message thread: `TaskNotes/Messages/20261209-agent-network-persistence.md`
- Project: kanban-process