# Proposition Process

Purpose: Ensure every proposition is tied to a clearly defined project, and every project has one authoritative note stating its aim. This process makes proposals traceable from intake through planning, delivery, verification, and closure.

**Canonical project process:** This document covers proposition-specific rules. For the unified project lifecycle definition (stage sequence, gates, locations, goals, project note content, planning, and completion criteria), see the canonical [project-process.md](project-process.md) which supersedes this document for those topics.

---

## 1. Proposition intake and project association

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

## 2. Execution, blockers, and verification

The current subtask owner posts progress, questions, blockers, and handoffs in that task's shared message-board thread. Agents may collaborate directly in the thread; OMP coordinates the work and resolves cross-agent dependencies.

When blocked, the owner records what is unresolved, what they tried, what help or decision is needed, and a proposed next action. OMP may reclaim and reassign work if the owner cannot continue, misses an agreed checkpoint and does not respond to a follow-up, or the work remains blocked after the recovery loop. Reassignment must preserve existing work and evidence, maintain a non-empty `assignees` field, and keep `next_agent` different from all current assignees.

To submit a subtask for completion, its owner sets the subtask to `done` and posts `/done` with the deliverable, criteria addressed, checks performed, results, and limitations. OMP independently records each verification as criterion → evidence → result → reviewer. Missing, partial, or failed evidence triggers a finding and rework; the affected subtask returns to `in-progress`. An agent cannot verify its own work.

---

## 3. Parent-task transitions and closure

The parent-task gates are (from [project-process.md §7](project-process.md)):

- `proposition` → `planning`: Pi-Bolt, after intake and project-association checks.
- `planning` → `in-progress`: OMP, after plan approval, subtask creation, and delegation.
- `in-progress` → `verification`: OMP, when all subtasks have submitted completion claims and parent-level verification can begin.
- `verification` → `final-confirmation`: OMP, only when all subtask evidence passes and the combined result meets the parent's acceptance criteria.
- `final-confirmation` → `completed`: Operator approval only.

A failed verification returns affected work to `in-progress`; it does not count as completion. Automation may report blockers or prompt agents, but it must not bypass these gates or approve parent completion.

After OMP verifies a subtask, archive its card and preserve its thread. Archive the parent only after the operator moves it to `completed`. Update the project note's task links and, when appropriate, its outcomes or decisions.

---

## 4. Project health and review

Project health reporting should help people resolve issues, not create artificial "zero idle" guarantees. A report may identify:

- Propositions awaiting project association or intake decisions
- Projects without a clear aim or success criteria
- Tasks missing required fields or links
- Blocked tasks, their owners, and what is needed to proceed
- Missed task-specific checkpoints
- Work awaiting verification or operator approval

A health report does not change task status or assignment. A task is considered stalled when it has missed an agreed checkpoint or has no workable next action—not merely because a fixed number of minutes has passed.

---

## 5. Completion criteria for this process

The process is working when:

- Every accepted proposition links to an approved project note.
- Each active project note states a clear aim, scope, and success criteria.
- Plans and subtasks trace back to that aim and preserve its acceptance criteria.
- Each active task has an owner, a valid status, and a visible next action.
- Completion decisions are supported by recorded evidence and review.
- Project outcomes and decisions are reflected in the authoritative project note.

---

*See [project-process.md](project-process.md) for the complete project lifecycle framework, validation gate checklists, confusion prevention rules, and project note requirements.*