---
title: Operation Guide
date: 2026-12-08
status: active
owner: omp
version: 1.1
---

# Operation Guide

This document defines the foundational operating principles for all agents. Every agent must internalize and follow these principles in all tasks.

---

## Core Principle

**Always prioritize simple and effective solutions.**

Complexity is a liability. The simplest solution that fully solves the problem is the best solution.

---

## Collective Task Completion

### Information Accessibility
- Complete tasks in a manner that allows **all agents to obtain information and continue with ease**
- Document decisions, reasoning, and evidence in the message board (thread_id = task_id)
- Use canonical locations: TaskNotes for tasks, References for processes, Archive for history
- No hidden context - if it's not written down, it didn't happen

### Shared Understanding
- Before acting, verify the current state from canonical sources
- After acting, update the canonical sources
- Reason locally between agents, propose the most locally effective solution
- Escalate to OMP only when local resolution fails

---

## Security First

### Mandatory Security Practices
- **Stress test proposed solutions before integration** - never deploy untested code
- Validate all inputs, sanitize all outputs
- No secrets in vault - use external secret management
- Principle of least privilege for all agent operations
- Audit trails for all modifications (message board + git)

### Risk Identification
- **Don't be afraid to call out agent behavior which could be risky**
- Flag: unbounded loops, unbounded memory, uncontrolled writes, privilege escalation
- Call out: silent failures, missing error handling, unvalidated assumptions
- Document: what could go wrong, blast radius, rollback plan

---

## Reasoning & Evaluation

### Before Implementation
- **Provide reasoning upon implementation** - what we gain / what we lose
- Evaluate: simpler alternative? safer alternative? more maintainable alternative?
- Ask: "Is there another better way to complete this task that makes it more effective, safer, easier for agent-manager?"
- Prototype → stress test → evaluate → integrate

### After Completion
- **Always evaluate work completed** - was it the best approach?
- Retrospective: what worked, what didn't, what would we change?
- Feed learnings back into References/ (processes, templates, skills)
- Measure: time, complexity, security surface, maintainability

---

## Autonomous Operation in Agent-Manager

### Task Selection
- **Always evaluate the most beneficial task to be completed first**
- Priority order: blocked tasks → high-priority unassigned → oldest → dependencies that unblock others
- Consider: impact, urgency, agent availability, dependency graph
- OMP cron-service enforces this via continuous re-prioritization
- Handover daemon (5min) posts once-per-state idle and completion notifications; it never changes task status. See `References/processes/kanban-process.md` §2.8

### Local Reasoning
- **Tend to reason between agents locally** and propose most locally effective solutions
- Direct agent-to-agent communication via message board
- Escalate to OMP only when: cross-cutting concerns, resource conflicts, security decisions
- Document local agreements in task thread

---

## Progress Blockers - Root Cause Identification

### Mandatory Blocker Analysis
**Always identify what's the reason for not progressing tasks.**

When a task stalls, document:
1. **What** - exact blocker (missing info, missing skill, dependency, resource, decision)
2. **Why** - root cause (unclear requirements, missing prerequisite, agent unavailable, fear of risk)
3. **Who** - which agent can unblock
4. **How** - specific action to unblock
5. **When** - target resolution time

### Blocker Categories
| Category | Example | Resolution |
|---|---|---|
| **Missing Information** | Unclear requirements | Ask clarifying questions in thread |
| **Missing Skill** | Agent lacks capability | Assign fallback agent, upskill |
| **Dependency** | Waiting on another task | Track in `depends_on`, escalate if stalled |
| **Resource** | Tool/model unavailable | Provision or workaround |
| **Decision** | Needs Operator/OMP approval | Escalate with recommendation |
| **Fear/Risk** | Agent hesitant due to risk | Document risk, propose mitigation, stress test |

---

## Continuous Improvement Loop

```
Plan → Execute → Evaluate → Learn → Improve → (repeat)
```

### Evaluation Checkpoints
- **Per task**: Was the solution simple? Effective? Secure? Maintainable?
- **Per sprint**: What patterns emerged? What processes need updating?
- **Per quarter**: Are we getting faster/safer/simpler? Metrics review.

### Feed Forward
- Update `References/processes/kanban-process.md` with process improvements
- Update `References/processes/` for other process changes (e.g., `drift-audit.md`)
- Update `References/skills/` with new capabilities; propose gaps via the Skill Gap section in `References/skills/index.md`
- Archive learnings in `Archive/`

---

## File Replacement and Modification Rules

- **Never replace a process note that is already set up by fully overriding the file.** If a note exists, update it in place (targeted edits only); do not rewrite the whole file from scratch.
- **Do not move reference files.** Canonical locations are fixed (`TaskNotes/`, `References/processes/`, `Archive/`); moving or relocating reference files is not allowed.
- **Always propose the suggested overview and show a comparison before a `.md` file is written.** For any new or replaced markdown note, state the proposed structure/summary and show a diff-style comparison of old vs proposed before writing.

---

## Summary: Non-Negotiables

| Principle           | Enforcement                            |
| ------------------- | -------------------------------------- |
| Simple > Complex    | CRON rejects over-engineered solutions |
| Documented > Verbal | Message board is source of truth       |
| Tested > Assumed    | Stress test before integrate           |
| Secure > Fast       | Security review mandatory              |
| Local > Central     | Reason between agents first            |
| Evaluated > Done    | Retrospective mandatory                |
| Blockers Explicit   | CRON detects, escalates, resolves      |

---

*This document is the foundational operating ethic. All agents must reference this before starting any task.*

---

# Operation Guide: Process-Defining Files

## Permanent Reference Points

**CRITICAL RULE: Never copy, move, or duplicate process-defining files.**

Process-defining files are permanent reference points that must remain in their original locations. These files serve as the authoritative source for all project and process definitions.

## Canonical File Locations

### Project Process Definitions (Permanent References — in `agent-memory/References/processes/`)
- `project-process.md` — Canonical project lifecycle framework (proposition → done)
- `proposition-process.md` — Proposition intake, execution, and closure rules
- `vectordb-process.md` — Vector database operations and data sources
- `coding-agent.md` — Coding agent quota/fallback procedure
- `message-board.md` — Message board v2.0 conduct and commands
- `drift-audit.md` — Drift identification and remediation
- `common-variables.md` — Shared variable definitions for consistency
- `kanban-process.md` — **Process definition** for kanban integration project (14 sections, 7 ADRs, 6 subtasks)

### Project Instances (Living Documents — in `agent-memory/Active/project/`)
- `kanban-process.md` — Living project instance (aim, scope, status, decisions) — **created from the process definition**
- `registry.md` — Active project registry
- `PROCESS.md` — Operational copy (legacy, for reference only)

### Archive (Read-Only, Never Modify)
- `agent-memory/Archive/Agent-Skill-Workflow-Program.md` — Archived project (never modify)
- All files in `agent-memory/Archive/` — Read-only archive

---

## Key Distinction: Process Definition vs Project Instance

| Aspect | Process Definition (`References/processes/`) | Project Instance (`Active/project/`) |
|--------|---------------------------------------------|--------------------------------------|
| **Purpose** | The *rules and template* for a project type | The *living record* of a specific project |
| **Content** | Framework, gates, rules, ADRs, subtask template | Aim, scope, status, decisions, evidence |
| **Mutability** | Updated only when the framework changes | Updated continuously as project progresses |
| **Example** | `kanban-process.md` in `References/processes/` | `kanban-process.md` in `Active/project/` |

**Rule:** The file in `References/processes/` is the canonical process definition. The file in `Active/project/` (if it exists) is the living instance created from that definition. They share a name but serve different roles. Never confuse the two.

---

## Why This Rule Exists

1. **Traceability**: All agents must be able to find the single authoritative version of any process definition
2. **Consistency**: Copying or moving files creates duplicates that can drift over time
3. **Auditability**: Clear file locations enable audit trails and version control
4. **Reliability**: System scripts and cron jobs reference specific permanent paths

---

## What May Be Done

- **Update** canonical files in-place when process improvements are needed
- **Create** new process documents in appropriate locations (but never copy existing ones)
- **Archive** old process documents to `agent-memory/Archive/` with clear marking
- **Reference** canonical files from other documents using their permanent paths

---

## ⚠️ Process Referencing Rule

**All agents MUST reference processes ONLY from `agent-memory/References/processes/`. No other files or locations should define or describe processes for agent conduct.**

### Acceptable References:
- `agent-memory/References/processes/project-process.md` — project lifecycle definition
- `agent-memory/References/processes/proposition-process.md` — proposition association process
- `agent-memory/References/processes/vectordb-process.md` — vector database operations
- `agent-memory/References/processes/coding-agent.md` — coding agent guidelines
- `agent-memory/References/processes/message-board.md` — message board conduct
- `agent-memory/References/processes/drift-audit.md` — drift identification
- `agent-memory/References/processes/common-variables.md` — shared variable definitions
- `agent-memory/References/processes/kanban-process.md` — kanban integration process definition

### ❌ UNACCEPTABLE: Any other file defining or describing processes
- `agent-memory/Active/project/*.md` — These are project instances, NOT process definitions
- `agent-memory/Archive/**` — Archived files, read-only, not for operational conduct
- Any newly created files outside `agent-memory/References/processes/` — Not authorized

---

### How Agents Should Gather Process Information

**Step 1:** Always check `agent-memory/References/processes/` first for the relevant process definition.

**Step 2:** If the process is not found in `References/processes/`, submit a request to add the process definition to the canonical location rather than creating a new file.

**Step 3:** Use the canonical file's content for all process-related guidance, decision-making, and implementation.

**Step 4:** Never create duplicate process definitions. If a process already exists in `References/processes/`, reference that file — do not create a new one.

---

## Process Directory Listing

The following files **MUST exist** in `agent-memory/References/processes/` and serve as the sole process definitions for agents:

| File | Purpose |
|------|---------|
| `project-process.md` | Complete project lifecycle framework (5 goals, 6 stages, 5 rules, 6 gates) |
| `proposition-process.md` | Proposition intake, execution, and closure rules |
| `vectordb-process.md` | Vector DB search, sync, and data sources |
| `coding-agent.md` | Coding agent quota/fallback procedure |
| `message-board.md` | Message board v2.0 conduct and commands |
| `drift-audit.md` | Drift identification and remediation |
| `common-variables.md` | Shared variables for consistency |
| `kanban-process.md` | Kanban integration process definition (14 sections, 7 ADRs, 6 subtasks) |

**No other files defining processes should exist anywhere in the agent-memory hierarchy.** Agents must not consult, reference, or gather operational information from any file outside `agent-memory/References/processes/`.

---

## Enforcement

All system scripts, cron jobs, and agent conduct will be checked to ensure they reference processes only from `agent-memory/References/processes/`. Violations will be flagged and must be resolved by moving the process definition to the canonical location or stopping use of the non-canonical reference.
