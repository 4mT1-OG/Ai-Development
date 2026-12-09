---
title: Kanban Integration Project
id: kanban-integration
slug: kanban-integration
status: active
priority: critical
created: 2026-12-09
started: 2026-12-09
target_completion: 2026-12-20
actual_completion: N/A
owner: OMP
participants: OMP, Pi, Pi-Bolt, Operator
tags: kanban, process, vector-db, message-board, integration
related_proposals:
  - 2026-12-09-integrating-kanban-process
parent_project: agent-skill-workflow-program
child_projects: []
---

# Kanban Process Integration Project

## 1. Project Metadata

| Field | Value |
|-------|-------|
| **Project ID** | `kanban-process` |
| **Title** | Kanban Process Integration Project |
| **Slug** | `kanban-process` |
| **Status** | `Active` |
| **Priority** | `Critical` |
| **Created** | 2026-12-09 |
| **Started** | 2026-12-09 |
| **Target Completion** | 2026-12-20 |
| **Actual Completion** | `N/A` |
| **Owner** | OMP |
| **Participants** | OMP, Pi, Pi-Bolt, Operator |
| **Tags** | kanban, process, vector-db, message-board, integration |
| **Related Proposals** | `2026-12-09-integrating-kanban-process` |
| **Parent Project** | `agent-skill-workflow-program` |
| **Child Projects** | — |

---

## 2. Project Objective / Aim (North Star)

**Objective Statement:**

> Complete the integration of the Kanban Process v5.0 with the vector database and message board system, enabling all agents to semantically search process documentation, task cards, message threads, reports, and archive documents — following projects-process.md: every proposition tied to a project, clear project aim, traceable decisions, controlled planning/delegation, evidence-based completion.

**Success Vision (what "done" looks like):**

```
- Kanban process v5.0 fully documented and versioned in project note
- Message board v2.0 integrated with vector search (indexed in reports collection)
- Vector DB sync automated via agent-cron (15-min cycles, no orphaned propositions)
- /search command operational for all agents across 4 collections (traceable decisions)
- End-to-end test: new card → auto-embedding → queryable (evidence-based)
- All agents can access process docs via vector search (traceable decisions)
- Parent-task gates aligned: proposition→planning→in-progress→verification→final-confirmation→completed
- Project note at agent-memory/Active/project/kanban-process.md with aim, scope, success criteria, decisions
```

**Non-Goals (explicitly out of scope):**

- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core code
- Adding new statuses/fields without Operator approval
- External API dependencies (fully local: ChromaDB + llama.cpp)

---

## 3. Scope and Boundaries

### 3.1 In Scope

- [ ] Kanban Process v5.0 documentation → indexed in `reports` ChromaDB collection
- [ ] Message Board v2.0 documentation → indexed in `reports` ChromaDB collection
- [ ] Vector DB Process v1.0 documentation → indexed in `reports` ChromaDB collection (done)
- [ ] Task cards (TaskNotes/Tasks/*.md) → `task_cards` collection (16 vectors, done)
- [ ] Message threads (messages.db) → `message_threads` collection (17 vectors, done)
- [ ] Reports (agent-memory/Reports/*.md) → `reports` collection (4 vectors, done)
- [ ] Archive docs (agent-memory/Archive/**/*.md) → `archive_docs` collection (64 vectors, done)
- [ ] Auto-sync via agent-cron on every 15-min run (done)
- [ ] Search API `/search` command for all agents (done)
- [ ] Parent-task gates aligned with projects-process.md

### 3.2 Out of Scope

- [ ] Changing frozen kanban statuses or message board DB schema
- [ ] Modifying Pi/Pi-Bolt/OMP core code
- [ ] Adding new statuses/fields without Operator approval
- [ ] External API dependencies (fully local: ChromaDB + llama.cpp)

### 3.3 Boundaries

| Dimension | Boundary |
|-----------|----------|
| **Technical** | Only modifies `agent-memory/Active/project/kanban-process.md`, `vectordb/`, `scripts/vector-sync.py`; no core agent code changes |
| **Organizational** | Pi owns research/indexing; OMP validates plan and gates; Operator approves aim |
| **Temporal** | Must complete by 2026-12-20; no work after target date without re-planning |
| **Resource** | Local-only embeddings: bge-small.en.v1.5 via llama.cpp (384-dim, GGUF, ~67MB) |

---

## 4. Success Criteria / Acceptance Criteria

> Each criterion verifiable via automated check, manual test, or observable artifact. Format: `Given [context], When [action], Then [observable outcome]`

| ID | Criterion | Verification Method | Status |
|----|-----------|---------------------|--------|
| SC-01 | Project note created at `agent-memory/Active/project/kanban-process.md` with aim, scope, success criteria, decisions | File exists + content review | Pending |
| SC-02 | Kanban process v5.0 fully indexed in `reports` collection | ChromaDB query: `c.get_collection('reports').get(where={'source':'kanban-process.md'})` | Pending |
| SC-03 | Message board v2.0 indexed in `reports` collection; `/search` finds it | `/search "message board v2.0" --collection reports` | Pending |
| SC-04 | Vector-sync.py incremental updates work (automated, no orphaned propositions) | Create test card → verify auto-embedding within 15 min cron cycle | Pending |
| SC-05 | `/search` command returns relevant results across all 4 collections | `/search "kanban process"` → results from task_cards, message_threads, reports, archive_docs | Pending |
| SC-06 | End-to-end integration test passes with evidence | Create test card → auto-embedding → search finds it → verify result quality; evidence posted | Pending |
| SC-07 | Parent-task gates aligned: proposition→planning→in-progress→verification→final-confirmation→completed | Task card `2026-12-09-integrating-kanban-process` moves through gates | Pending |
| SC-08 | All agents can access process docs via vector search (traceable decisions) | Pi, OMP, Pi-Bolt each run `/search` and get relevant results | Pending |

**Definition of Done (project-level):**

- [ ] All Success Criteria `Verified`
- [ ] Code reviewed and approved by OMP
- [ ] Documentation complete and linked from this project doc
- [ ] Retrospective captured (Section 14)
- [ ] Project status set to `Completed` in registry

---

## 5. Architecture / Design Decisions

### 5.1 Decision Log (ADRs)

| ADR ID | Title | Status | Date | Decision | Rationale | Consequences |
|--------|-------|--------|------|----------|-----------|--------------|
| ADR-001 | Local embeddings: ChromaDB + bge-small.en.v1.5 | Accepted | 2026-12-09 | Use llama.cpp GGUF (384-dim, ~67MB) | No API costs, local control, sufficient quality | Requires local model file; GPU optional |
| ADR-002 | 4 ChromaDB collections by source type | Accepted | 2026-12-09 | task_cards, message_threads, reports, archive_docs | Logical separation, targeted search | Must maintain sync for each |
| ADR-003 | Agent-cron integrates vector-sync.py on every run | Accepted | 2026-12-09 | Automated incremental sync | No manual intervention, no orphaned propositions | Cron must run reliably |
| ADR-004 | Message board commands in message-commands.py | Accepted | 2026-12-09 | Parser with guards (evidence gate, ownership) | Single source, testable, dogfoodable | Replaces legacy file-based process-message-commands.sh |
| ADR-005 | Kanban statuses: 5 stages only, blocked is flag not column | Accepted | 2026-12-09 | proposition, planning, in-progress, verification, final-confirmation, done | Simplicity, traceability, prevents status drift | Blocked reason in frontmatter |
| ADR-006 | One owner per task; explicit handoff required | Accepted | 2026-12-05 | No silent scope/ownership drift | Clear accountability | Transfer recorded in task card |
| ADR-007 | Pi-Bolt 30-min queue watch with exponential backoff | Accepted | 2026-12-05 | 30 min → 1 hr → 2 hr when idle | Resource efficiency | Must return to 30 min on new work |

### 5.2 System Context

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    KANBAN PROCESS INTEGRATION PROJECT                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │   Operator   │◄───│     OMP      │───►│     Pi       │              │
│  │ (Governance) │    │ (Orchestrator)│   │ (Research/   │              │
│  └──────┬───────┘    └──────┬───────┘    │  Indexing)   │              │
│         │                   │            └──────┬───────┘              │
│         │                   │                   │                      │
│         ▼                   ▼                   ▼                      │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │                      MESSAGE BOARD                            │     │
│  │  Thread: task-2026-12-09-integrating-kanban-process          │     │
│  │  Commands: /search, /done, /blocked, /assign, /status        │     │
│  └──────────────────────────────────────────────────────────────┘     │
│         │                   │                   │                      │
│         ▼                   ▼                   ▼                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │  Pi-Bolt     │    │  Task Cards  │    │  Vector DB   │              │
│  │ (Queue Watch)│◄───│ (TaskNotes/  │───►│ (ChromaDB)   │              │
│  └──────────────┘    │  Tasks/*.md) │    │ 4 collections│              │
│                      └──────────────┘    └──────────────┘              │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │                      SOURCE DOCUMENTS                         │     │
│  │  kanban-process.md v5.0 (References/processes/)              │     │
│  │  message-board.md v2.0 (References/processes/)               │     │
│  │  vectordb-process.md v1.0 (References/processes/)            │     │
│  └──────────────────────────────────────────────────────────────┘     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.3 Key Interfaces / Contracts

| Interface | Producer | Consumer | Schema/Format | Version |
|-----------|----------|----------|---------------|---------|
| `task-card` | OMP | Pi, Pi-Bolt | YAML frontmatter + Markdown | v1 |
| `message-thread` | All agents | All agents | SQLite (messages.db) + Markdown render | v2 |
| `vector-search` | vector-sync.py | All agents | `/search <query>` → JSON results | v1 |
| `cron-service` | systemd user | Agent Manager | Timer units (15min/30min) | v1 |
| `kanban-view` | Obsidian | Human/agents | `.base` view files (tag `task`, status-driven) | v1 |

### 5.4 Data Model / Schema Changes

- [ ] New tables/collections: 4 ChromaDB collections (task_cards, message_threads, reports, archive_docs)
- [ ] Modified tables/collections: messages.db (message board v2.0 commands)
- [ ] Migration required: `No` (incremental sync via vector-sync.py)

---

## 6. Task Breakdown Structure (TBS)

> Hierarchical decomposition from parent task `2026-12-09-integrating-kanban-process`. Each leaf subtask = one task card on the message board.

| Task ID | Title | Owner | Status | Estimate (hrs) | Actual (hrs) | Dependencies | Notes |
|---------|-------|-------|--------|----------------|--------------|--------------|-------|
| **2026-12-09-integrating-kanban-process** | **Parent: Integrating Kanban-Process** | Pi | proposition | — | — | — | Gates: prop→plan→in-prog→verif→final-conf→done |
| sub-001 | Create project note for kanban-process integration | Pi | pending | 1 | 0 | — | Output: this file |
| sub-002 | Document kanban-process v5.0 in vector DB (reports collection) | Pi | pending | 1 | 0 | [sub-001] | Index kanban-process.md v5.0 |
| sub-003 | Integrate message-board.md v2.0 with vector search | Pi | pending | 1 | 0 | [sub-001] | Index message-board.md v2.0 |
| sub-004 | Verify vector-sync.py incremental updates work | Pi | pending | 2 | 0 | — | Auto-embedding within 15 min cron |
| sub-005 | Test /search command across all collections | Pi | pending | 1 | 0 | [sub-002, sub-003, sub-004] | All 4 collections return results |
| sub-006 | End-to-end integration test (evidence-based completion) | Pi | pending | 2 | 0 | [sub-005] | Create test card → auto-embed → search → evidence |

**Total Estimate:** 8 hrs  
**Total Actual:** 0 hrs

### 6.1 Task Card Template (per leaf task on message board)

```
**Task:** <subtask-id>
**Title:** <Title>
**Owner:** Pi
**Acceptance:** <Link to Success Criteria ID(s)>
**Steps:**
1. ...
2. ...
**Done When:** <Observable completion signal>
```

### 6.2 Parent-Task Gates (from kanban-process.md §2.4)

1. **proposition → planning**: Pi-Bolt, after intake and project-association checks (project note exists)
2. **planning → in-progress**: OMP, after plan approval, subtask creation, and delegation
3. **in-progress → verification**: OMP, when all subtasks submitted completion claims with evidence
4. **verification → final-confirmation**: OMP, only when all subtask evidence passes and combined result meets parent criteria
5. **final-confirmation → completed**: Operator approval only

---

## 7. Agent Roles and Responsibilities

### 7.1 RACI Matrix

| Area / Activity | Pi (Research) | Pi-Bolt (Impl) | OMP (Orchestration) | Operator (Governance) |
|-----------------|:-------------:|:--------------:|:-------------------:|:---------------------:|
| Requirements / Spec | R/A | C | I | A |
| Architecture / ADRs | R | C | A | I |
| Vector DB Indexing | R/A | C | A | I |
| Search Testing | R/A | C | A | I |
| Code Review | C | C | R/A | I |
| Documentation | R | C | A | I |
| Gate Validation | I | C | R/A | A (final) |

### 7.2 Agent-Specific Notes

- **Pi**: Lead on indexing process docs to vector DB, testing `/search`, running E2E test; read-only by default; no hidden writes.
- **Pi-Bolt**: Queue watch (30-min scanner), proposal intake, task card creation; reports to OMP.
- **OMP**: Validates plan, enforces gates, compiles verification report, presents to Operator.
- **Operator**: Approves project aim; final confirmation on parent task completion.

---

## 8. Communication Protocols

### 8.1 Message Board Threads

| Thread ID | Purpose | Participants | Cadence |
|-----------|---------|--------------|---------|
| `task-2026-12-09-integrating-kanban-process` | Parent task coordination, evidence, status | Pi, OMP, Pi-Bolt, Operator | Async, per task |
| `proj-kanban-process-general` | General discussion, blockers, decisions | All | Async, check daily |

### 8.2 Task Cards

- **Location**: Message board → `TaskNotes/Tasks/Integrating-Kanban-Process.md` (parent) + subtask cards (created by OMP after plan approval)
- **Format**: See Task Card Template in Section 6
- **Lifecycle**: `proposition` → `planning` → `in-progress` → `verification` → `final-confirmation` → `done`
  - **Blocked is not a status**: keep `status: in-progress`, set `blocked_reason`, leave `next_agent` as unblock owner.

### 8.3 Status Updates

| Channel | Frequency | Author | Audience |
|---------|-----------|--------|----------|
| `proj-kanban-process-general` | Daily (EOD) | Each active agent | All |
| Project doc (this file) | Weekly | OMP | All + Operator |
| Registry (`registry.md`) | On status change | OMP | All |

### 8.4 Escalation Path

1. Task owner (Pi) → OMP (via thread or direct message)
2. OMP → Operator (if scope/timeline/resource decision needed)

### 8.5 Cron Services (for this project)

| Service | Schedule | Purpose |
|---------|----------|---------|
| `omp-cron` | 15 min | Runs vector-sync.py; coordination |
| `pibolt-kanban-scanner` | 30 min (backoff to 2hr) | Queue watch, proposal intake |
| `agent-cron` (Pi) | 15 min | Pi periodic tasks |

---

## 9. Quality Gates and Validation Rules

> **Gates are mandatory checkpoints.** Work cannot proceed past a gate until it passes. From PROCESS.md §5.

### 9.1 Validation Gates

| Gate | Trigger | Criteria | Validator | Artifact |
|------|---------|----------|-----------|----------|
| **G1: Proposition** | Task card created | Project doc exists; `aim` populated; `proposition_ref` links to source; task card `projects` field includes slug; Status = `proposition` | OMP | Task card + project doc |
| **G2: Planning** | Plan drafted | `aim`, `scope`, `acceptance_criteria` defined; `subtasks` list complete with assignee roles; `role_assignments` cover all subtasks; no circular dependencies; OMP approval recorded; Status = `planning` | Pi (draft) + OMP (validate) | Project doc Sections 2–6 |
| **G3: In-Progress** | Plan approved | All subtasks have assignee matching project roles; no unassigned work; Status = `in-progress` | OMP | Task cards updated |
| **G4: Verification** | All subtasks claimed complete | Every acceptance criterion has evidence in `verification_report`; evidence is concrete (file path, test output, screenshot); `open_issues` empty or documented; OMP sign-off recorded; Status = `verification` | OMP | Verification report |
| **G5: Final-Confirmation** | Verification passed | Operator reviewed verification report; Operator sign-off recorded with timestamp; sign-off references project `aim`; Status = `final-confirmation` | Operator | Operator sign-off |
| **G6: Done/Archived** | Operator approval | Status = `done` or `archived`; `archived_at`, `archive_reason` recorded | OMP | Archived project doc |

### 9.2 Automated Checks (run on every subtask completion)

- [ ] Vector-sync dry run shows no errors: `python3 vector-sync.py --dry-run`
- [ ] `/search` test query returns expected results
- [ ] ChromaDB collection counts match source file counts
- [ ] No duplicate thread IDs in messages.db

### 9.3 Manual Validation

- [ ] Success Criteria walkthrough (Section 4)
- [ ] Documentation accuracy check
- [ ] Evidence quality review (concrete, not claims)

---

## 10. Dependencies and Blockers

### 10.1 Internal Dependencies

| Depends On | Project/Task | Type | Status | Impact if Delayed |
|------------|--------------|------|--------|-------------------|
| `20261208-setup-message-commands` | Message board commands | Hard | done | Required for `/search` command |
| `20261205-pibolt-queue-watch` | Pi-Bolt queue scanner | Hard | final-confirmation | Required for proposal intake |
| `vectordb-process` | Vector DB process doc | Soft | done | Reference for indexing |

### 10.2 External Dependencies

| Dependency | Owner | Type | Status | Mitigation |
|------------|-------|------|--------|------------|
| llama.cpp bge-small.en.v1.5 GGUF model | Operator | Hard | Available | Local file at `/home/amti/local-ai/models/` |
| ChromaDB instance | Operator | Hard | Running | Local at `/home/amti/AiResearch/vectordb` |

### 10.3 Current Blockers

| Blocker ID | Description | Owner | Since | Resolution Plan |
|------------|-------------|-------|-------|-----------------|
| BLK-001 | Parent task at `proposition` status, needs Pi-Bolt intake to move to `planning` | Pi-Bolt | 2026-12-09 | Pi-Bolt scanner picks up, verifies project note exists, moves to planning |
| BLK-002 | Vector DB sync verification pending (sub-004) | Pi | 2026-12-09 | Run vector-sync.py manually, verify incremental |
| BLK-003 | `/search` command cross-collection test not run (sub-005) | Pi | 2026-12-09 | Execute after sub-002, sub-003, sub-004 complete |

---

## 11. Risk Register

| Risk ID | Description | Likelihood | Impact | Score (L×I) | Mitigation | Owner | Status |
|---------|-------------|:----------:|:------:|:-----------:|------------|-------|--------|
| RSK-001 | Pi-Bolt scanner misses proposal or creates duplicate | Low | High | 5 | Dedupe logic in scanner; idempotent task creation | Pi-Bolt | Active |
| RSK-002 | Vector DB sync fails silently (orphaned propositions) | Medium | High | 6 | Cron runs vector-sync.py every 15 min; OMP verifies incrementally | OMP | Active |
| RSK-003 | `/search` returns poor relevance for process docs | Medium | Medium | 4 | Test with known queries; adjust embedding truncation if needed | Pi | Monitoring |
| RSK-004 | Operator sign-off delay on final-confirmation | Medium | Medium | 4 | Escalation SLA: 24h ack; OMP prepares verification report | OMP | Active |
| RSK-005 | Scope creep from additional indexing requests | Low | Medium | 3 | Strict change control via OMP; gates prevent aim changes without re-planning | OMP | Active |

**Risk Score Guide:** 1–3 = Low, 4–6 = Medium, 7–9 = High, 10+ = Critical

---

## 12. Timeline / Milestones

| Milestone | Target Date | Status | Gate | Notes |
|-----------|-------------|--------|------|-------|
| M1: Project note created (sub-001) | 2026-12-09 | Done | G1 | This document |
| M2: Kanban process v5.0 indexed (sub-002) | 2026-12-10 | Pending | G3 | Reports collection |
| M3: Message board v2.0 indexed (sub-003) | 2026-12-10 | Pending | G3 | Reports collection |
| M4: Vector-sync auto-update verified (sub-004) | 2026-12-11 | Pending | G3 | 15-min cron cycle test |
| M5: /search tested across all collections (sub-005) | 2026-12-12 | Pending | G4 | All 4 collections |
| M6: E2E integration test with evidence (sub-006) | 2026-12-13 | Pending | G4 | Create test card → verify |
| M7: Parent task final-confirmation | 2026-12-15 | Pending | G5 | Operator sign-off |
| M8: Project complete / archived | 2026-12-20 | Pending | G6 | Retrospective |

### 12.1 Gantt / Timeline View

```
2026-12-09  ████  (Project note created)
2026-12-10  ██████  (Index kanban-process.md, message-board.md)
2026-12-11  ██████  (Verify vector-sync auto-updates)
2026-12-12  ████  (Test /search across collections)
2026-12-13  ██████  (E2E integration test)
2026-12-15  ██  (Operator sign-off)
2026-12-20  ██  (Retrospective, archive)
```

---

## 13. Related Proposals and Tasks

| ID | Title | Relationship | Status |
|----|-------|--------------|--------|
| 2026-12-09-integrating-kanban-process | Parent task card | Task | proposition |
| task_20261208-setup-message-commands | Implement Message Board Commands | Task (dependency) | done |
| task_20261205-pibolt-queue-watch | Pi-Bolt Task Queue Watch | Task (dependency) | final-confirmation |
| kanban-process.md v5.0 | Kanban Process Doc | Reference | active |
| message-board.md v2.0 | Message Board Process Doc | Reference | active |
| vectordb-process.md v1.0 | Vector DB Process Doc | Reference | active |
| projects-process.md | Project Lifecycle Process | Reference | active |
| agent-skill-workflow-program | Parent project | Project | active |

---

## 14. Retrospective (Capture at Completion)

> **Fill in when project status = `Completed`.**

### 14.1 What Went Well

- 

### 14.2 What Could Be Improved

- 

### 14.3 Lessons Learned

- 

### 14.4 Action Items for Future Projects

- 

---

**Maintained By:** OMP  
**Last Updated:** 2026-12-09  
**Next Review:** 2026-12-16 (weekly)