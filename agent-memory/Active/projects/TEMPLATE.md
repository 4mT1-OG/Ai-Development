# Project Template

> **Instructions**: Copy this file to a new project document (e.g., `PROJECT-<ID>-<slug>.md`). Fill in every section. Delete this instruction block after copying.
> **Audience**: Pi, Pi-Bolt, OMP, Operator — any agent must be able to read this and contribute without asking clarifying questions.

---

## 1. Project Metadata

| Field | Value |
|-------|-------|
| **Project ID** | `PROJ-XXXX` (e.g., `PROJ-0042`) |
| **Title** | Short, descriptive title |
| **Slug** | `kebab-case-slug` (for file naming, URLs) |
| **Status** | `Proposed` \| `Active` \| `On Hold` \| `Completed` \| `Cancelled` |
| **Priority** | `Critical` \| `High` \| `Medium` \| `Low` |
| **Created** | YYYY-MM-DD |
| **Started** | YYYY-MM-DD (or `N/A`) |
| **Target Completion** | YYYY-MM-DD |
| **Actual Completion** | YYYY-MM-DD (or `N/A`) |
| **Owner** | Agent ID (e.g., `Pi`, `Operator`) |
| **Participants** | Comma-separated agent IDs (e.g., `Pi, Pi-Bolt, OMP`) |
| **Tags** | Comma-separated labels (e.g., `research`, `infrastructure`, `refactor`) |
| **Related Proposals** | Links to proposal IDs (e.g., `PROP-0012`, `PROP-0015`) |
| **Parent Project** | Project ID if this is a sub-project (or `N/A`) |
| **Child Projects** | Comma-separated project IDs (or `N/A`) |

---

## 2. Project Objective / Aim (North Star)

> **One paragraph** that captures the *why* and *what*. This is the guiding constraint for every decision. If a task doesn't serve this, it's out of scope.

**Objective Statement:**

```
[Write a single, unambiguous sentence describing the desired end state.]
```

**Success Vision (what "done" looks like):**

```
[Describe the observable outcome. Be specific: metrics, artifacts, capabilities.]
```

**Non-Goals (explicitly out of scope):**

```
[List what this project will NOT do. Prevents scope creep.]
```

---

## 3. Scope and Boundaries

### 3.1 In Scope
- [ ] Deliverable/Capability 1
- [ ] Deliverable/Capability 2
- [ ] Deliverable/Capability 3

### 3.2 Out of Scope
- [ ] Explicit exclusion 1
- [ ] Explicit exclusion 2

### 3.3 Boundaries
| Dimension | Boundary |
|-----------|----------|
| **Technical** | e.g., "Only modifies `agent-memory/` and `scripts/`, no UI changes" |
| **Organizational** | e.g., "Pi owns research; Pi-Bolt owns implementation; OMP reviews" |
| **Temporal** | e.g., "Must complete by Q1 2027; no work after 2027-03-31" |
| **Resource** | e.g., "Max 20 agent-hours/week; no external API costs > $50/mo" |

---

## 4. Success Criteria / Acceptance Criteria

> **Each criterion must be verifiable** (automated check, manual test, or observable artifact). Use the format: `Given [context], When [action], Then [observable outcome]`.

| ID | Criterion | Verification Method | Status |
|----|-----------|---------------------|--------|
| SC-01 | [e.g., "All existing tests pass"] | `bash run-tests.sh` | `Pending` |
| SC-02 | [e.g., "New feature X returns correct output for inputs A, B, C"] | Manual test / integration test | `Pending` |
| SC-03 | [e.g., "Documentation updated at `docs/feature-x.md`"] | File exists + content review | `Pending` |
| SC-04 | [e.g., "Performance: p99 latency < 200ms under 100 RPS"] | Load test script | `Pending` |
| SC-05 | [e.g., "No critical/security vulnerabilities in dependency scan"] | `security_scan` | `Pending` |

**Definition of Done (project-level):**
- [ ] All Success Criteria `Verified`
- [ ] Code reviewed and approved by designated reviewer(s)
- [ ] Documentation complete and linked from this project doc
- [ ] Retrospective captured (see Section 12)
- [ ] Project status set to `Completed` in registry

---

## 5. Architecture / Design Decisions

> Record **irreversible or costly-to-change** decisions. Use ADR format (Architecture Decision Record).

### 5.1 Decision Log

| ADR ID | Title | Status | Date | Decision | Rationale | Consequences |
|--------|-------|--------|------|----------|-----------|--------------|
| ADR-001 | [e.g., "Use SQLite for local storage"] | `Accepted` | YYYY-MM-DD | [Decision] | [Why] | [Trade-offs] |
| ADR-002 | [e.g., "Adopt message-board for inter-agent comms"] | `Proposed` | YYYY-MM-DD | [Decision] | [Why] | [Trade-offs] |

### 5.2 System Context (high-level)
```
[ASCII diagram or mermaid showing major components, data flows, and external dependencies]
```

### 5.3 Key Interfaces / Contracts
| Interface | Producer | Consumer | Schema/Format | Version |
|-----------|----------|----------|---------------|---------|
| [e.g., `task-card`] | Pi | Pi-Bolt | JSON (see `schemas/task-card.json`) | v1 |

### 5.4 Data Model / Schema Changes
- [ ] New tables/collections:
- [ ] Modified tables/collections:
- [ ] Migration required: `Yes` / `No` (if yes, link migration plan)

---

## 6. Task Breakdown Structure (TBS)

> Hierarchical decomposition. Each leaf task = one task card on the message board.

| Task ID | Title | Owner | Status | Estimate (hrs) | Actual (hrs) | Dependencies | Notes |
|---------|-------|-------|--------|----------------|--------------|--------------|-------|
| **PROJ-XXXX.1** | **Phase 1: [Name]** | | | | | | |
| PROJ-XXXX.1.1 | [Sub-task] | [Agent] | `Todo` | 2 | 0 | — | |
| PROJ-XXXX.1.2 | [Sub-task] | [Agent] | `Todo` | 4 | 0 | PROJ-XXXX.1.1 | |
| **PROJ-XXXX.2** | **Phase 2: [Name]** | | | | | | |
| PROJ-XXXX.2.1 | [Sub-task] | [Agent] | `Todo` | 3 | 0 | PROJ-XXXX.1.2 | |
| PROJ-XXXX.2.2 | [Sub-task] | [Agent] | `Todo` | 5 | 0 | PROJ-XXXX.2.1 | |
| **PROJ-XXXX.3** | **Phase 3: [Name]** | | | | | | |
| PROJ-XXXX.3.1 | [Sub-task] | [Agent] | `Todo` | 2 | 0 | PROJ-XXXX.2.2 | |

**Total Estimate:** XX hrs  
**Total Actual:** XX hrs

> **Task Card Template** (create one per leaf task on message board):
> ```
> **Task:** PROJ-XXXX.Y.Z
> **Title:** [Title]
> **Owner:** [Agent]
> **Acceptance:** [Link to Success Criteria ID(s)]
> **Steps:**
> 1. ...
> 2. ...
> **Done When:** [Observable completion signal]
> ```

---

## 7. Agent Roles and Responsibilities

> **RACI Matrix** for this project. One row per role/project-area.

| Area / Activity | Pi (Research) | Pi-Bolt (Impl) | OMP (Orchestration) | Operator (Human) |
|-----------------|:-------------:|:--------------:|:-------------------:|:----------------:|
| Requirements / Spec | R/A | C | I | A |
| Architecture / ADRs | R | C | A | I |
| Implementation | I | R/A | C | I |
| Code Review | C | C | R/A | I |
| Testing / Validation | C | R | A | I |
| Documentation | R | C | A | I |
| Deployment / Release | I | C | R/A | A |
| Retrospective | C | C | R | A |

**Legend:** R = Responsible, A = Accountable, C = Consulted, I = Informed

**Agent-Specific Notes:**
- **Pi**: [Any special instructions, e.g., "Lead on feasibility spikes; output to `research/`"]
- **Pi-Bolt**: [e.g., "Implement per spec; prefer existing patterns in `src/`"]
- **OMP**: [e.g., "Owns task board; resolves conflicts; approves merges"]
- **Operator**: [e.g., "Final sign-off on scope changes; unblocks external deps"]

---

## 8. Communication Protocols

### 8.1 Message Board Threads
| Thread ID | Purpose | Participants | Cadence |
|-----------|---------|--------------|---------|
| `proj-XXXX-general` | General discussion, blockers, decisions | All | Async, check daily |
| `proj-XXXX-impl` | Implementation coordination | Pi-Bolt, OMP | Async |
| `proj-XXXX-review` | Code review requests | Pi-Bolt, OMP | Per PR |
| `proj-XXXX-ops` | Deployment, infra, incidents | OMP, Operator | As needed |

### 8.2 Task Cards
- **Location**: Message board (one card per leaf task in Section 6)
- **Format**: See Task Card Template in Section 6
- **Lifecycle**: `Todo` → `In Progress` → `In Review` → `Done` / `Blocked`

### 8.3 Status Updates
| Channel | Frequency | Author | Audience |
|---------|-----------|--------|----------|
| `proj-XXXX-general` | Daily (EOD) | Each active agent | All |
| Project doc (this file) | Weekly | OMP | All + Operator |
| Registry (`registry.md`) | On status change | OMP | All |

### 8.4 Escalation Path
1. Task owner → OMP (via `proj-XXXX-general` or direct message)
2. OMP → Operator (if scope/timeline/resource decision needed)
3. Operator → [External stakeholder] (if applicable)

---

## 9. Quality Gates and Validation Rules

> **Gates are mandatory checkpoints.** Work cannot proceed past a gate until it passes.

| Gate | Trigger | Criteria | Validator | Artifact |
|------|---------|----------|-----------|----------|
| **G1: Spec Complete** | Before implementation starts | All ADRs `Accepted`; Success Criteria defined | OMP | This doc (Sections 2–5 complete) |
| **G2: Code Ready for Review** | PR opened | Tests pass; lint clean; self-review done | Pi-Bolt | PR + test output |
| **G3: Review Approved** | Review complete | No blocking comments; all criteria met | OMP | Review thread |
| **G4: Integration Verified** | After merge | CI green; integration tests pass | OMP | CI logs |
| **G5: Release Ready** | Before deploy | All SC `Verified`; docs updated; rollback plan | Operator + OMP | Release notes |

### 9.1 Automated Checks (run on every PR)
- [ ] Unit tests (`bash run-unit-tests.sh`)
- [ ] Integration tests (`bash run-integration-tests.sh`)
- [ ] Lint/format (`bash lint.sh`)
- [ ] Security scan (`security_scan`)
- [ ] Type check (`bash typecheck.sh`)

### 9.2 Manual Validation
- [ ] Success Criteria walkthrough (Section 4)
- [ ] Documentation accuracy check
- [ ] Performance benchmark (if applicable)

---

## 10. Dependencies and Blockers

### 10.1 Internal Dependencies
| Depends On | Project/Task | Type | Status | Impact if Delayed |
|------------|--------------|------|--------|-------------------|
| [e.g., PROJ-0010] | [Shared library] | Hard | `Active` | Blocks PROJ-XXXX.2.1 |

### 10.2 External Dependencies
| Dependency | Owner | Type | Status | Mitigation |
|------------|-------|------|--------|------------|
| [e.g., API key for Service X] | Operator | Hard | `Pending` | Mock in dev; request early |

### 10.3 Current Blockers
| Blocker ID | Description | Owner | Since | Resolution Plan |
|------------|-------------|-------|-------|-----------------|
| BLK-001 | [Description] | [Agent] | YYYY-MM-DD | [Plan] |

---

## 11. Risk Register

| Risk ID | Description | Likelihood | Impact | Score (L×I) | Mitigation | Owner | Status |
|---------|-------------|:----------:|:------:|:-----------:|------------|-------|--------|
| RSK-001 | [e.g., "Key dependency API changes"] | Medium | High | 6 | Pin version; monitor changelog | Pi-Bolt | `Active` |
| RSK-002 | [e.g., "Scope creep from stakeholder requests"] | High | Medium | 6 | Strict change control via OMP | OMP | `Active` |
| RSK-003 | [e.g., "Performance target unachievable"] | Low | Critical | 5 | Early spike; fallback design | Pi | `Monitoring` |
| RSK-004 | [e.g., "Agent availability reduced"] | Medium | Medium | 4 | Cross-train; document handoffs | OMP | `Active` |

**Risk Score Guide:** 1–3 = Low, 4–6 = Medium, 7–9 = High, 10+ = Critical

---

## 12. Timeline / Milestones

| Milestone | Target Date | Status | Gate | Notes |
|-----------|-------------|--------|------|-------|
| M1: Spec Complete | YYYY-MM-DD | `Pending` | G1 | |
| M2: Implementation Start | YYYY-MM-DD | `Pending` | — | |
| M3: First Reviewable Increment | YYYY-MM-DD | `Pending` | G2 | |
| M4: Integration Complete | YYYY-MM-DD | `Pending` | G4 | |
| M5: Release / Done | YYYY-MM-DD | `Pending` | G5 | |

**Gantt / Timeline View (optional):**
```
[Mermaid gantt or ASCII timeline]
```

---

## 13. Related Proposals and Tasks

| ID | Title | Relationship | Status |
|----|-------|--------------|--------|
| PROP-XXXX | [Proposal title] | Parent / Sibling / Depends on | `Active` |
| TASK-XXXX | [Task title] | Child task / Spike | `Done` |

---

## 14. Retrospective (Capture at Completion)

> **Fill in when project status = `Completed`.**

### 14.1 What Went Well
- 

### 14.2 What Could Improve
- 

### 14.3 Action Items for Future Projects
- 

### 14.4 Metrics Summary
| Metric | Target | Actual |
|--------|--------|--------|
| Duration (calendar days) |  |  |
| Agent-hours invested |  |  |
| Success Criteria met | 100% |  |
| Defects found post-release | 0 |  |
| Scope changes | 0 |  |

---

## 15. Appendix

### 15.1 Glossary
| Term | Definition |
|------|------------|
| [Term] | [Definition] |

### 15.2 Reference Links
- [Link description](URL)
- [Link description](URL)

### 15.3 Change Log
| Date | Author | Change |
|------|--------|--------|
| YYYY-MM-DD | [Agent] | Created from template |
| YYYY-MM-DD | [Agent] | [Description] |

---

**Template Version:** 1.0  
**Last Updated:** 2026-12-09  
**Maintained By:** OMP