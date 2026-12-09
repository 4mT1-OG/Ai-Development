# Project Process (Canonical)

**Single source of truth:** This document defines the complete project lifecycle from proposition to completion. All agents MUST read this before acting.

**Canonical location for project notes:** `agent-memory/Active/project/<project-slug>.md`

**Operational copy (legacy):** `agent-memory/Active/projects/PROCESS.md` — kept for reference; differences are logged in §10.

**Related docs:** [projects-process.md](projects-process.md) (companion process), [kanban-process.md](kanban-process.md), [message-board.md](message-board.md), [vectordb-process.md](vectordb-process.md)

---

## 1. Goals and governing rules

The process has five goals:

1. No orphaned propositions. Every accepted proposition must reference at least one project note in its `projects` field.
2. Clear project aims. Every project has one authoritative project note that explains its aim, scope, and success criteria.
3. Traceable decisions. A proposal, its task cards, its message thread, and the project note link to one another.
4. Controlled planning and delegation. Pi-agent prepares plans; OMP validates, creates subtask cards, and coordinates delegation.
5. Evidence-based completion. Agents submit evidence; OMP verifies; only the operator approves final completion of a parent task.

The project note is authoritative for the project's aim. A proposal or task card may add detail, but must not silently redefine or contradict that aim. The task card tracks work and status; its message thread records coordination. Neither replaces the project note.

---

## 2. Information model and location

| Record | Purpose | Location (canonical) |
|---|---|---|
| Project note | Authoritative project aim, scope, success criteria, decisions, and links to work | `agent-memory/Active/project/<project-slug>.md` |
| Proposal | Incoming idea or request awaiting intake and project association | `agent-memory/Active/proposals/` |
| Parent task card | Accepted work with a project link, plan, status, and subtask references | `TaskNotes/Tasks/` |
| Subtask card | Separately assigned unit of work with its own status, owner, dependency, and evidence | `TaskNotes/Tasks/` |
| Message-board thread | Coordination and evidence record for one task | One thread per task ID |

Use stable IDs and canonical project links. Every parent task and subtask must include the relevant project in `projects`. If work affects multiple projects, identify the primary project first and list other affected projects as additional links.

---

## 3. Project note: required content

Create a project note before accepting work into that project. Keep its aim specific enough that agents can determine whether a proposal belongs there.

Each project note must include:

- Project name and ID
- Aim: The outcome the project exists to achieve, including who or what benefits
- Problem or opportunity: Why the project is needed
- Success criteria: Observable results that indicate the aim has been met
- Scope: What work belongs in the project (in/out)
- Out of scope: What work does not belong
- Constraints and assumptions
- Operator or decision owner
- Current priorities and known dependencies
- Decisions and changes: Dated, with the decision-maker and rationale
- Related proposals and tasks: Links to their records and task IDs
- Project lifecycle: proposed, active, paused, closed (keep separate from task statuses)

The operator approves the project aim and any material change to it. Pi-Bolt may create or maintain links and file metadata, but must not change the aim on its own. OMP checks that plans and acceptance criteria remain aligned with the project note.

---

## 4. Proposition intake and project association

### Step 1: Submit the proposition

The proposer places the proposal in `agent-memory/Active/proposals/`. It should state the requested outcome, the reason for the work, and any known project link. A missing project link does not make the proposal an orphaned task: it means intake must establish the link before planning starts.

### Step 2: Pi-Bolt performs intake

Pi-Bolt checks that the proposal is readable, identifies its intended outcome, searches for duplicates, and checks for an existing project whose aim matches the work. Pi-Bolt records the proposal's source and the result of the duplicate check.

Pi-Bolt does not decide a new project's aim. If no suitable project exists, it flags the proposal for project definition and operator approval.

### Step 3: Associate or establish the project

- Existing project: Link the proposal to the project note and confirm that its aim fits the project scope.
- Potentially new project: Prepare a proposed project note for operator review. Do not start planning against an unapproved project aim.
- Cross-project proposal: Identify a primary project and link affected projects. Ask the operator to resolve conflicting aims or priorities.
- Duplicate or out-of-scope proposal: Link it to the related record or project, explain the disposition, and do not create duplicate work.

Once intake checks pass and the project association is clear, Pi-Bolt creates or updates the parent task card in `proposition`, then moves it to `planning` and assigns Pi-agent.

---

## 5. Planning, validation, and delegation

1. Pi-agent plans: Using `/goal`, Pi-agent turns the project aim and proposal into an objective, acceptance criteria, and atomic subtasks. The plan must preserve the parent task's criteria; it may clarify them but must not silently omit or weaken them.
2. OMP validates: OMP checks alignment with the project note, completeness of the criteria, subtask boundaries, ownership, dependencies, and whether the work can be verified.
3. Revision loop: If the plan is incomplete or misaligned, OMP identifies the specific gap and returns it to Pi-agent. The parent stays in `planning` until OMP confirms the plan.
4. Subtask creation: After plan confirmation, OMP creates linked subtask cards, validates their required fields and IDs, and records dependencies.
5. Delegation: OMP assigns each subtask to one current owner and dispatches only work whose dependencies are satisfied. Independent, ready subtasks may proceed in parallel.

If a proposal's aim or success criteria need to change, OMP requests an operator decision rather than changing them unilaterally.

---

## 6. Project lifecycle stages

| Stage | Entry Criteria | Exit Criteria | Owner |
|-------|---------------|---------------|-------|
| **proposition** | Idea/proposal exists | Project doc created + linked in task card `projects` field | OMP |
| **planning** | Project doc exists + proposition linked | Project doc has: aim, scope, acceptance criteria, subtasks, role assignments | Pi (lead) + OMP (validate) |
| **in-progress** | Plan approved, subtasks assigned | All subtasks complete + evidence recorded in project doc | Pi-Bolt (impl) + Pi (design) |
| **verification** | All subtasks marked complete | Evidence maps to acceptance criteria; no open blockers | OMP (gate) |
| **final-confirmation** | Verification passed | Operator signs off against project aim | Operator |
| **done** | Operator approval | Project doc marked done/archived; task cards closed | OMP |

## 7. Stage transitions (gates)

```
proposition → planning → in-progress → verification → final-confirmation → done
     ↑           ↑            ↑              ↑                ↑
  OMP creates  Pi drafts   Agents work   OMP verifies   Operator signs   OMP archives
```

**Never skip a gate.** If a gate fails, revert to the previous stage and fix.

Transition rules (from [projects-process.md §7](projects-process.md)):

- `proposition` → `planning`: Pi-Bolt, after intake and project-association checks.
- `planning` → `in-progress`: OMP, after plan approval, subtask creation, and delegation.
- `in-progress` → `verification`: OMP, when all subtasks have submitted completion claims and parent-level verification can begin.
- `verification` → `final-confirmation`: OMP, only when all subtask evidence passes and the combined result meets the project's acceptance criteria.
- `final-confirmation` → `done`: Operator approval only.

A failed verification returns affected work to `in-progress`; it does not count as completion. Automation may report blockers or prompt agents, but it must not bypass these gates or approve parent completion.

After OMP verifies a subtask, archive its card and preserve its thread. Archive the parent only after the operator moves it to `done`. Update the project note's task links and, when appropriate, its outcomes or decisions.

---

## 8. Confusion prevention rules

1. **Every proposition MUST link to a project note**
   - Task card `projects` field = project note slug
   - No orphan propositions
2. **The project note is the single source of truth for "aim"**
   - Not chat, not memory, not assumptions
   - If aim changes → planning gate re-opened
3. **All agents read the project note before acting**
   - Pi reads before designing
   - Pi-Bolt reads before implementing
   - OMP reads before gating
4. **Changes to the project note require OMP approval**
   - `aim`, `scope`, `acceptance_criteria` changes = planning gate re-opened
   - Subtask additions = OMP validates
   - Status transitions = OMP enforces gates
5. **Task cards must reference the project via the `projects` field**
   - Format: `projects: ["<slug>"]`
   - Enables traceability from task → project → evidence

---

## 9. Validation gates (checklists)

### Proposition Gate
- [ ] Project note exists at `agent-memory/Active/project/<slug>.md`
- [ ] `aim` field populated
- [ ] `scope` (in/out) defined
- [ ] `acceptance_criteria` (measurable) defined
- [ ] Task card `projects` field includes slug
- [ ] Status = `proposition`

### Planning Gate
- [ ] Project note has: aim, scope, acceptance criteria, subtasks, role assignments
- [ ] Subtasks complete with assignee roles and dependencies
- [ ] No circular dependencies
- [ ] OMP approval recorded
- [ ] Status = `planning`

### In-Progress Gate
- [ ] All subtasks have assignee matching project roles
- [ ] No unassigned work
- [ ] Status = `in-progress`

### Verification Gate
- [ ] Every acceptance criterion has evidence in the verification report
- [ ] Evidence is concrete (file path, test output, screenshot)
- [ ] `open_issues` empty or documented with mitigation
- [ ] OMP sign-off recorded
- [ ] Status = `verification`

### Final-Confirmation Gate
- [ ] Operator reviewed the verification report
- [ ] Operator sign-off recorded with timestamp
- [ ] Sign-off references project `aim`
- [ ] Status = `final-confirmation`

### Done/Archived Gate
- [ ] Operator approval recorded
- [ ] Project note status = `done`/`archived`
- [ ] Task cards closed
- [ ] Status = `done`

---

## 10. Overlap with the operational process (legacy)

This section records the differences found between this canonical process and the legacy operational copy at `agent-memory/Active/projects/PROCESS.md`.

### 10.1 Stage naming

- Canonical uses final stage name `done` (matches task status vocabulary).
- Legacy uses `done` in the transition diagram but `Done/Archived` as the stage label.
- Overlap: stage names proposition, planning, in-progress, verification, final-confirmation are shared and consistent.

### 10.2 Project note location

- Canonical: `agent-memory/Active/project/<project-slug>.md`
- Legacy: `agent-memory/Active/projects/<slug>.md`
- Conflict: the two paths differ; the canonical path is authoritative.

### 10.3 Subtask field vocabulary

- Canonical: subtask cards follow the task-card subtask schema (id, title, assignees, next_agent, depends_on, criteria, status).
- Legacy: subtasks use a table schema (ID, Description, Assignee Role, Depends On, Status, Evidence Ref).
- Overlap: the concepts "subtask", "assignee", "depends_on", "status", "evidence" appear in both; the field names differ.

---

## 11. Completion criteria for this process

The process is working when:

- Every accepted proposition links to an approved project note.
- Each active project note states a clear aim, scope, and success criteria.
- Plans and subtasks trace back to that aim and preserve its acceptance criteria.
- Each active task has an owner, a valid status, and a visible next action.
- Completion decisions are supported by recorded evidence and review.
- Project outcomes and decisions are reflected in the authoritative project note.

---

*Operational copy: [agent-memory/Active/projects/PROCESS.md](../projects/PROCESS.md). This canonical document supersedes it.*