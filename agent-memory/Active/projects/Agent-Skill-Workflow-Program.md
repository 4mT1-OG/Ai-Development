---
title: Agent Skill & Workflow Program
id: agent-skill-workflow-program
slug: agent-skill-workflow-program
status: active
priority: critical
created: 2026-12-09
started: 2026-12-08
target_completion: 2027-01-31
actual_completion: N/A
owner: OMP
participants: OMP, Pi, Pi-Bolt, Operator
tags: agent-loop, infrastructure, refactor, workflow, kanban, message-board, vector-db
related_proposals: []
parent_project: N/A
child_projects: kanban-process, vectordb
---

# Agent Skill & Workflow Program

## 1. Project Metadata

| Field | Value |
|-------|-------|
| **Project ID** | `agent-skill-workflow-program` |
| **Title** | Agent Skill & Workflow Program |
| **Slug** | `agent-skill-workflow-program` |
| **Status** | `Active` |
| **Priority** | `Critical` |
| **Created** | 2026-12-09 |
| **Started** | 2026-12-08 |
| **Target Completion** | 2027-01-31 |
| **Actual Completion** | `N/A` |
| **Owner** | OMP |
| **Participants** | OMP, Pi, Pi-Bolt, Operator |
| **Tags** | agent-loop, infrastructure, refactor, workflow, kanban, message-board, vector-db |
| **Related Proposals** | — |
| **Parent Project** | `N/A` |
| **Child Projects** | `kanban-process`, `vectordb` |

---

## 2. Project Objective / Aim (North Star)

**Objective Statement:**

> Define, implement, and validate the complete agent skill workflow, kanban process, message board system, and vault structure so that all delegated work is completed to a high standard with safe, efficient, durable operation — every task has a clear contract, matched agent roles, explicit handoffs, validated completion, and traceable evidence.

**Success Vision (what "done" looks like):**

```
- Kanban pipeline operational: proposition → planning → in-progress → verification → final-confirmation → done
- Message board v2.0 fully integrated with vector search (/search command)
- Vector DB auto-sync via agent-cron (15-min cycles, no orphaned propositions)
- All 10 active tasks completed with evidence and Operator sign-off
- Agent roles (OMP, Pi, Pi-Bolt, Operator) clearly defined with RACI
- Vault structure documented: TaskNotes, agent-memory, scripts, projects ownership
- Skill registry audited and indexed (archify, archify-pr, work-handoff, team-utilisation, vault-review-extraction)
- 5 validation gates enforced at each stage transition
- No task marked done without evidence; single canonical note per context
```

**Non-Goals (explicitly out of scope):**

- Changing frozen kanban statuses or message board DB schema
- Modifying Pi/Pi-Bolt/OMP core runtime code
- Adding new statuses/fields without Operator approval
- External API dependencies (fully local: ChromaDB + llama.cpp bge-small.en.v1.5)
- UI/frontend changes beyond Obsidian views

---

## 3. Scope and Boundaries

### 3.1 In Scope

- [ ] Kanban pipeline definition and enforcement (6 stages, 5 gates)
- [ ] Message board v2.0 implementation with commands (/done, /blocked, /assign, /status)
- [ ] Vector DB integration: 4 collections (task_cards, message_threads, reports, archive_docs)
- [ ] Agent-cron services: pi-cron, omp-cron, operator-cron, task-handover-daemon
- [ ] Pi-Bolt queue watcher (30-min scanner with backoff)
- [ ] Task card lifecycle and evidence-based completion
- [ ] Vault structure documentation and ownership assignment
- [ ] Skill registry audit and integration plan
- [ ] Agent remits and model policy documentation
- [ ] 10 active task cards tracked to completion

### 3.2 Out of Scope

- [ ] Modifying agent core implementations (Pi, Pi-Bolt, OMP runtime)
- [ ] Changing Obsidian plugin configurations beyond views
- [ ] External cloud service integrations
- [ ] New agent types beyond current four (OMP, Pi, Pi-Bolt, Operator)
- [ ] Database schema migrations for messages.db

### 3.3 Boundaries

| Dimension | Boundary |
|-----------|----------|
| **Technical** | Only modifies `agent-memory/`, `TaskNotes/`, `scripts/`, `vectordb/`; no core agent code changes |
| **Organizational** | OMP owns orchestration; Pi owns research/planning; Pi-Bolt owns implementation; Operator owns governance |
| **Temporal** | Must complete by 2027-01-31; no work after target date without re-planning |
| **Resource** | Max 4 concurrent agent streams; local-only embeddings (ChromaDB + llama.cpp GGUF ~67MB) |

---

## 4. Success Criteria / Acceptance Criteria

> Each criterion verifiable via automated check, manual test, or observable artifact. Format: `Given [context], When [action], Then [observable outcome]`

| ID | Criterion | Verification Method | Status |
|----|-----------|---------------------|--------|
| SC-01 | Kanban pipeline stages enforced: no task skips proposition→planning→in-progress→verification→final-confirmation→done | `bash /home/amti/AiResearch/agent-memory/Active/scripts/agent-status.sh --check` | Pending |
| SC-02 | Message board commands (/done, /blocked, /assign, /status) implemented and working | Run commands in thread; verify DB updates | Pending |
| SC-03 | Vector DB has 4 collections populated: task_cards, message_threads, reports, archive_docs | `sqlite3 /home/amti/AiResearch/TaskNotes/Messages/messages.db` + ChromaDB query | Pending |
| SC-04 | Agent-cron services active and enabled (systemctl --user) | `systemctl --user status pi-cron omp-cron operator-cron task-handover-daemon` | Pending |
| SC-05 | Pi-Bolt queue scanner runs every 30 min, terminates cleanly, no infinite loops | `journalctl --user -u pibolt-kanban-scanner -n 50` | Pending |
| SC-06 | All 10 active tasks reach `final-confirmation` with Operator sign-off | Registry + task cards status = done | Pending |
| SC-07 | `/search` command returns relevant results across all 4 collections | `/search "kanban process"` → results from reports, task_cards | Pending |
| SC-08 | Vault ownership defined for TaskNotes, agent-memory, scripts, projects areas | `agent-memory/References/agent-remits.md` updated | Pending |
| SC-09 | Skill registry audited: archify, archify-pr, work-handoff, team-utilisation, vault-review-extraction indexed | `agent-memory/Active/skills/index.md` + vault copies | Pending |
| SC-10 | Agent remits and model policy documented for OMP, Pi, Pi-Bolt, Operator | `agent-memory/References/agent-remits.md` exists | Pending |
| SC-11 | No task marked `done` without evidence; single canonical note per context | `agent-status.sh --check` passes | Pending |
| SC-12 | 5 validation gates documented and enforced at stage transitions | This doc Section 9 + PROCESS.md §5 | Pending |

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
| ADR-005 | Kanban statuses: 6 stages only, blocked is flag not column | Accepted | 2026-12-05 | proposition, planning, in-progress, verification, final-confirmation, done | Simplicity, traceability, prevents status drift | Blocked reason in frontmatter |
| ADR-006 | One owner per task; explicit handoff required | Accepted | 2026-12-05 | No silent scope/ownership drift | Clear accountability | Transfer recorded in task card |
| ADR-007 | Pi-Bolt 30-min queue watch with exponential backoff | Accepted | 2026-12-05 | 30 min → 1 hr → 2 hr when idle | Resource efficiency | Must return to 30 min on new work |

### 5.2 System Context

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        AGENT SKILL & WORKFLOW PROGRAM                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │   Operator   │◄───│     OMP      │───►│     Pi       │              │
│  │ (Governance) │    │ (Orchestrator)│   │ (Research/   │              │
│  └──────┬───────┘    └──────┬───────┘    │  Planning)   │              │
│         │                   │            └──────┬───────┘              │
│         │                   │                   │                      │
│         ▼                   ▼                   ▼                      │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │                    MESSAGE BOARD (messages.db)               │     │
│  │  Threads: task-<id>  |  Channels: proj-<slug>-general/ops    │     │
│  └──────────────────────────────────────────────────────────────┘     │
│         │                   │                   │                      │
│         ▼                   ▼                   ▼                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐              │
│  │  Pi-Bolt     │    │  Task Cards  │    │  Vector DB   │              │
│  │ (Impl/Queue) │◄───│ (TaskNotes/  │───►│ (ChromaDB)   │              │
│  └──────────────┘    │  Tasks/*.md) │    │ 4 collections│              │
│                      └──────────────┘    └──────────────┘              │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────┐     │
│  │                      VAULT STRUCTURE                          │     │
│  │  agent-memory/Active/projects/  →  Project docs, registry    │     │
│  │  agent-memory/Active/scripts/   →  Cron, scanners, commands  │     │
│  │  TaskNotes/Tasks/               →  Task cards (source)       │     │
│  │  TaskNotes/Messages/            →  Message DB + threads      │     │
│  │  TaskNotes/Views/               →  Obsidian kanban views     │     │
│  │  agent-memory/References/       →  Process docs, remits      │     │
│  └──────────────────────────────────────────────────────────────┘     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.3 Key Interfaces / Contracts

| Interface | Producer | Consumer | Schema/Format | Version |
|-----------|----------|----------|---------------|---------|
| `task-card` | OMP | Pi, Pi-Bolt | YAML frontmatter + Markdown (see Task Card Template) | v1 |
| `message-thread` | All agents | All agents | SQLite (messages.db) + Markdown render | v2 |
| `vector-search` | vector-sync.py | All agents | `/search <query>` → JSON results | v1 |
| `cron-service` | systemd user | Agent Manager | Timer units (30min/15min) | v1 |
| `kanban-view` | Obsidian | Human/agents | `.base` view files (tag `task`, status-driven) | v1 |

### 5.4 Data Model / Schema Changes

- [ ] New tables/collections: 4 ChromaDB collections (task_cards, message_threads, reports, archive_docs)
- [ ] Modified tables/collections: messages.db (message board v2.0 commands)
- [ ] Migration required: `No` (incremental sync via vector-sync.py)

---

## 6. Task Breakdown Structure (TBS)

> Hierarchical decomposition. Each leaf task = one task card on the message board. 10 active tasks from registry.

| Task ID | Title | Owner | Status | Estimate (hrs) | Actual (hrs) | Dependencies | Notes |
|---------|-------|-------|--------|----------------|--------------|--------------|-------|
| **20261208-setup-cron-services** | Setup Cron Services for Automated Queue Processing | OMP | done | 8 | 6 | — | Blocks 3 tasks |
| **20261208-setup-pi-agent** | Setup Pi Agent for Research Tasks | OMP | final-confirmation | 6 | 5 | 20261208-setup-cron-services | Blocks 2 tasks |
| **20261208-setup-message-commands** | Implement Message Board Commands | OMP | done | 8 | 7 | 20261208-setup-cron-services, 20261208-setup-pi-agent | Blocks fix-message-board |
| **20261208-fix-message-board** | Fix Message Board Visibility in Obsidian | OMP | final-confirmation | 6 | 5 | 20261208-setup-message-commands | Blocks 2 tasks |
| **20261208-pi** | Pi Agent Skills Audit | OMP | final-confirmation | 4 | 3 | 20261208-setup-pi-agent | Blocks 4 tasks |
| **20261208-obsidian** | Obsidian Relevance Ownership | OMP | final-confirmation | 4 | 3 | 20261208-fix-message-board, 20261208-pi | Blocks skill |
| **20261208-skill** | Skill Vault Audit Integration Plan | OMP | final-confirmation | 4 | 3 | 20261208-obsidian, 20261208-pi | Leaf |
| **20261208-agent** | Agent Remits & Model Policy | OMP | final-confirmation | 3 | 2 | 20261208-pi | Leaf |
| **20261205-pibolt-queue-watch** | Pi-Bolt Task Queue Watch | OMP | final-confirmation | 5 | 4 | 20261208-setup-cron-services | Blocks 9 tasks |
| **2026-12-08-shared-loop-proposal** | Shared Loop Proposal | OMP | done | 3 | 2 | 20261208-fix-message-board, 20261208-pi, 20261205-pibolt-queue-watch | Leaf |

**Total Estimate:** 51 hrs  
**Total Actual:** 40 hrs

### 6.1 Task Card Template (per leaf task on message board)

```
**Task:** <Task ID>
**Title:** <Title>
**Owner:** <Agent>
**Acceptance:** <Link to Success Criteria ID(s)>
**Steps:**
1. ...
2. ...
**Done When:** <Observable completion signal>
```

---

## 7. Agent Roles and Responsibilities

### 7.1 RACI Matrix

| Area / Activity | Pi (Research) | Pi-Bolt (Impl) | OMP (Orchestration) | Operator (Governance) |
|-----------------|:-------------:|:--------------:|:-------------------:|:---------------------:|
| Requirements / Spec | R/A | C | I | A |
| Architecture / ADRs | R | C | A | I |
| Implementation | I | R/A | C | I |
| Code Review | C | C | R/A | I |
| Testing / Validation | C | R | A | I |
| Documentation | R | C | A | I |
| Deployment / Release | I | C | R/A | A |
| Retrospective | C | C | R | A |
| Kanban Pipeline Design | R/A | C | A | I |
| Message Board Commands | C | R/A | A | I |
| Vector DB Integration | R | R/A | A | I |
| Cron Services | C | R/A | A | I |
| Vault Structure | R | R/A | A | I |
| Skill Registry | R | R/A | A | I |

**Legend:** R = Responsible, A = Accountable, C = Consulted, I = Informed

### 7.2 Agent-Specific Notes

- **Pi**: Lead on feasibility spikes; output to `agent-memory/References/processes/` and proposals; read-only by default; no hidden writes.
- **Pi-Bolt**: Implement vault/file changes per handoff; report directly to OMP; proposals by default; canonical only with explicit approval; evidence required.
- **OMP**: Owns task board; resolves conflicts; approves merges; validates plans; compiles verification reports; enforces gates.
- **Operator**: Final sign-off on scope changes; unblocks external deps; approves project aim and material changes; final confirmation on parent task completion.

---

## 8. Communication Protocols

### 8.1 Message Board Threads

| Thread ID | Purpose | Participants | Cadence |
|-----------|---------|--------------|---------|
| `task-<task-id>` | Per-task coordination, evidence, status | Owner + OMP + next_agent | Async, per task |
| `proj-agent-skill-workflow-program-general` | General discussion, blockers, decisions | All | Async, check daily |
| `proj-agent-skill-workflow-program-impl` | Implementation coordination | Pi-Bolt, OMP | Async |
| `proj-agent-skill-workflow-program-ops` | Deployment, infra, incidents | OMP, Operator | As needed |

### 8.2 Task Cards

- **Location**: Message board (one card per leaf task in Section 6) → `TaskNotes/Tasks/<Task-ID>.md`
- **Format**: See Task Card Template in Section 6
- **Lifecycle**: `proposition` → `planning` → `in-progress` → `verification` → `final-confirmation` → `done`
  - **Blocked is not a status**: keep `status: in-progress`, set `blocked_reason`, leave `next_agent` as unblock owner.

### 8.3 Status Updates

| Channel | Frequency | Author | Audience |
|---------|-----------|--------|----------|
| `proj-agent-skill-workflow-program-general` | Daily (EOD) | Each active agent | All |
| Project doc (this file) | Weekly | OMP | All + Operator |
| Registry (`registry.md`) | On status change | OMP | All |

### 8.4 Escalation Path

1. Task owner → OMP (via `proj-XXXX-general` or direct message)
2. OMP → Operator (if scope/timeline/resource decision needed)
3. Operator → [External stakeholder] (if applicable)

### 8.5 Cron Services

| Service | Schedule | Purpose | Owner |
|---------|----------|---------|-------|
| `pi-cron` | 15 min | Pi agent periodic tasks | Pi |
| `omp-cron` | 15 min | OMP coordination, vector-sync | OMP |
| `operator-cron` | 15 min | Operator notifications | Operator |
| `task-handover-daemon` | Continuous | Task handoff monitoring | OMP |
| `pibolt-kanban-scanner` | 30 min (backoff to 2hr) | Queue watch, proposal intake | Pi-Bolt |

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

### 9.2 Automated Checks (run on every task completion)

- [ ] Unit tests for message-commands.py (24 tests)
- [ ] Integration test: create task → auto-embedding → search finds it
- [ ] Lint/format (Python)
- [ ] Security scan (no secrets in task cards)
- [ ] Status consistency check: `agent-status.sh --check`

### 9.3 Manual Validation

- [ ] Success Criteria walkthrough (Section 4)
- [ ] Documentation accuracy check
- [ ] Evidence quality review (concrete, not claims)

---

## 10. Dependencies and Blockers

### 10.1 Internal Dependencies (Task Graph)

```
20261208-setup-cron-services (done)
    ├─► 20261208-setup-pi-agent (final-confirmation)
    │       ├─► 20261208-pi (final-confirmation)
    │       │       ├─► 20261208-agent (final-confirmation)
    │       │       ├─► 20261208-obsidian (final-confirmation) ──► 20261208-skill (final-confirmation)
    │       │       ├─► 2026-12-08-shared-loop-proposal (done)
    │       │       └─► 2026-12-08-opencode-reintegration
    │       └─► 20261208-setup-message-commands (done)
    │               └─► 20261208-fix-message-board (final-confirmation)
    │                       ├─► 20261208-obsidian
    │                       └─► 2026-12-08-shared-loop-proposal
    └─► 20261205-pibolt-queue-watch (final-confirmation)
            ├─► 2026-12-08-shared-loop-proposal
            ├─► 20261208-agent
            ├─► 20261208-fix-message-board
            ├─► 20261208-obsidian
            ├─► 20261208-pi
            ├─► 20261208-skill
            ├─► test-archive
            ├─► test-with-project
            └─► 2026-12-08-opencode-reintegration
```

### 10.2 External Dependencies

| Dependency | Owner | Type | Status | Mitigation |
|------------|-------|------|--------|------------|
| llama.cpp bge-small.en.v1.5 GGUF model | Operator | Hard | Available | Local file at `/home/amti/local-ai/models/` |
| ChromaDB instance | Operator | Hard | Running | Local at `/home/amti/AiResearch/vectordb` |
| systemd user services | Operator | Hard | Configured | `systemctl --user enable/start` |

### 10.3 Current Blockers

| Blocker ID | Description | Owner | Since | Resolution Plan |
|------------|-------------|-------|-------|-----------------|
| BLK-001 | 6 tasks stuck at `final-confirmation` awaiting Operator sign-off | Operator | 2026-12-09 | Operator review and approve |
| BLK-002 | Vector DB sync verification pending (sub-004 of kanban-process) | OMP | 2026-12-09 | Run vector-sync.py manually, verify incremental |
| BLK-003 | `/search` command cross-collection test not run | Pi | 2026-12-09 | Execute sub-005 of kanban-process |

---

## 11. Risk Register

| Risk ID | Description | Likelihood | Impact | Score (L×I) | Mitigation | Owner | Status |
|---------|-------------|:----------:|:------:|:-----------:|------------|-------|--------|
| RSK-001 | Operator sign-off delay stalls 6 tasks at final-confirmation | High | High | 9 | Escalation SLA: 24h ack; Pi-Bolt marks `needs_review` if overdue | OMP | Active |
| RSK-002 | Vector DB sync fails silently (orphaned propositions) | Medium | High | 6 | Cron runs vector-sync.py every 15 min; OMP verifies incrementally | OMP | Active |
| RSK-003 | Message board command parser edge cases (ownership, evidence gate) | Medium | Medium | 4 | 24 unit tests; dogfood on live tasks; idempotency verified | Pi-Bolt | Monitoring |
| RSK-004 | Pi-Bolt scanner infinite loop or missed items | Low | High | 5 | Loop terminates by design; 30-min timer; backoff logic tested | Pi-Bolt | Active |
| RSK-005 | Scope creep from stakeholder requests | High | Medium | 6 | Strict change control via OMP; gates prevent aim changes without re-planning | OMP | Active |
| RSK-006 | Duplicate notes created instead of updating canonical | Medium | Medium | 4 | Completion gate: overlap check required; merge before new note | OMP | Active |
| RSK-007 | Agent availability reduced (model/API issues) | Medium | Medium | 4 | Cross-train; document handoffs; local models as fallback | OMP | Active |
| RSK-008 | Vault structure drift (misplaced notes, flood) | Medium | Medium | 4 | Batched cleanup by Pi-Bolt; OMP verifies; Operator approves destructive | Pi-Bolt | Active |

**Risk Score Guide:** 1–3 = Low, 4–6 = Medium, 7–9 = High, 10+ = Critical

---

## 12. Timeline / Milestones

| Milestone | Target Date | Status | Gate | Notes |
|-----------|-------------|--------|------|-------|
| M1: Cron services active | 2026-12-09 | Done | G3 | pi-cron, omp-cron, operator-cron, task-handover-daemon |
| M2: Pi-Bolt queue watch operational | 2026-12-09 | Done | G3 | Scanner timer active, terminates cleanly |
| M3: Message board commands implemented | 2026-12-09 | Done | G4 | /done, /blocked, /assign, /status working |
| M4: Message board Obsidian visibility fixed | 2026-12-09 | Verification | G4 | Task list view, tags, live exchange |
| M5: Pi agent skills audit complete | 2026-12-09 | Verification | G4 | archify, archify-pr audited |
| M6: Vault ownership documented | 2026-12-09 | Verification | G4 | agent-remits.md updated |
| M7: Skill vault audit plan | 2026-12-09 | Verification | G4 | Proof tests defined |
| M8: Agent remits & model policy | 2026-12-09 | Verification | G4 | All 4 agents documented |
| M9: Shared loop proposal done | 2026-12-09 | Done | G5 | Pipeline invariants enforced |
| M10: Kanban process integration complete | 2026-12-15 | Planning | G1-G5 | Vector DB indexed, search tested, E2E verified |
| M11: All 10 tasks final-confirmation | 2026-12-20 | Pending | G5 | Operator sign-off on 6 tasks |
| M12: Project complete | 2027-01-31 | Pending | G6 | Retrospective, archive |

### 12.1 Gantt / Timeline View

```
2026-12-08  ████████████████████████████  (Cron setup, Pi-Bolt watch, msg commands)
2026-12-09  ████████████████████████    (Fix msg board, Pi audit, vault, skills, remits, shared loop)
2026-12-10  ████████                    (Operator sign-off batch)
2026-12-11  ████████                    (Kanban process: index docs, verify sync, test search)
2026-12-12  ██████                      (E2E integration test)
2026-12-15  ████                        (Kanban process complete)
2026-12-20  ████                        (All tasks done, retrospective)
2027-01-31  ██                          (Buffer, archive)
```

---

## 13. Related Proposals and Tasks

| ID | Title | Relationship | Status |
|----|-------|--------------|--------|
| kanban-process | Kanban Process Integration Project | Child project | proposed |
| vectordb | Vector DB Process | Child project | active |
| 2026-12-09-integrating-kanban-process | Parent task for kanban-process | Task | proposition |
| task_20261208-setup-message-commands | Implement Message Board Commands | Task | done |
| task_20261205-pibolt-queue-watch | Pi-Bolt Task Queue Watch | Task | final-confirmation |
| vectordb-process.md | Vector DB Process Doc | Reference | done |
| kanban-process.md v5.0 | Kanban Process Doc | Reference | done |
| message-board.md v2.0 | Message Board Process Doc | Reference | done |
| projects-process.md | Project Lifecycle Process | Reference | done |
| agent-remits.md | Agent Remits & Model Policy | Reference | in-progress |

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