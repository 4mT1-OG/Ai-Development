---
title: Operation Guide
date: 2026-12-09
status: active
owner: omp
version: 1.2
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

## Repository Structure and Operations (Base Guide)

This is the **agent-memory** vault for the multi-agent research system (OMP, Pi, Pi-Bolt, Operator). It manages:
- **Process definitions** (canonical, in `References/processes/`)
- **Active project instances** (living documents in `Active/project/`)
- **Proposals intake** (scanned by Pi-Bolt kanban scanner)
- **Task cards** (in `TaskNotes/Tasks/`)
- **Message board** (SQLite + Markdown in `TaskNotes/Messages/`)
- **Vector DB sync** (ChromaDB at `/home/amti/AiResearch/vectordb`)
- **Cron services** (systemd user timers)

### Key Flows
1. **Proposal Intake** -> `pibolt-kanban-scanner.sh` (30-min) scans `Active/proposals/`, validates projects against `Active/project/REGISTRY.md`, creates task card in `TaskNotes/Tasks/`, notifies Pi-Bolt
2. **Cron Pipeline** -> `agent-cron.py` (15-min per agent) runs vector-sync, checks message board, advances task gates
3. **Vector Sync** -> `vector-sync.py` increments ChromaDB collections: `task_cards`, `message_threads`, `reports`, `archive_docs`
4. **Idle Detection** -> `task-handover-daemon.sh` (5-min) detects stalled tasks, requests handover

### Key Directories

| Path | Purpose |
|------|---------|
| `agent-memory/References/processes/` | **10 canonical process files** -- never copy/move |
| `agent-memory/Active/project/` | Living project instances (created from process defs) |
| `agent-memory/Active/proposals/` | Incoming proposal markdown files |
| `agent-memory/Active/scripts/` | Operational scripts (see below) |
| `agent-memory/Reports/` | All dated reports -- no `local/` folder |
| `agent-memory/Archive/` | Read-only historical files |
| `TaskNotes/Tasks/` | Kanban task cards (markdown with frontmatter) |
| `TaskNotes/Messages/` | Message board (SQLite + markdown export) |
| `/home/amti/AiResearch/vectordb/` | ChromaDB persistent store |

### Operational Scripts (Active)

The following scripts in `agent-memory/Active/scripts/` are operational:
- `agent-cron.py` / `agent-cron.sh` -- shared cron for Pi, Pi-Bolt, Operator
- `agent-cron-all.sh` -- runs task awareness for all agents (consolidates the per-agent crons)
- `omp-cron.sh` -- OMP standalone orchestration
- `pibolt-kanban-scanner.sh` -- proposal intake + validation
- `task-handover-daemon.sh` -- idle detection
- `agent-message-board.py` -- core message board module
- `message-commands.py` -- `/search`, `/done`, `/blocked`, `/assign`
- `vector-sync.py` -- ChromaDB incremental sync
- `sdd_dispatcher.py` -- SDD dispatch integration for complex implementation tasks
- `task_registry.py` -- canonical task lookup for all agents
- `stall_monitor.py` -- stall detection (runs every 5 min via systemd)
- `omp_orchestrator.py` / `omp_orchestrator_integration.py` -- OMP lane/turn orchestration used by `omp-cron.sh`

### Archived Scripts

18 files were moved to `agent-memory/Archive/unused-scripts/` (stress tests, legacy handoff, freebuff, canvas sync, etc.). The directory is read-only.

### Runtime/Tooling Preferences

| Component | Requirement |
|------|---------|
| Python | 3.11+ (system) |
| ChromaDB | Local file-based (`/home/amti/AiResearch/vectordb`) |
| Embedding Model | `bge-small-en-v1.5.gguf` via llama.cpp (~67MB, 384-dim) |
| SQLite | `TaskNotes/Messages/messages.db` |
| Systemd | User services + timers (verify with `systemctl --user list-timers`) |
| YAML | ruamel.yaml for frontmatter parsing |

**No Node.js, no npm, no external APIs** -- local-first architecture.

### Development Commands

```bash
# Start all
systemctl --user start omp-cron pi-cron pi_bolt-cron operator-cron pibolt-kanban-scanner task-handover-daemon

# Check status
systemctl --user status omp-cron pibolt-kanban-scanner task-handover-daemon

# View logs
journalctl --user -u pibolt-kanban-scanner -f
```

Manual script execution:
```bash
# Run Pi-Bolt scanner manually
/home/amti/AiResearch/agent-memory/Active/scripts/pibolt-kanban-scanner.sh

# Run agent cron for specific agent
/home/amti/AiResearch/agent-memory/Active/scripts/agent-cron.sh "Pi-Bolt"

# Run vector sync
python3 /home/amti/AiResearch/agent-memory/Active/scripts/vector-sync.py

# Run drift audit
bash /home/amti/AiResearch/agent-memory/References/processes/drift-audit.md
```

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
- `memory-process.md` — Canonical memory lifecycle process (capture → review → store → find → update → retire)
- `data-process.md` — Dual-tier vector DB & embedding data process (task cards, message threads, reports, archive docs → tier1/tier2 collections)

### Project Instances (Living Documents — in `agent-memory/Active/project/`)
- `agent-teamwork.md` — Living project instance (aim, scope, status, decisions) — **created from the process definition**
- `kanban-integration.md` — Living project instance (aim, scope, status, decisions) — **created from the process definition**
- `REGISTRY.md` — Active project registry
- `vectordb-integration.md` — Living project instance (aim, scope, status, decisions) — **created from the process definition**

### Reports (Completed Work — in `agent-memory/Reports/`)
- `YYYY-MM-DD-*.md` — Dated reports: drift audits, setup plans, integration tests, retrospectives
- **Never create** a `local/` folder or any other ad-hoc folder for reports
- All reports, plans, test results, and retrospectives go in `agent-memory/Reports/`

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
| **Example** | `kanban-process.md` in `References/processes/` | `kanban-integration.md` in `Active/project/` |

**Rule:** The file in `References/processes/` is the canonical process definition. The file in `Active/project/` (if it exists) is the living instance created from that definition. They share a name but serve different roles. Never confuse the two.

---

## Reports Directory Rule

**All reports, plans, test results, and retrospectives go in `agent-memory/Reports/`.**

- **Naming:** `YYYY-MM-DD-descriptive-name.md` (e.g., `2026-12-09-vectordb-agent-teamwork-setup-plan.md`)
- **Contents:** Setup plans, integration test results, drift audit reports, retrospectives, research reports
- **Prohibited:** No `local/` folder, no ad-hoc folders, no scattering reports across the hierarchy
- **Indexing:** Reports are indexed in the `reports` ChromaDB collection via `vector-sync.py`

**Rule:** If it's a dated report of completed work, it goes in `agent-memory/Reports/`. No exceptions.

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
- **Write reports** to `agent-memory/Reports/` with dated filenames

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
- `agent-memory/References/processes/memory-process.md` — canonical memory lifecycle process
- `agent-memory/References/processes/data-process.md` — dual-tier vector DB & embedding data process

### ❌ UNACCEPTABLE: Any other file defining or describing processes
- `agent-memory/Active/project/*.md` — These are project instances, NOT process definitions
- `agent-memory/Archive/**` — Archived files, read-only, not for operational conduct
- `agent-memory/Reports/**` — These are completed work reports, NOT process definitions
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
| `memory-process.md` | Canonical memory lifecycle process (capture → review → store → find → update → retire) |
| `data-process.md` | Dual-tier vector DB & embedding data process (task cards, message threads, reports, archive docs → tier1/tier2 collections) |

**No other files defining processes should exist anywhere in the agent-memory hierarchy.** Agents must not consult, reference, or gather operational information from any file outside `agent-memory/References/processes/`.

---

## Enforcement

All system scripts, cron jobs, and agent conduct will be checked to ensure they reference processes only from `agent-memory/References/processes/`. Violations will be flagged and must be resolved by moving the process definition to the canonical location or stopping use of the non-canonical reference.