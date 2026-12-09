---
title: Agent Teamwork Project
id: agent-teamwork
slug: agent-teamwork
status: proposition
priority: high
created: 2026-12-10
started: N/A
target_completion: 2026-12-20
actual_completion: N/A
owner: OMP
participants: Pi, Pi-Bolt, OMP, Operator
tags: agent-coordination, handoff, team-health, onboarding, delegation
related_proposals: []
parent_project: kanban-process
child_projects: []
lifecycle_framework: project-process.md
---

# Agent Teamwork Project

**Lifecycle Framework:** This project follows the canonical lifecycle defined in `project-process.md` (§6 Project lifecycle stages, §7 Stage transitions, §9 Validation gates). The project note is the authoritative source for aim, scope, and success criteria per §3.

---

## 1. Project Name and ID

| Field | Value |
|-------|-------|
| **Project Name** | Agent Teamwork Project |
| **Project ID** | `agent-teamwork` |
| **Slug** | `agent-teamwork` |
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

> Establish a coherent, observable, and maintainable agent teamwork system that enables reliable multi-agent coordination through explicit handoff protocols, continuous team health monitoring, structured onboarding, and verifiable delegation — all traceable through the kanban process and message board.

**Beneficiaries:**
- **OMP**: Orchestrates delegation, validates plans, enforces gates, compiles verification reports
- **Pi**: Receives planned subtasks, conducts research/design, produces evidence
- **Pi-Bolt**: Runs queue watch, performs intake triage, creates task cards, reports blockers
- **Operator**: Governance, aim approval, final confirmation, escalation resolution

---

## 3. Problem or Opportunity

**Why this project is needed:**

1. **Implicit coordination**: Agents currently coordinate through ad-hoc messages; no standardized handoff protocol exists.
2. **No team health visibility**: No mechanism to detect agent overload, idle time, stalled work, or queue backlogs.
3. **Onboarding gap**: New agents (or restarted sessions) lack a structured way to acquire context, current assignments, and operational procedures.
4. **Delegation opacity**: Task assignments, dependencies, and ownership transfers are not systematically recorded or verifiable.
5. **Escalation ambiguity**: No defined escalation path when blockers exceed agent authority.
6. **Process drift risk**: Without explicit teamwork protocols, the kanban process degrades into informal chat.

**Opportunity**: A lightweight teamwork layer atop the existing kanban process and message board — using the same primitives (task cards, threads, project notes) — adds observability and reliability without new infrastructure.

---

## 4. Success Criteria (Measurable Acceptance Criteria)

> Each criterion is verifiable via automated check, manual test, or observable artifact. Format: `Given [context], When [action], Then [observable outcome]`

| ID   | Criterion                                                                                                                                           | Verification Method                                    | Status  |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ | ------- |
| SC-1 | Project note exists at `agent-memory/Active/project/agent-teamwork.md` with aim, scope, success criteria, decisions                                 | File exists + content review                           | Pending |
| SC-2 | Handoff protocol documented and used: every ownership transfer recorded in task card with `handoff_from`, `handoff_to`, `handoff_reason`, timestamp | Audit task cards for handoff fields                    | Pending |
| SC-3 | Team health dashboard operational: shows per-agent queue depth, idle time, blocked tasks, last activity                                             | `team-status.sh` output or message board view          | Pending |
| SC-4 | Onboarding checklist defined and tested: new agent session acquires context, assignments, procedures in <10 min                                     | Simulated new session; time to first productive action | Pending |
| SC-5 | Delegation traceability: every subtask has `assignees`, `depends_on`, `next_agent`, `status`; OMP validates before dispatch                         | OMP plan validation logs; subtask card audit           | Pending |
| SC-6 | Escalation path exercised and documented: blocker → OMP → Operator with recorded decision                                                           | Message board thread shows escalation trace            | Pending |
| SC-7 | Kanban integration: teamwork operations (handoff, health check, onboarding) create/update task cards and threads per kanban-process.md              | Task card lifecycle matches kanban gates               | Pending |
| SC-8 | Vector DB integration: teamwork artifacts (handoffs, health snapshots, onboarding logs) indexed and searchable via `/search`                        | `/search "agent handoff"` returns relevant results     | Pending |

**Definition of Done (project-level):**
- [ ] All Success Criteria `Verified`
- [ ] Code reviewed and approved by OMP
- [ ] Documentation complete and linked from this project doc
- [ ] Retrospective captured (Section 12)
- [ ] Project status set to `done` in registry

---

## 5. Scope

### 5.1 In Scope

- [ ] **Handoff Protocol**: Standardized ownership transfer with required fields (`handoff_from`, `handoff_to`, `handoff_reason`, `timestamp`, `context_summary`) recorded in task card frontmatter and message board thread
- [ ] **Team Health Monitoring**: Periodic snapshot (every 30 min via Pi-Bolt queue watch) capturing: agent status, queue depth, blocked tasks, idle duration, last heartbeat; exposed via `team-status.sh` and message board
- [ ] **Onboarding Procedure**: Checklist-driven context acquisition for new/restarted agents: read project notes, active task cards, message threads, current priorities, agent roles, tool access
- [ ] **Delegation Framework**: OMP validates plan → creates subtask cards with assignees, dependencies, next_agent → dispatches only ready work; independent subtasks proceed in parallel
- [ ] **Escalation Protocol**: 1) Task owner → OMP (via thread) 2) OMP → Operator (scope/timeline/resource decisions); all steps recorded in message board
- [ ] **Message Board Integration**: Teamwork commands (`/handoff`, `/health`, `/onboard`, `/escalate`) in `message-commands.py` with guards
- [ ] **Vector DB Integration**: Handoff logs, health snapshots, onboarding records indexed in `message_threads` and `reports` collections
- [ ] **Registry Maintenance**: `registry.md` updated on project status changes, agent role changes, priority shifts

### 5.2 Out of Scope

- [ ] Modifying Pi/Pi-Bolt/OMP core agent code (behavior changes via prompts/config only)
- [ ] Adding new kanban statuses without Operator approval
- [ ] External monitoring/alerting systems (fully local: message board + scripts)
- [ ] Real-time presence/awareness (cron-based snapshots only)
- [ ] Multi-team or cross-project teamwork (single agent team for now)
- [ ] Automated load balancing (OMP decides delegation; agents don't self-assign)
- [ ] Agent performance scoring or ranking (health = operational visibility only)

### 5.3 Boundaries

| Dimension | Boundary |
|-----------|----------|
| **Technical** | Only modifies `agent-memory/Active/project/agent-teamwork.md`, `agent-memory/Active/scripts/teamwork-commands.py` (new), `agent-memory/Active/scripts/team-status.sh`, `agent-memory/Active/scripts/message-commands.py`; no core agent code changes |
| **Organizational** | OMP owns delegation and gates; Pi-Bolt owns queue watch and health snapshots; Pi owns research execution; Operator owns governance |
| **Temporal** | Must complete by 2026-12-20; no work after target date without re-planning |
| **Resource** | Uses existing message board (SQLite), vector DB (ChromaDB), cron (agent-cron); no new services |

---

## 6. Constraints and Assumptions

### Constraints

| Constraint | Description |
|------------|-------------|
| **Local-only** | Zero external dependencies; all coordination via message board and file system |
| **Kanban alignment** | All teamwork operations must create/update task cards and threads per `kanban-process.md` |
| **Single team** | One agent team (Pi, Pi-Bolt, OMP, Operator); no multi-team coordination |
| **Operator authority** | Escalation decisions require Operator; agents cannot self-escalate to done |
| **Cron cadence** | Health snapshots every 30 min (Pi-Bolt); team status on demand |

### Assumptions

| Assumption | Risk if False |
|------------|---------------|
| Message board (`message-commands.py`) extensible for teamwork commands | New command handlers needed; low risk, existing parser pattern |
| Pi-Bolt queue watch (30-min backoff) reliable for health snapshots | Health data stale; fallback to on-demand `/health` |
| Agents read project notes before acting (per project-process.md §8.3) | Onboarding ensures this; drift-audit catches violations |
| Vector DB sync (15-min) captures teamwork artifacts | Searchable history delayed by ≤15 min; acceptable |
| Operator available for escalation decisions | Gate delays; escalation path includes timeout fallback |

---

## 7. Operator / Decision Owner

- **Primary Owner**: OMP (orchestration, delegation, gate enforcement, health monitoring)
- **Decision Owner for Aim/Scope Changes**: Operator (per project-process.md §3)
- **Handoff Protocol Owner**: OMP (validates handoffs), Pi-Bolt (records in task cards)
- **Health Monitoring Owner**: Pi-Bolt (queue watch snapshots), OMP (dashboard/reporting)
- **Onboarding Owner**: Pi (research context), OMP (process context), Pi-Bolt (tool access)

---

## 8. Current Priorities and Known Dependencies

### Priorities (Ranked)

1. **P0**: Handoff protocol defined and implemented in message-commands.py (SC-02)
2. **P0**: Team health monitoring via Pi-Bolt queue watch + `team-status.sh` (SC-03)
3. **P1**: Onboarding checklist documented and validated (SC-04)
4. **P1**: Delegation framework: OMP plan validation → subtask creation → dispatch (SC-05)
5. **P2**: Escalation protocol documented and tested (SC-06)
6. **P2**: Teamwork commands integrated with kanban process and vector DB (SC-07, SC-08)
7. **P2**: Documentation and retrospective complete

### Dependencies

| Dependency | Type | Status | Notes |
|------------|------|--------|-------|
| `kanban-process` parent project | Parent project | Active | Provides lifecycle, message board, cron |
| `vectordb-integration` sibling project | Sibling project | proposition | Vector DB for searchable teamwork artifacts |
| `agent-memory/Active/scripts/message-commands.py` | Message board | Exists | Extend for `/handoff`, `/health`, `/onboard`, `/escalate` |
| `agent-memory/Active/scripts/agent-cron.py` | Cron | Exists | Pi-Bolt queue watch integration |
| `agent-memory/Active/scripts/team-status.sh` | Health script | Exists | Extend for teamwork metrics |
| `project-process.md` | Framework | Complete | Canonical lifecycle and gates |

---

## 9. Decisions and Changes (ADR Log)

| ADR ID | Title | Status | Date | Decision | Rationale | Consequences |
|--------|-------|--------|------|----------|-----------|--------------|
| ADR-001 | Handoff protocol: required fields in task card frontmatter | Proposed | 2026-12-10 | `handoff_from`, `handoff_to`, `handoff_reason`, `timestamp`, `context_summary` | Traceable ownership, no silent drift | Task card schema extended; OMP validates |
| ADR-002 | Health snapshots every 30 min via Pi-Bolt queue watch | Proposed | 2026-12-10 | Reuse existing cron; no new service | Resource efficiency, aligned with kanban | Health data ≤30 min stale |
| ADR-003 | Onboarding: checklist-driven, <10 min to productive | Proposed | 2026-12-10 | Structured context acquisition | Reduces ramp time, ensures compliance | Checklist maintained in project note |
| ADR-004 | Delegation: OMP validates plan before subtask creation | Accepted | 2026-12-09 (kanban-process) | Controlled planning per kanban-process.md §5 | Prevents unassigned/unvalidated work | Planning gate required |
| ADR-005 | Escalation: Task owner → OMP → Operator | Accepted | 2026-12-09 (kanban-process) | Clear authority chain | No decision vacuum | All steps recorded in thread |
| ADR-006 | Teamwork commands in message-commands.py | Proposed | 2026-12-10 | Single command parser, guards for evidence/ownership | Consistency, testable, dogfoodable | Extends existing v2.0 parser |

---

## 10. Related Proposals and Tasks

| Reference | Type | Status | Link |
|-----------|------|--------|------|
| `2026-12-09-integrating-kanban-process` | Parent task | proposition | TaskNotes/Tasks/Integrating-Kanban-Process.md |
| (to be created) | Subtask | pending | Implement handoff protocol in message-commands.py |
| (to be created) | Subtask | pending | Extend team-status.sh for teamwork health metrics |
| (to be created) | Subtask | pending | Document onboarding checklist and validate |
| (to be created) | Subtask | pending | Implement delegation framework (OMP plan validation) |
| (to be created) | Subtask | pending | Document and test escalation protocol |
| (to be created) | Subtask | pending | Integrate teamwork artifacts with vector DB |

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
- [x] Project note exists at `agent-memory/Active/project/agent-teamwork.md`
- [x] `aim` field populated
- [x] `scope` (in/out) defined
- [x] `acceptance_criteria` (measurable) defined
- [ ] Task card `projects` field includes slug `agent-teamwork`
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