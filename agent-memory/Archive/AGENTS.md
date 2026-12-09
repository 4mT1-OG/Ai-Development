# Repository Guidelines

## Project Overview

This is the **agent-memory** vault for the multi-agent research system (OMP, Pi, Pi-Bolt, Operator). It manages:
- **Process definitions** (canonical, in `References/processes/`)
- **Active project instances** (living documents in `Active/project/`)
- **Proposals intake** (scanned by Pi-Bolt kanban scanner)
- **Task cards** (in `TaskNotes/Tasks/`)
- **Message board** (SQLite + Markdown in `TaskNotes/Messages/`)
- **Vector DB sync** (ChromaDB at `/home/amti/AiResearch/vectordb`)
- **Cron services** (6 systemd user timers)

## Architecture & Data Flow

```
+-----------------------------------------------------------------+
|                    agent-memory Vault                           |
+-----------------------------------------------------------------+
|  References/processes/     <- CANONICAL process definitions      |
|  Active/project/           <- Living project instances           |
|  Active/proposals/         <- Incoming proposals (scanned)       |
|  Active/scripts/           <- Operational scripts (8 files)      |
|  Reports/                  <- Dated reports (YYYY-MM-DD-*.md)    |
|  Archive/                  <- Read-only historical files         |
+-----------------------------------------------------------------+
                              |
         +--------------------+--------------------+
         v                    v                    v
    +----------+        +------------+       +--------------+
    | TaskNotes|        | vectordb/  |       | systemd      |
    | Tasks/   |<-------| ChromaDB   |       | timers (6)   |
    | Messages/|        | 4 colls    |       +--------------+
    +----------+        +------------+
         |
         v
    +--------------+
    | SQLite DB    |  (TaskNotes/Messages/messages.db)
    | + Markdown   |
    +--------------+
```

**Key Flows:**
1. **Proposal Intake** -> `pibolt-kanban-scanner.sh` (30-min) scans `Active/proposals/`, validates projects against `Active/project/REGISTRY.md`, creates task card in `TaskNotes/Tasks/`, notifies Pi-Bolt
2. **Cron Pipeline** -> `agent-cron.py` (15-min per agent) runs vector-sync, checks message board, advances task gates
3. **Vector Sync** -> `vector-sync.py` increments ChromaDB collections: `task_cards`, `message_threads`, `reports`, `archive_docs`
4. **Idle Detection** -> `task-handover-daemon.sh` (5-min) detects stalled tasks, requests handover

## Key Directories

| Path | Purpose |
|------|---------|
| `agent-memory/References/processes/` | **8 canonical process files** -- never copy/move |
| `agent-memory/Active/project/` | Living project instances (created from process defs) |
| `agent-memory/Active/proposals/` | Incoming proposal markdown files |
| `agent-memory/Active/scripts/` | 8 operational scripts (see below) |
| `agent-memory/Reports/` | All dated reports -- no `local/` folder |
| `agent-memory/Archive/` | Read-only archive |
| `TaskNotes/Tasks/` | Kanban task cards (markdown with frontmatter) |
| `TaskNotes/Messages/` | Message board (SQLite + markdown export) |
| `/home/amti/AiResearch/vectordb/` | ChromaDB persistent store |

## Development Commands

### Cron Services (systemd user)
```bash
# Start all
systemctl --user start omp-cron pi-cron pi_bolt-cron operator-cron pibolt-kanban-scanner task-handover-daemon

# Check status
systemctl --user status omp-cron pibolt-kanban-scanner task-handover-daemon

# View logs
journalctl --user -u pibolt-kanban-scanner -f
```

### Manual Script Execution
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

## Code Conventions & Common Patterns

### Script Locations (Post-Cleanup)
Only **8 active scripts** in `Active/scripts/`:
- `agent-cron.py` / `agent-cron.sh` -- shared cron for Pi, Pi-Bolt, Operator
- `omp-cron.sh` -- OMP standalone orchestration
- `pibolt-kanban-scanner.sh` -- proposal intake + validation
- `task-handover-daemon.sh` -- idle detection
- `agent-message-board.py` -- core message board module
- `message-commands.py` -- `/search`, `/done`, `/blocked`, `/assign`
- `vector-sync.py` -- ChromaDB incremental sync

**Archived:** 18 files moved to `Archive/unused-scripts/` (stress tests, legacy handoff, freebuff, canvas sync, etc.)

### Process Referencing Rule (CRITICAL)
> **All agents MUST reference processes ONLY from `agent-memory/References/processes/`.**

| Acceptable | Unacceptable |
|------------|--------------|
| `References/processes/project-process.md` | `Active/project/project-process.md` |
| `References/processes/kanban-process.md` | `Archive/Agent-Skill-Workflow-Program.md` |
| `References/processes/vectordb-process.md` | Any `Reports/*.md` |

### Agent Name Canonicalization
```python
# From agent-message-board.py
AGENT_ALIASES = {
    "operator": "Operator",
    "omp-bolt": "Pi-Bolt",
    "pi-bolt": "Pi-Bolt",
    "antigravity": "Antigravity",
    "agy": "Antigravity",
    "freebuff": "Freebuff",
}
def canonical_agent(name): return AGENT_ALIASES.get(name.lower(), name)
```

### Task Card Frontmatter Schema
```yaml
id: task-2026-12-09-xxx
title: Descriptive Title
status: proposition|planning|in-progress|verification|final-confirmation|done
priority: high|normal|low
projects:
  - kanban-process
  - vectordb-integration
assignees:
  - Pi-Bolt
next_agent: Pi
tags: [task, proposition]
dateCreated: 2026-12-09T14:30:00Z
dateModified: 2026-12-09T14:30:00Z
subtasks:
  - id: sub-001
    title: ...
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    criteria: "Measurable outcome"
    status: pending
```

### Gate Progression (project-process.md §7)
```
proposition -> planning -> in-progress -> verification -> final-confirmation -> done
    Pi-Bolt      OMP          Assignee         OMP            Operator       OMP
```

## Important Files

| File | Purpose |
|------|---------|
| `References/processes/project-process.md` | Canonical lifecycle (5 goals, 6 stages, 5 rules, 6 gates) |
| `References/processes/kanban-process.md` | Active project process definition (14 sections, 7 ADRs) |
| `References/processes/proposition-process.md` | Proposition intake rules |
| `References/processes/vectordb-process.md` | Vector DB operations |
| `References/processes/message-board.md` | Message board conduct |
| `References/processes/drift-audit.md` | Drift detection (sources common-variables.sh) |
| `References/processes/common-variables.md` | Shared variables (DEDUPE_WINDOW, paths) |
| `Active/project/REGISTRY.md` | Active project registry (validated by scanner) |
| `Active/scripts/pibolt-kanban-scanner.sh` | Proposal intake + project validation |
| `Active/scripts/agent-cron.py` | Shared cron logic for 3 agents |
| `Active/scripts/omp-cron.sh` | OMP board orchestration |
| `Active/scripts/vector-sync.py` | ChromaDB sync (4 collections) |
| `Operation-Guide.md` | File location rules + process reference index |

## Runtime/Tooling Preferences

| Component | Requirement |
|-----------|-------------|
| Python | 3.11+ (system) |
| ChromaDB | Local file-based (`/home/amti/AiResearch/vectordb`) |
| Embedding Model | `bge-small-en-v1.5-f16.gguf` via llama.cpp (~67MB, 384-dim) |
| SQLite | `TaskNotes/Messages/messages.db` |
| Systemd | User services + timers (6 active) |
| YAML | ruamel.yaml for frontmatter parsing |

**No Node.js, no npm, no external APIs** -- local-first architecture.

## Testing & QA

### No Formal Test Suite
- No pytest/unittest files in repo
- Validation via cron logs and manual inspection
- Drift audit serves as regression check

### Verification Commands
```bash
# Check all cron services running
systemctl --user list-timers --all | grep -E "omp-cron|pi-cron|pi_bolt-cron|operator-cron|pibolt-kanban-scanner|task-handover"

# Verify registry parsing
python3 -c "
import re
from pathlib import Path
content = Path('/home/amti/AiResearch/agent-memory/Active/project/REGISTRY.md').read_text()
for m in re.finditer(r'###\s+([^\n]+)\n(?:.*?\n)*?- \*\*ID\*\*: \`([^\`]+)\`\n(?:.*?\n)*?- \*\*Status\*\*: (\w+)', content):
    print(f'{m.group(2)}: {m.group(3)}')
"

# Check vector DB collections
python3 -c "
import chromadb
c = chromadb.PersistentClient('/home/amti/AiResearch/vectordb')
print([col.name for col in c.list_collections()])
"

# Scan proposals directory
ls -la /home/amti/AiResearch/agent-memory/Active/proposals/
```

### Guardrails Against Idle Time

| Mechanism | Schedule | Purpose |
|-----------|----------|---------|
| `pibolt-kanban-scanner` | 30 min (+ backoff 1hr/2hr) | Intake proposals, validate projects |
| `task-handover-daemon` | 5 min | Detect stalled tasks, request handover |
| `omp-cron` | 15 min | Board orchestration, auto-assign stalled |
| `agent-cron` (Pi/Pi-Bolt/Operator) | 15 min | Gate progression, message processing |
| `vector-sync` | Called by agent-cron | Keep ChromaDB current |

**Proposal Validation Guardrail** (in `pibolt-kanban-scanner.sh`):
- Rejects if `projects` field missing or empty
- Rejects if any project not in `Active/project/REGISTRY.md`
- Rejects if any project status = `archived`
- Archives rejected proposals to `Archive/proposals/rejected/`

---

## Current Issue: "Test Proposal with Valid Projects" Not Processed

**Root Cause:** The scanner looks for registry at `/home/amti/AiResearch/agent-memory/Active/projects/registry.md` but the actual registry is at `/home/amti/AiResearch/agent-memory/Active/project/REGISTRY.md` (singular `project`, uppercase `REGISTRY.md`).

**Fix Required:** Update `load_active_projects()` in `pibolt-kanban-scanner.sh` line 29 to point to the correct path.

**Guardrail:** The scanner already validates projects and rejects invalid ones -- the bug is the registry path mismatch causing zero projects loaded, which triggers the "WARNING: No active projects loaded from registry, skipping validation" path (line 51-53), allowing proposals through but without proper project association.