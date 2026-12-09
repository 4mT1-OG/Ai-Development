# Projects Process

Purpose: Ensure every proposition is tied to a clearly defined project, and every project has one authoritative note stating its aim. This process makes proposals traceable from intake through planning, delivery, verification, and closure.

Proposed location: `agent-memory/Active/project/projects-process.md`

**Canonical project process:** This document is a companion to the canonical [project-process.md](project-process.md), which supersedes it for the unified project lifecycle definition (stage sequence, gates, and locations).

## 1. Goals and governing rules

The process has five goals:

1. No orphaned propositions. Every accepted proposition must reference at least one project in its `projects` field.
2. Clear project aims. Every project has an authoritative project note that explains its aim, scope, and success criteria.
3. Traceable decisions. A proposal, its task cards, its message thread, and the project note link to one another.
4. Controlled planning and delegation. Pi-agent prepares plans; OMP validates them, creates subtask cards, and coordinates delegation.
5. Evidence-based completion. Agents submit evidence; OMP verifies it; only the operator approves final completion of a parent task.

The project note is authoritative for the project's aim. A proposal or task card may add detail, but must not silently redefine or contradict that aim. The task card tracks work and status; its message thread records coordination. Neither replaces the project note.

## 2. Information model and location

|Record|Purpose|Location|
|---|---|---|
|Project note|Authoritative project aim, scope, success criteria, decisions, and links to work|`agent-memory/Active/project/<project-slug>.md`|
|Proposal|Incoming idea or request awaiting intake and project association|`agent-memory/Active/proposals/`|
|Parent task card|Accepted work with a project link, plan, status, and subtask references|`TaskNotes/Tasks/`|
|Subtask card|Separately assigned unit of work with its own status, owner, dependency, and evidence|`TaskNotes/Tasks/`|
|Message-board thread|Coordination and evidence record for one task|One thread per task ID|

Use stable IDs and canonical project links. Every parent task and subtask must include the relevant project in `projects`. If work affects multiple projects, identify the primary project first and list other affected projects as additional links.

## 3. Project note: required content

Create a project note before accepting work into that project. Keep its aim specific enough that agents can determine whether a proposal belongs there.

Each project note should include:

- Project name and ID
- Aim: The outcome the project exists to achieve, including who or what benefits
- Problem or opportunity: Why the project is needed
- Success criteria: Observable results that indicate the aim has been met
- Scope: What work belongs in the project
- Out of scope: What work does not belong
- Constraints and assumptions
- Operator or decision owner
- Current priorities and known dependencies
- Decisions and changes: Dated, with the decision-maker and rationale
- Related proposals and tasks: Links to their records and task IDs
- Project lifecycle: For example, proposed, active, paused, or closed; keep this separate from task statuses

The operator approves the project aim and any material change to it. Pi-Bolt may create or maintain links and file metadata, but must not change the aim on its own. OMP checks that plans and acceptance criteria remain aligned with the project note.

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

## 5. Planning, validation, and delegation

1. Pi-agent plans: Using `/goal`, Pi-agent turns the project aim and proposal into an objective, acceptance criteria, and atomic subtasks. The plan must preserve the parent task's criteria; it may clarify them but must not silently omit or weaken them.
2. OMP validates: OMP checks alignment with the project note, completeness of the criteria, subtask boundaries, ownership, dependencies, and whether the work can be verified.
3. Revision loop: If the plan is incomplete or misaligned, OMP identifies the specific gap and returns it to Pi-agent. The parent stays in `planning` until OMP confirms the plan.
4. Subtask creation: After plan confirmation, OMP creates linked subtask cards, validates their required fields and IDs, and records dependencies.
5. Delegation: OMP assigns each subtask to one current owner and dispatches only work whose dependencies are satisfied. Independent, ready subtasks may proceed in parallel.

If a proposal's aim or success criteria need to change, OMP requests an operator decision rather than changing them unilaterally.

## 6. Execution, blockers, and verification

The current subtask owner posts progress, questions, blockers, and handoffs in that task's shared message-board thread. Agents may collaborate directly in the thread; OMP coordinates the work and resolves cross-agent dependencies.

When blocked, the owner records what is unresolved, what they tried, what help or decision is needed, and a proposed next action. OMP may reclaim and reassign work if the owner cannot continue, misses an agreed checkpoint and does not respond to a follow-up, or the work remains blocked after the recovery loop. Reassignment must preserve existing work and evidence, maintain a non-empty `assignees` field, and keep `next_agent` different from all current assignees.

To submit a subtask for completion, its owner sets the subtask to `done` and posts `/done` with the deliverable, criteria addressed, checks performed, results, and limitations. OMP independently records each verification as criterion → evidence → result → reviewer. Missing, partial, or failed evidence triggers a finding and rework; the affected subtask returns to `in-progress`. An agent cannot verify its own work.

## 7. Parent-task transitions and closure

The parent-task gates are:

- `proposition` → `planning`: Pi-Bolt, after intake and project-association checks.
- `planning` → `in-progress`: OMP, after plan approval, subtask creation, and delegation.
- `in-progress` → `verification`: OMP, when all subtasks have submitted completion claims and parent-level verification can begin.
- `verification` → `final-confirmation`: OMP, only when all subtask evidence passes and the combined result meets the parent's acceptance criteria.
- `final-confirmation` → `completed`: Operator approval only.

A failed verification returns affected work to `in-progress`; it does not count as completion. Automation may report blockers or prompt agents, but it must not bypass these gates or approve parent completion.

After OMP verifies a subtask, archive its card and preserve its thread. Archive the parent only after the operator moves it to `completed`. Update the project note's task links and, when appropriate, its outcomes or decisions.

## 8. Project health and review

Project health reporting should help people resolve issues, not create artificial "zero idle" guarantees. A report may identify:

- Propositions awaiting project association or intake decisions
- Projects without a clear aim or success criteria
- Tasks missing required fields or links
- Blocked tasks, their owners, and what is needed to proceed
- Missed task-specific checkpoints
- Work awaiting verification or operator approval

A health report does not change task status or assignment. A task is considered stalled when it has missed an agreed checkpoint or has no workable next action—not merely because a fixed number of minutes has passed.

## 10. Completion criteria for this process

The process is working when:

- Every accepted proposition links to an approved project note.
- Each active project note states a clear aim, scope, and success criteria.
- Plans and subtasks trace back to that aim and preserve its acceptance criteria.
- Each active task has an owner, a valid status, and a visible next action.
- Completion decisions are supported by recorded evidence and review.
- Project outcomes and decisions are reflected in the authoritative project note.

