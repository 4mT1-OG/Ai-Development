# Project Lifecycle Process

**Single source of truth:** This document defines the complete lifecycle from proposition to completion. All agents MUST read this before acting.

---

## 1. Workflow Stages & Gates

| Stage | Entry Criteria | Exit Criteria | Owner |
|-------|---------------|---------------|-------|
| **Proposition** | Idea/proposal exists | Project doc created + linked in task card `projects` field | OMP |
| **Planning** | Project doc exists + proposition linked | Project doc has: aim, scope, acceptance criteria, subtasks, role assignments | Pi (lead) + OMP (validate) |
| **In-Progress** | Plan approved, subtasks assigned | All subtasks complete + evidence recorded in project doc | Pi-Bolt (impl) + Pi (design) |
| **Verification** | All subtasks marked complete | Evidence maps to acceptance criteria; no open blockers | OMP (gate) |
| **Final-Confirmation** | Verification passed | Operator signs off against project aim | Operator |
| **Done/Archived** | Operator approval | Project doc marked archived; task cards closed | OMP |

---

## 2. Project Document Requirements per Stage

### Proposition Stage
**Must exist before Planning:**
- Project document created at `agent-memory/Active/projects/<slug>.md`
- `aim`: one-sentence problem statement
- `proposition_ref`: link to originating issue/proposal
- `status: "proposition"`

**Updated by:** OMP creates; Operator may propose

### Planning Stage
**Must exist before In-Progress:**
- `aim`, `scope` (in/out), `acceptance_criteria` (measurable)
- `subtasks`: list with `id`, `description`, `assignee_role`, `depends_on`
- `role_assignments`: maps subtask → agent role (Pi/Pi-Bolt/OMP)
- `status: "planning"`

**Updated by:** Pi drafts; OMP validates gate

### In-Progress Stage
**Must exist before Verification:**
- `subtasks` updated with `status`, `evidence_ref`, `completed_at`
- `decisions`: log of design choices with rationale
- `blockers`: any open issues
- `status: "in-progress"`

**Updated by:** Assigned agents (Pi/Pi-Bolt) as they work; OMP for coordination decisions

### Verification Stage
**Must exist before Final-Confirmation:**
- `verification_report`: each acceptance criterion → evidence (file, test, output)
- `open_issues`: any gaps
- `status: "verification"`

**Updated by:** OMP compiles; agents provide evidence

### Final-Confirmation Stage
**Must exist before Done:**
- `operator_signoff`: name, timestamp, approval/notes
- `status: "final-confirmation"`

**Updated by:** Operator signs; OMP records

### Done/Archived
- `status: "done"` or `"archived"`
- `archived_at`, `archive_reason`

**Updated by:** OMP

---

## 3. Agent Responsibilities per Stage

| Stage | Pi (Research/Design) | Pi-Bolt (Implementation) | OMP (Coordination) | Operator (Governance) |
|-------|---------------------|-------------------------|-------------------|----------------------|
| **Proposition** | — | — | Create project doc; link task card | Propose/approve proposition |
| **Planning** | Draft plan, criteria, subtasks; define architecture | Review feasibility | Validate plan complete; approve gate | — |
| **In-Progress** | Design docs, API contracts, data models | Implement code, tests, file ops | Track progress; resolve blockers; update assignments | — |
| **Verification** | Provide design rationale evidence | Provide test results, build outputs | Compile verification report; gate check | — |
| **Final-Confirmation** | — | — | Present to Operator | Sign off against aim |
| **Done** | Archive design artifacts | Archive implementation artifacts | Close task cards; archive project doc | — |

**Key Rule:** Every agent reads the project doc BEFORE acting. If unclear → ask OMP.

---

## 4. Confusion Prevention Rules

1. **Every proposition MUST link to a project document**
   - Task card `projects` field = project doc slug
   - No orphan propositions

2. **Project document is the single source of truth for "aim"**
   - Not chat, not memory, not assumptions
   - If aim changes → Planning gate re-opened

3. **All agents read project doc before acting**
   - Pi reads before designing
   - Pi-Bolt reads before implementing
   - OMP reads before gating

4. **Changes to project doc require OMP approval**
   - `aim`, `scope`, `acceptance_criteria` changes = Planning gate
   - Subtask additions = OMP validates
   - Status transitions = OMP enforces gates

5. **Task cards must reference project via `projects` field**
   - Format: `projects: ["<slug>"]`
   - Enables traceability from task → project → evidence

---

## 5. Validation Gates (Checklists)

### Proposition Gate
- [ ] Project doc exists at `agent-memory/Active/projects/<slug>.md`
- [ ] `aim` field populated
- [ ] `proposition_ref` links to source
- [ ] Task card `projects` field includes slug
- [ ] Status = `"proposition"`

### Planning Gate
- [ ] `aim`, `scope`, `acceptance_criteria` defined
- [ ] `subtasks` list complete with assignee roles
- [ ] `role_assignments` cover all subtasks
- [ ] No circular dependencies in `depends_on`
- [ ] OMP approval recorded
- [ ] Status = `"planning"`

### In-Progress Gate
- [ ] All subtasks have assignee matching project roles
- [ ] No unassigned work
- [ ] Status = `"in-progress"`

### Verification Gate
- [ ] Every acceptance criterion has evidence in `verification_report`
- [ ] Evidence is concrete (file path, test output, screenshot)
- [ ] `open_issues` empty or documented with mitigation
- [ ] OMP sign-off recorded
- [ ] Status = `"verification"`

### Final-Confirmation Gate
- [ ] Operator reviewed verification report
- [ ] Operator sign-off recorded with timestamp
- [ ] Sign-off references project `aim`
- [ ] Status = `"final-confirmation"`

---

## Quick Reference: Status Transitions

```
proposition → planning → in-progress → verification → final-confirmation → done
     ↑           ↑            ↑              ↑                ↑
  OMP creates  Pi drafts   Agents work   OMP verifies   Operator signs   OMP archives
```

**Never skip a gate.** If a gate fails, revert to previous stage and fix.

---

## Project Document Template

```markdown
# Project: <slug>

**Status:** proposition | planning | in-progress | verification | final-confirmation | done
**Aim:** <one sentence>
**Proposition Ref:** <link>
**Created:** <ISO date>
**Updated:** <ISO date>

## Scope
**In:** ...
**Out:** ...

## Acceptance Criteria
1. <measurable criterion>
2. ...

## Subtasks
| ID | Description | Assignee Role | Depends On | Status | Evidence Ref |
|----|-------------|---------------|------------|--------|--------------|
| 1  | ...         | Pi-Bolt       | -          | todo   |              |

## Role Assignments
- Pi: <subtask IDs>
- Pi-Bolt: <subtask IDs>
- OMP: <subtask IDs>

## Decisions
- <date>: <decision> — <rationale>

## Blockers
- <date>: <blocker> — <status>

## Verification Report
| Criterion | Evidence | Pass/Fail |
|-----------|----------|-----------|
| 1         | <path>   | pass      |

## Operator Signoff
- **Name:** 
- **Timestamp:** 
- **Notes:** 

## Archive
- **Archived At:** 
- **Reason:** 
```

---

**Enforcement:** OMP rejects any task card or agent action that violates these rules. When in doubt, read this document and the project doc.