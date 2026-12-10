---
title: Kanban Process - Permanent Operating Procedure
date: 2026-12-09
status: active
owner: omp
version: 5.1
supersedes: 5.0
---

# Kanban Process v5.0 - Permanent Operating Procedure

This document defines the canonical Kanban process for the AiResearch agent team.
**All agents must follow this process.** It supersedes all prior versions.

**Core Aim:** Zero idle time — continuous flow from proposition to done with clear evidence gates.
**Design Principle:** Notification-first, write-second. Automation nudges; agents write cards.

**Revision v5.1 (2026-12-10):** the team is exactly three agents — **OMP** (Exec / Final Judge), **Pi** (Planner / Synthesis), **Pi-Bolt** (Vault Executor / Verifier). Operator's approval and project-aim duties moved to OMP; OpenCode's execution duties moved to OMP. No coding-agent CLI (OpenCode, Freebuff, Kilo Code, Aider, or similar) is a standing team member; one may only be used ad hoc as a tool on explicit user request.

---

## 1. Task Schema (Essential Fields Only)

### Required Fields on Task Cards

| Field | Required | Description |
|---|---|---|
| `id` | Yes | Unique task identifier (e.g., `20261209-fix-message-board`) |
| `title` | Yes | Human-readable title |
| `status` | Yes | One of: `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` |
| `priority` | Yes | `high` / `normal` / `low` |
| `projects` | Yes | List of project links (e.g., `[[Agent-Skill-Workflow-Program]]`) - main objective |
| `assignees` | Yes | List of agents **currently responsible** (never empty, never same as `next_agent`) |
| `next_agent` | Yes | Agent who takes over **next** (different from current assignees) |
| `tags` | Yes | Includes `task` (for TaskNotes Kanban) + category tags |
| `subtasks` | In planning | List of atomic subtasks with `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status` |
| `depends_on` | Optional | List of task_ids this task depends on |
| `dateCreated` | Yes | ISO timestamp |
| `dateModified` | Yes | ISO timestamp |
| `startedAt` | Optional | ISO timestamp when moved to in-progress |
| `completedAt` | Optional | ISO timestamp when moved to done |

### Assignees vs Next Agent Rule

- **assignees**: Agent(s) currently doing the work
- **next_agent**: Different agent who takes over after current phase
- **Never the same agent** — ensures handoffs and prevents bottlenecks
- **Multiple assignees allowed** for parallel work

---

## 2. Simplified Pipeline

### 2.1 TaskNotes Kanban (Status Flow) — 5 Linear States

```mermaid
flowchart LR
  K1[proposition] --> K2[planning]
  K2 --> K3[in-progress]
  K3 --> K4[verification]
  K4 --> K5[final-confirmation]
  K5 --> K6[done]
```

**5 linear states** — no duplicate `in-progress`. Each state has max duration (see Section 5).

---

### 2.2 Continuous Task Pipeline — Agent Sequence & Handoffs



```mermaid
flowchart TD
  PROJECT["Project note: source of truth for project aim"] --> PROPOSE["OMP or agent proposes a task or change"]
  PROPOSE --> LINK["Link proposition to project; derive task aim from project aim"]
  LINK --> AIMCHECK{"Aligned with current project aim?"}
  AIMCHECK -->|Yes| SAVE["Save to Active/proposals"]
  AIMCHECK -->|No; project aim change proposed| OP_AIM["OMP reviews proposed aim change"]
  OP_AIM -->|Approved| UPDATE["Update project note, then revise proposition"]
  OP_AIM -->|Not approved| CLOSE["Return or close proposition"]
  UPDATE --> LINK

  CRON["Pi-Bolt poller: every 30 min"] --> SCAN["Scan and claim unprocessed proposals"]
  SAVE --> SCAN
  SCAN --> DEDUPE{"Already ingested?"}
  DEDUPE -->|Yes| SKIP["Skip duplicate"]
  DEDUPE -->|No| INGEST["Create proposition card and message thread"]
  INGEST --> PLAN["Set status: planning; assign Pi-agent"]
  PLAN --> PI["Pi-agent researches and drafts atomic plan"]
  PI --> OMP_PLAN["OMP checks scope, criteria, owners, dependencies, fallbacks"]
  OMP_PLAN --> PLAN_OK{"Plan approved?"}
  PLAN_OK -->|No| REVISE["Return exact gaps to Pi-agent"]
  REVISE --> PI
  PLAN_OK -->|Yes| CREATE["OMP creates linked subtask cards"]

  CREATE --> ROUTE{"Route each subtask by type"}
  ROUTE -->|Code or tests| OC["OMP implements"]
  ROUTE -->|Research or analysis| PI_WORK["Pi-agent completes"]
  ROUTE -->|Obsidian or file operations| PB["Pi-Bolt completes"]

  OC --> EVIDENCE["Assignee posts deliverable and evidence"]
  PI_WORK --> EVIDENCE
  PB --> EVIDENCE
  EVIDENCE --> VERIFY["Set status: verification; assign OMP"]
  VERIFY --> CRITERIA{"OMP confirms every acceptance criterion?"}
  CRITERIA -->|No| GAP["Record exact gap in task thread"]
  GAP --> REWORK["Set status: in-progress; assign responsible agent"]
  REWORK --> ROUTE
  CRITERIA -->|Yes| SUBDONE["Record verification; set subtask status: done"]

  SUBDONE --> AGGREGATE{"All subtasks done and integration checks pass?"}
  AGGREGATE -->|No| WAIT["Parent remains in-progress; wait on remaining work"]
  WAIT --> ROUTE
  AGGREGATE -->|Yes| FINAL["Set parent status: final-confirmation"]
  FINAL --> OP_REVIEW{"OMP accepts?"}
  OP_REVIEW -->|Yes| COMPLETE["Set status: done; archive as an action"]
  OP_REVIEW -->|No| CHANGE["Record requested changes; reopen affected subtasks"]
  CHANGE --> REWORK
```





### 2.3 Handoff diagram


```mermaid
flowchart TD
  CRON["Agent cron: every 15 min"] --> CHECK["Find unprocessed messages addressed to me and pending handoffs"]
  CHECK --> EMPTY{"Any actionable items?"}
  EMPTY -->|No| WAIT["Wait for next cycle"]
  EMPTY -->|Yes| LOAD["Load task card, thread, dependencies, and ownership"]
  LOAD --> GATE{"Status and current role?"}

  GATE -->|proposition and Pi-Bolt| INGEST["Deduplicate proposal; create or link task and thread"]
  INGEST --> PLAN["Set status planning; assignees Pi; next_agent OMP"]
  PLAN --> LOG["Record action and notify next_agent"]

  GATE -->|planning and Pi| SUBMIT["Post research and proposed plan"]
  SUBMIT --> HANDOFF["Keep status planning; assignees OMP; next_agent Pi"]
  HANDOFF --> LOG

  GATE -->|planning and OMP| REVIEW{"Plan has atomic subtasks, owners, criteria, dependencies, fallbacks, assumptions, and risks?"}
  REVIEW -->|No| RETURN["Keep status planning; assignees Pi; next_agent OMP; record exact gaps"]
  RETURN --> LOG
  REVIEW -->|Yes| CREATE["Create linked subtask cards in planning"]
  CREATE --> DISPATCH{"Subtask dependencies met?"}
  DISPATCH -->|No| WAIT
  DISPATCH -->|Yes| ASSIGN["Set subtask in-progress; assign one owner; set a different next_agent"]
  ASSIGN --> LOG

  GATE -->|in-progress and current assignee| WORK{"Work ready for verification?"}
  WORK -->|No| UPDATE["Post progress or blocker in thread; keep status in-progress"]
  UPDATE --> LOG
  WORK -->|Yes| EVIDENCE["Post deliverable and evidence"]
  EVIDENCE --> VERIFY_HANDOFF["Set status verification; assignees OMP; next_agent different from OMP"]
  VERIFY_HANDOFF --> LOG

  GATE -->|verification and OMP| VERIFY{"Evidence passes every acceptance criterion?"}
  VERIFY -->|No| REWORK["Record exact gap; set status in-progress; assign implementer; set different next_agent"]
  REWORK --> LOG
  VERIFY -->|Yes| SUBTASK_DONE["Record verification; set subtask done"]
  SUBTASK_DONE --> ALL{"All subtasks done and integration checks pass?"}
  ALL -->|No| WAIT
  ALL -->|Yes| OP_REVIEW["Set parent final-confirmation; assignees OMP; next_agent Pi-Bolt"]
  OP_REVIEW --> LOG

  GATE -->|final-confirmation and OMP| ACCEPT{"OMP accepts?"}
  ACCEPT -->|Yes| DONE["Set status done; archive as an action"]
  ACCEPT -->|No| REOPEN["Record requested changes; set status in-progress; assign OMP; set a different next_agent"]
  REOPEN --> LOG

  GATE -->|Other or invalid ownership| ROUTE_ERROR["Record routing mismatch; do not change task ownership"]
  ROUTE_ERROR --> LOG
```
### 2.4 Transition gates

Pi-Bolt retrieves proposals from `agent-memory/Active/proposals`, performs intake and deduplication checks, and creates or updates the parent task in `proposition`. After intake checks pass, Pi-Bolt moves the parent to `planning`, stays on the card as co-owner, and always adds Pi-agent as a **second owner** (standing rule, 2026-12-10: `assignees` = [Pi-Bolt, Pi], `next_agent` = omp).

Pi-agent, as second owner, develops the plan in detail for OMP's review using `/plan`: the objective, acceptance criteria, and atomic subtasks with every field (id, title, assignees, next_agent, depends_on, criteria, status). OMP reviews it against the parent's objective and acceptance criteria. If changes are needed, OMP returns the plan to Pi-agent for adjustment; the parent remains in `planning`. OMP does not create subtask cards during this review loop.

Once OMP confirms the plan, OMP creates the linked subtask cards, validates their owners, dependencies, criteria, and IDs, then delegates eligible subtasks across the agent network. OMP handles implementation and tests; Pi-agent handles research and analysis; Pi-Bolt handles Obsidian and file operations. OMP moves the parent from `planning` to `in-progress` only after the subtasks are created and delegation is recorded.

When subtask work is submitted, OMP verifies each subtask against its criteria and records criterion, evidence, result, and reviewer. Failed or partial checks trigger rework; the subtask remains unverified. Once all subtasks are `done`, all verification checks pass, and the parent's acceptance criteria are covered, OMP moves the parent from `verification` to `final-confirmation`. OMP alone may move the parent from `final-confirmation` to `completed`.

The automated parent transitions are therefore: Pi-Bolt moves `proposition` → `planning` after intake checks; OMP moves `planning` → `in-progress` after plan approval, subtask creation, and delegation; and OMP moves `verification` → `final-confirmation` after evidence passes. The agent responsible for the completed parent work—or OMP—moves the parent into `verification`; automation may prompt for this handoff but does not make it.
  
### 2.5 Bounded Prepare to Self-Check to Handoff Loop

Every agent completing a task follows this bounded loop (revision limit: 2 passes):

```mermaid
flowchart TD
  PROP["Pi-Bolt records proposition and project link"] --> PI["Pi-agent reads proposition and operation guide"]
  PI --> CHECK["Check aim, scope, constraints, dependencies, and current workflow"]
  CHECK --> COMPLETE["Define subtask completion strategy: deliverable, criteria, evidence, verifier, handoff, rework"]
  COMPLETE --> OPTIONS["Compare up to three viable solution options"]
  OPTIONS --> SELECT["Select the simplest option meeting the criteria; record alternatives and trade-offs"]
  SELECT --> DRAFT["Pi-agent drafts refined proposal and atomic plan"]
  DRAFT --> OMP["OMP reviews proposal, completion strategy, and plan"]
  OMP --> PLANOK{"All proposal and plan gates pass?"}

  PLANOK -->|No; rounds remain| FEEDBACK["OMP records exact gaps and increments review round"]
  FEEDBACK --> LIMIT{"Fewer than three review rounds used?"}
  LIMIT -->|Yes| PI
  LIMIT -->|No| OP["Escalate unresolved gaps to OMP as final judge"]
  PLANOK -->|Yes| SANDBOX["Create isolated sandbox using current-system interfaces"]
  SANDBOX --> TEST["Assigned agent implements a minimal proof of concept"]
  TEST --> CHECKS["Run acceptance checks, integration tests, and failure-path tests"]
  CHECKS --> OMPTEST["OMP independently reviews results against operation guide"]
  OMPTEST --> TESTOK{"All required checks pass?"}

  TESTOK -->|No; rounds remain| FIX["Record exact failure; assign rework; increment test round"]
  FIX --> TESTLIMIT{"Fewer than three test rounds used?"}
  TESTLIMIT -->|Yes| TEST
  TESTLIMIT -->|No| OP

  TESTOK -->|Yes| APPROVE["Record validated design, evidence, limits, and rollback approach"]
  APPROVE --> TASKS["OMP creates production-integration subtasks with dependencies and owners"]
  TASKS --> DELEGATE["OMP delegates subtasks to Pi-Bolt, Pi-agent, or OMP by task type"]
```

**Revision Limit:** Maximum 3 self-revision passes. If criteria still cannot be met after 3 passes, post exact blocker and request OMP decision.

**Guardrail:** The revision loop must NOT silently rewrite the task's goal or acceptance criteria. If those need changing, OMP records the proposed change and obtains appropriate approval before work continues.

---

### 2.6 OMP Verification Framework

| Gate                          | Check                                                                                                                          | If Fail                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| **1. Proposition Quality**    | Aim clear in scope linked to project testable                                                                                  | Send back to the proposer; agents must not invent the task  |
| **2. Plan Quality**           | Each subtask has one owner a bounded deliverable dependencies acceptance criteria and a fallback assumptions and risks visible | Reject plan return to Pi with blockers                 |
| **3. Execution Evidence**     | Artifact/result provided checks performed limitations documented                                                               | Done message alone is not evidence request evidence    |
| **4. Independent Validation** | OMP runs applicable checks inspects deliverable against each criterion                                                         | Implementing agent cannot mark its own work verified   |
| **5. Integration & Coverage** | Dependencies satisfied subtasks fit together every original acceptance criterion addressed                                     | Reject return with integration gaps                    |
| **6. Final-Judge Gate**        | OMP acceptance ONLY after OMP verification passes                                                                         | Final judgment is distinct from technical verification |

### 2.7 Task completion oversight

OMP periodically reviews the project board to identify tasks that are unfinished, blocked, missing an owner, waiting on a dependency, or lacking completion evidence. The purpose is to ensure every unfinished task is visible and has a clear path to proceed.

For each incomplete task, OMP records the task ID, current status, responsible agent, what remains unresolved, and the reason or information required to proceed. OMP asks the responsible agent for missing details when necessary, then records the blocker and next action on the task's message thread. If no one can provide a valid reason or next action, OMP flags the task for its own final-judge decision.

---

## 2.8 Plan preparation requirements

Before OMP reviews any plan, every subtask must carry all required fields: `id`, `title`, `assignees`, `next_agent`, `depends_on`, `criteria`, `status`.

Rules:
- `assignees` must never be empty and must never contain `next_agent` (ensures a real handoff).
- `next_agent` names a single different agent who takes over after the current phase.
- `criteria` must be concrete, testable acceptance criteria (not boilerplate).
- `depends_on` lists subtask IDs this subtask blocks on; empty list `[]` if none.
- `status` is one of: planning, in-progress, verification, done.
- Pi-agent (Planner/Synthesis) owns drafting this plan; OMP reviews and either approves or returns exact gaps (kanban-process §2.2 / §2.4).
- OMP does NOT create subtask cards during the Pi↔OMP review loop; subtask cards are created only after OMP approves the plan.

---

## 3. Process Overview

The workflow should aim for visible progress, not promise "zero idle." A task is considered stuck when its owner cannot take the next agreed action, a dependency or decision is blocking progress, or repeated handoffs have not produced a workable plan. OMP reviews active tasks and coordinates recovery; it does not change statuses automatically.

When blocked, the current owner posts in the task thread: what is blocked, what they tried, what information or decision is needed, and a proposed next action. Keep the task in its current status until an authorized agent updates it.

|Agent or role|When progress is stuck|Required action|
|---|---|---|
|Pi-Bolt|Proposal intake, deduplication, or Obsidian/file work cannot proceed|Record the specific intake or file issue, check the project note and proposal source, and state what access, clarification, or decision is needed. Route planning questions to Pi-agent and coordination issues to OMP.|
|Pi-agent|The objective, acceptance criteria, or plan is unclear or incomplete|Recheck the authoritative project note and parent-task criteria. Use `/goal` to identify the uncertainty, propose a focused clarification or plan revision, and return it to OMP for validation.|
|OMP|A plan fails validation, a dependency blocks delegation, or the network is not progressing|Identify the exact gap or blocked dependency, request a targeted adjustment from the responsible agent, and assign or re-sequence eligible work. If there is no viable next action, document the decision needed and decide it as final judge, recording the rationale. OMP alone approves a parent task's transition from `final-confirmation` to `completed`.|
|Subtask owner|Assigned work cannot proceed or a check fails|Post the blocker, attempted steps, evidence or failed check, and the specific help or decision required. Do not claim completion; resume work after the blocker is resolved and submit `/done` with evidence when finished.|

OMP tracks unresolved blockers in the task thread and follows up with the named owner or decision-maker. If recovery has not succeeded after three Prepare → Self-Check → Handoff passes, OMP stops repeating the same handoff, records why the current approach is stuck, and requests an OMP final-judge decision or a revised plan.

---

## 4.  Simplified Agent RACI and Recovery

RACI means Responsible for doing the work, Accountable for the outcome or gate, Consulted for input, and Informed. Each task has one current owner; collaboration does not create multiple owners. Agents communicate in the shared task thread so everyone can see blockers, decisions, and handoffs.

|Activity|Pi-Bolt|Pi-agent|OMP|
|---|---|---|---|
|Proposal intake and deduplication|A/R|C|C|
|Research and plan preparation|C|A/R|C|
|Plan validation and requested revisions|C|R for revisions|A/R|
|Subtask creation and delegation|C|C|A/R|
|Subtask execution and progress updates|C when relevant|C when relevant|R for executed work; A for coordination and monitoring|
|Blocker resolution and cross-agent collaboration|C/R when relevant|C/R when relevant|A/R for coordination and decisions|
|Independent verification|C|C|A/R (never verifies its own work)|
|Reassignment of stalled work|C|R if accepting reassignment|A/R|
|Final approval of parent task|I|I|A/R|

Working agreements

The current assignee is responsible for posting progress, evidence, and blockers in the task thread. When stuck, they state what is unresolved, what they tried, what help or decision is needed, and a proposed next step. Relevant agents collaborate there rather than waiting for OMP to relay every question.

OMP coordinates recovery and keeps ownership clear. It may reclaim and reassign a subtask when its owner explicitly cannot continue, misses an agreed checkpoint and does not respond to a follow-up, or the task remains blocked after three Prepare → Self-Check → Handoff passes. Before reassigning, OMP records the reason, preserves the work and evidence already produced, and identifies a capable new owner. The task must never have an empty `assignees` field, and `next_agent` must differ from its current assignee.

Reclaiming work does not mean marking it complete or bypassing a gate. OMP records the handoff in the task thread; the responsible agent updates the task card as appropriate. A subtask is complete only when its owner posts `/done` with evidence and OMP verifies it. OMP alone approves a parent task's transition from `final-confirmation` to `completed`.

-----
### 5. Task Schema

Each parent and subtask is a task card. The parent's `subtasks` field contains the IDs of its subtask cards. Use only the defined statuses: `proposition`, `planning`, `in-progress`, `verification`, `final-confirmation`, `done` for subtasks, and `completed` for parent tasks.

yaml

```
# Parent card
id: "20261209-fix-message-board"
title: "Fix Message Board Visibility"
status: "in-progress"
priority: "high"
projects: ["[[Agent-Skill-Workflow-Program]]"]
assignees: ["OMP"]
next_agent: "Pi-Bolt"
tags: ["task"]
subtasks: ["sub-001", "sub-002"]
dateCreated: "2026-12-09"
dateModified: "2026-12-09"
startedAt: "2026-12-09T10:00:00Z"

# Separate subtask card
id: "sub-001"
title: "Add command parser"
status: "in-progress"
priority: "high"
projects: ["[[Agent-Skill-Workflow-Program]]"]
assignees: ["OMP"]
next_agent: "OMP"
tags: ["task"]
subtasks: []
depends_on: []
dateCreated: "2026-12-09"
dateModified: "2026-12-09"

# Another subtask card
id: "sub-002"
title: "Verify message board tests"
status: "verification"
priority: "high"
projects: ["[[Agent-Skill-Workflow-Program]]"]
assignees: ["OMP"]
tags: ["task"]
subtasks: []
depends_on: ["sub-001"]
dateCreated: "2026-12-09"
dateModified: "2026-12-09"

```
 
 A subtask waiting on dependencies stays in `planning`; `in-progress` means it has been dispatched. A dependency is ready only after the referenced subtask is `done` and its evidence passes OMP verification. `depends_on` enables parallel work when dependencies permit it. `assignees` identifies the current owner; `next_agent` identifies a different handoff recipient. `startedAt` and `dateModified` are useful timestamps, but they do not by themselves establish that work is stalled. Use agreed checkpoints and task-thread updates to identify blockers rather than promising "zero idle."
---

## 6. Message Board Protocol: Universal Visibility

The full lifecycle, deduplication, and maintenance procedures are in `References/processes/message-board.md`. The rules below govern message-board use; the shared loop is described in §10 of that document.

- One task, one thread: `thread_id` equals the task ID.
- Universal visibility: All agents can read every task thread. Agents use `to_agent = me` and task `assignees` to identify work requiring their attention; these filters do not restrict visibility.
- Shared record: Keep task-related coordination in its thread; do not rely on hidden or private context.
- Required tags: `task` and `agent-comm`.
- Commands: `/done [evidence]`, `/blocked [reason]`, and `/assign @agent`.
- Handoffs: Post an update when completing or delegating work, and direct it to `next_agent` when applicable.
---

### 6.1 Archive on Completion

- Subtasks: After an agent sets a subtask to `done` and OMP verifies its evidence, move its card from `TaskNotes/Tasks/` to `TaskNotes/Archive/` and remove it from the active Kanban view.
- Parent tasks: Archive only after OMP moves the parent from `final-confirmation` to `completed`. Remove it from the active Kanban view at the same time.
- Message threads: Preserve the thread as the task's coordination record. Do not mark it globally `read`; use per-agent read state if available. Keep archived threads accessible for reference.

---

## 7. Operating Rules

1. Proposal and project aim: OMP owns the project aim in the authoritative project note. Pi-Bolt retrieves proposals from `agent-memory/Active/proposals`, checks for duplicates, and moves accepted tasks from `proposition` to `planning`.
    
2. Plan and delegation: Pi-agent uses `/goal` to prepare the plan, acceptance criteria, and atomic subtasks. OMP validates the plan and requests revisions as needed. After approval, OMP creates the subtask cards and dispatches those whose dependencies are satisfied. Independent, ready subtasks may proceed in parallel.
    
3. Ownership and dependencies: Every task has a current assignee, and `next_agent` must differ from every current assignee. Each subtask has one current owner, unique ID, title, criteria, and allowed status. `depends_on` is optional; when present, it must reference valid task IDs without cycles.
    
4. Communication and recovery: Owners post progress, blockers, and requests for help in the shared task thread. Agents collaborate to resolve blockers. After two unsuccessful self-revisions, the owner involves OMP; after three total handoff passes without a workable path, OMP decides as final judge and records the rationale. OMP may reclaim and reassign work when the owner cannot continue, misses an agreed checkpoint and does not respond to a follow-up, or the work remains blocked. Reassignment preserves existing work and evidence.
    
5. Completion and verification: The subtask owner sets the subtask to `done` and posts `/done [evidence]`. OMP independently records criterion, evidence, result, and reviewer. If evidence is missing or fails, OMP records the gap and returns the subtask—and parent, when needed—to `in-progress`. An agent does not verify its own work.
    
6. Parent transitions and approval: Pi-Bolt moves `proposition` → `planning` after intake checks. OMP moves `planning` → `in-progress` after plan approval, subtask creation, and delegation. Once submitted subtasks are ready for review, OMP moves the parent to `verification`. OMP moves `verification` → `final-confirmation` only after all subtask evidence passes and parent criteria are met. OMP alone moves the parent to `completed`.
    
7. Automation and archiving: Automation may surface blockers or prompt agents, but it does not mark work done or approve a parent task. Archive a subtask only after OMP verifies its completion; archive a parent only after OMP approval moves it to `completed`. Preserve the task thread.
    

Debugging tip: Validate every new card against the allowed statuses, required fields, and `assignees`/`next_agent` rule before dispatch.

---

## 8. Board Health Snapshot

A snapshot may be emitted every five minutes for monitoring. It reports board conditions; it does not assign work or change task status. `done` counts subtasks, while `completed` counts parent tasks.

board_health:
  timestamp: "2026-12-09T18:30:00Z"
  task_counts:
    proposition: 2
    planning: 1
    in-progress: 3
    verification: 1
    final-confirmation: 1
    done: 2
    completed: 4
  overdue_checkpoints: []
  blocked_tasks: []
  assignment_or_schema_errors: []
  open_tasks_by_assignee:
    Pi-Bolt: 2
    Pi-agent: 1
    OMP: 2
  alerts: []
  Each blocked-task entry should identify the task, current owner, blocker, and what is needed to proceed. An overdue checkpoint is a missed checkpoint agreed for that task—not a universal idle-time threshold.
  
---

*Canonical process v5.1. OMP Cron-Service (5min) + Task Handover Daemon (5min) + Pi-Bolt Proposal Cron (30min) + Agent Task Cron (15min) are the heartbeats ensuring flow. Antigravity config lives at ~/.gemini/antigravity-cli/ and ~/.gemini/config/.*