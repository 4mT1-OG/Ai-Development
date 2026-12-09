# Project Process Framework

**Purpose:** General project lifecycle framework — the process for managing any project from proposition to completion.

**Source:** `agent-memory/References/processes/project-process.md` (canonical)

**Key Definitions for Agents:**

## 1. Five Goals (The "Why")
1. **No orphaned propositions.** Every accepted proposition must reference at least one project note in its `projects` field.
2. **Clear project aims.** Every project has one authoritative project note that explains its aim, scope, and success criteria.
3. **Traceable decisions.** A proposal, its task cards, its message thread, and the project note link to one another.
4. **Controlled planning and delegation.** Pi-agent prepares plans; OMP validates, creates subtask cards, and coordinates delegation.
5. **Evidence-based completion.** Agents submit evidence; OMP verifies; only the operator approves final completion of a parent task.

## 2. Six Lifecycle Stages (The "What")
| Stage | Entry Criteria | Exit Criteria | Owner |
|-------|---------------|---------------|-------|
| **proposition** | Idea/proposal exists | Project doc created + linked in task card `projects` field | OMP |
| **planning** | Project doc exists + proposition linked | Project doc has: aim, scope, acceptance criteria, subtasks, role assignments | Pi (lead) + OMP (validate) |
| **in-progress** | Plan approved, subtasks assigned | All subtasks complete + evidence recorded in project doc | Pi-Bolt (impl) + Pi (design) |
| **verification** | All subtasks marked complete | Evidence maps to acceptance criteria; no open blockers | OMP (gate) |
| **final-confirmation** | Verification passed | Operator signs off against project aim | Operator |
| **done** | Operator approval | Project doc marked done/archived; task cards closed | OMP |

## 3. Five Confusion Prevention Rules (The "How")
1. **Every proposition MUST link to a project note** — Task card `projects` field = project note slug; No orphan propositions
2. **The project note is the single source of truth for "aim"** — Not chat, not memory, not assumptions. If aim changes → planning gate re-opened
3. **All agents read the project note before acting** — Pi reads before designing; Pi-Bolt reads before implementing; OMP reads before gating
4. **Changes to the project note require OMP approval** — `aim`, `scope`, `acceptance_criteria` changes = planning gate re-opened; Subtask additions = OMP validates; Status transitions = OMP enforces gates
5. **Task cards must reference the project via the `projects` field** — Format: `projects: ["<slug>"]`; Enables traceability from task → project → evidence

## 6. Eleven Validation Gates Checklists
Proposition Gate → Planning Gate → In-Progress Gate → Verification Gate → Final-Confirmation Gate → Done/Archived Gate

**Key assertion:** Every accepted proposition links to an approved project note. Each active project note states a clear aim, scope, and success criteria. Plans and subtasks trace back to that aim and preserve its acceptance criteria.

## When Process Is Working
- Every accepted proposition links to an approved project note.
- Each active project note states a clear aim, scope, and success criteria.
- Plans and subtasks trace back to that aim and preserve its acceptance criteria.
- Each active task has an owner, a valid status, and a visible next action.
- Completion decisions are supported by recorded evidence and review.
- Project outcomes and decisions are reflected in the authoritative project note.

---

**Operational copy:** `agent-memory/Active/projects/PROCESS.md` (legacy, for reference only). This canonical document supersedes it.

**Single source of truth:** `agent-memory/References/processes/project-process.md`