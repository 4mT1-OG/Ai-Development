# Operation Guide: Process-Defining Files

## Permanent Reference Points

**CRITICAL RULE: Never copy, move, or duplicate process-defining files.**

Process-defining files are permanent reference points that must remain in their original locations. These files serve as the authoritative source for all project and process definitions.

## Canonical File Locations

### Project Process Definitions (Permanent References)
- `agent-memory/References/processes/project-process-merged.md` — Canonical project process definition (merged from project-process.md and projects-process.md)
- `agent-memory/References/processes/vectordb-data-sources.md` — Vector database data sources

### Project Documents (Living Documents, May Be Updated)
- `agent-memory/Active/projects/kanban-process.md` — Active project document (kanban-process)
- `agent-memory/Active/projects/registry.md` — Active project registry
- `agent-memory/Active/projects/PROCESS.md` — Operational copy (legacy, for reference only)

### Archive (Read-Only, Never Modify)
- `agent-memory/Archive/Agent-Skill-Workflow-Program.md` — Archived project (never modify)
- All files in `agent-memory/Archive/` — Read-only archive

### Reference Process Files (Permanent, Never Move)
- `agent-memory/References/processes/project-process-merged.md` — Merged canonical process
- `agent-memory/References/processes/vectordb-data-sources.md` — Vector DB data sources

## Why This Rule Exists

1. **Traceability**: All agents must be able to find the single authoritative version of any process definition
2. **Consistency**: Copying or moving files creates duplicates that can drift over time
3. **Auditability**: Clear file locations enable audit trails and version control
4. **Reliability**: System scripts and cron jobs reference specific permanent paths

## What May Be Done

- **Update** canonical files in-place when process improvements are needed
- **Create** new process documents in appropriate locations (but never copy existing ones)
- **Archive** old process documents to `agent-memory/Archive/` with clear marking
- **Reference** canonical files from other documents using their permanent paths

## ⚠️ Process Referencing Rule

**All agents MUST reference processes ONLY from `agent-memory/References/processes/`. No other files or locations should define or describe processes for agent conduct.**

### Acceptable References:
- `agent-memory/References/processes/project-process-merged.md` — project lifecycle definition
- `agent-memory/References/processes/projects-process.md` — project association process
- `agent-memory/References/processes/vectordb-process.md` — vector database process
- `agent-memory/References/processes/coding-agent.md` — coding agent guidelines
- `agent-memory/References/processes/message-board.md` — message board conduct
- `agent-memory/References/processes/drift-audit.md` — drift identification
- `agent-memory/References/processes/common-variables.md` — shared variable definitions

### ❌ UNACCEPTABLE: Any other file defining or describing processes
- `agent-memory/Active/projects/*.md` — These are project documents, NOT process definitions
- `agent-memory/Archive/**` — Archived files, read-only, not for operational conduct
- Any newly created files outside `agent-memory/References/processes/` — Not authorized

### How Agents Should Gather Process Information

**Step 1:** Always check `agent-memory/References/processes/` first for the relevant process definition.

**Step 2:** If the process is not found in `References/processes/`, submit a request to add the process definition to the canonical location rather than creating a new file.

**Step 3:** Use the canonical file's content for all process-related guidance, decision-making, and implementation.

**Step 4:** Never create duplicate process definitions. If a process already exists in `References/processes/`, reference that file — do not create a new one.

## Process Directory Listing

The following files MUST exist in `agent-memory/References/processes/` and serve as the sole process definitions for agents:

| File | Purpose |
|------|---------|
| `project-process-merged.md` | Complete project lifecycle (proposition → done) |
| `projects-process.md` | Proposition-to-project association |
| `vectordb-process.md` | Vector DB search and sync operations |
| `coding-agent.md` | Code work guidelines |
| `message-board.md` | Message board conduct and commands |
| `drift-audit.md` | Drift identification and remediation |
| `common-variables.md` | Shared variables for consistency |

**No other files defining processes should exist anywhere in the agent-memory hierarchy.** Agents must not consult, reference, or gather operational information from any file outside `agent-memory/References/processes/`.

## Enforcement

All system scripts, cron jobs, and agent conduct will be checked to ensure they reference processes only from `agent-memory/References/processes/`. Violations will be flagged and must be resolved by moving the process definition to the canonical location or stopping use of the non-canonical reference.