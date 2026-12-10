# Extensive Workflows Reference

## Overview
This document catalogs all extensive workflows implemented in the agent orchestration network as of 2026-12-10.

---

## 1. Final-Confirmation Delegation Workflow
**Status**: ✅ Complete
**Files**: `agent-memory/Active/scripts/agent-cron.py` (proactive section)

**Description**: OMP automatically completes subtask-based cards that reach `final-confirmation` when all subtasks are `done` and evidence exists in message board.

**Flow**:
1. OMP cron scans all cards in `final-confirmation` with subtasks
2. Checks all subtasks have `status: done`
3. Verifies evidence in message board (thread without `task-` prefix, content with `/done` or `EVIDENCE:`)
3. Auto-completes: `status: done`, `assignees: [omp]`, `next_agent: omp`, `dateModified: now`
4. Posts `TASK AUTO-COMPLETED` to message board
5. Marks Operator's approval messages as read

**Results**: 10/10 cards auto-completed, Operator pending 1,494 → 30 (98% reduction)

---

## 2. Dual-Tier Embedding Pipeline
**Status**: ✅ Complete
**Files**: 
- `agent-memory/Active/scripts/dual_tier_embedder.py`
- `agent-memory/Active/scripts/vector-sync.py`

**Architecture**:
- **Tier 1**: bge-small.en.v1.5 (384-dim, 512 ctx, ~19 emb/s) - routine indexing
- **Tier 2**: nomic-embed-text-v1.5 (768-dim, 2048 ctx, ~6 emb/s) - long docs, complex queries

**Routing Logic** (`dual_tier_embedder.py`):
- `force_tier2=False` → always Tier 1
- `force_tier2=True` → always Tier 2  
- `force_tier2=None` → auto-route (>300 words → Tier 2)

**Collections** (8 total):
| Source | Tier 1 (384-d) | Tier 2 (768-d) |
|--------|---------------|---------------|
| task_cards | 8 vectors | 8 vectors |
| message_threads | 19 vectors | 19 vectors |
| reports | 17 vectors | 17 vectors |
| archive_docs | 70 vectors | 70 vectors |

**Legacy Compatibility**: `task_cards` → `task_cards_tier1` etc.

---

## 3. Vector Sync Process
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/vector-sync.py`

**Features**:
- Incremental sync (only changed items re-embedded)
- 8 dual-tier collections
- Auto-creates collections with correct dimensions
- Deduplication by ID
- Stale pruning
- Dry-run mode
- Tier-aware embedding (passes `force_tier2` per collection)

**Trigger**: Automatic via `agent-cron.py` every 15 min

---

## 4. Search Command (`/search`)
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/message-commands.py` (`act_search`)

**Syntax**:
```
/search <query> [--collection NAME] [--top-k N] [--tier 1|2|auto]
```

**Tier Routing**:
- `--tier 1`: Fast, 384-dim (bge-small)
- `--tier 2`: Deep, 768-dim (nomic)
- `--tier auto`: Auto-routes (long queries → Tier 2)

**Collections Queried**:
- `--tier 1`: `*_tier1` collections
- `--tier 2`: `*_tier2` collections
- Legacy names map to Tier 1

**Output**: Formatted results with scores, metadata, previews

---

## 5. Task Registry (YAML Anchor Fix)
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/task_registry.py`

**Problem**: YAML anchors/aliases (`*id001`, `&id001`) broke `yaml.safe_load`

**Solution**: Regex-based frontmatter parsing (`parse_frontmatter` function)
- Extracts: id, status, title, priority, assignees, next_agent, projects, tags, depends_on, blocks, subtasks
- Handles multi-line lists, anchors, aliases
- Returns dict instead of YAML-parsed object

---

## 6. Stall Monitor
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/stall_monitor.py`

**Function**: Detects stalled tasks and sends handoff requests
- Runs every 5 min via `stall-monitor.timer`
- Detects idle agents (>5 min or task untouched >30 min)
- Sends handoff requests with structured fields
- Uses fixed `task_registry.py` for task scanning

**Timer**: `stall-monitor.timer` (every 5 min)

---

## 6. Pi-Bolt Kanban Scanner
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/pibolt-kanban-scanner.sh`

**Function**: 
- Scans `agent-memory/Active/proposals/` for new propositions
- Validates project association via `REGISTRY.md`
- Creates task cards in `TaskNotes/Tasks/`
- Notifies Pi-Bolt via message board

**Timer**: `pibolt-kanban-scanner.timer` (every 30 min)

---

## 7. Agent Cron (OMP, Pi, Pi-Bolt, Operator)
**Status**: ✅ Complete
**Files**: 
- `agent-memory/Active/scripts/agent-cron.py`
- `agent-memory/Active/scripts/agent-cron.sh`

**Agents**: omp, Pi, Pi-Bolt, Operator
**Interval**: 15 min each (staggered via timers)

**Functions per agent**:
- **OMP**: Proactive auto-complete, stalled task fallback, coordination
- **Pi**: Planning, plan review, research
- **Pi-Bolt**: Execution, file ops, message board commands
- **Operator**: Final approval gate

**Timers** (15 min each):
- `omp-agent-cron.timer`
- `pi-agent-cron.timer` 
- `pibolt-agent-cron.timer`
- `operator-agent-cron.timer`

---

## 8. Task Handover Daemon
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/task-handover-daemon.sh`

**Function**: Sends one-per-state handoff notifications (not status changes)
- Runs every 5 min via `task-handover-daemon.timer`
- Sends handoff requests, notifications, completion notices
- Notification-only, never sets status

**Timer**: `task-handover-daemon.timer` (every 5 min)

---

## 9. Message Board System
**Status**: ✅ Complete
**Files**: 
- `agent-memory/Active/scripts/agent-message-board.py`
- `agent-memory/Active/scripts/message-commands.py`

**Features**:
- SQLite backend (`TaskNotes/Messages/messages.db`)
- Thread = task_id (canonical, no `task-` prefix)
- Message lifecycle: `pending` → `read` → `duplicate`
- Deduplication (30 min window)
- Commands: `/done`, `/blocked`, `/assign`, `/status`, `/search`
- Markdown export for Obsidian viewing

---

## 10. Dual-Tier Embedding Router
**Status**: ✅ Complete
**File**: `agent-memory/Active/scripts/dual_tier_embedder.py`

**Thread-local model instances** (llama.cpp not thread-safe):
- Tier 1: bge-small (384-dim, n_ctx=512, n_gpu_layers=35)
- Tier 2: nomic (768-dim, n_ctx=2048, n_gpu_layers=35)

**API**:
- `embed(text, force_tier2=False)` → vector
- `embed_with_tier(text, force_tier2=None)` → (vector, tier)
- `should_use_tier2(text)` → bool (auto-route >300 words)

---

## Systemd Timer Summary (7 Active)

| Timer | Interval | Service |
|-------|----------|---------|
| `omp-agent-cron.timer` | 15 min | `omp-agent-cron.service` |
| `pi-agent-cron.timer` | 15 min | `pi-agent-cron.service` |
| `pibolt-agent-cron.timer` | 15 min | `pibolt-agent-cron.service` |
| `operator-agent-cron.timer` | 15 min | `operator-agent-cron.service` |
| `pibolt-kanban-scanner.timer` | 30 min | `pibolt-kanban-scanner.service` |
| `stall-monitor.timer` | 5 min | `stall-monitor.service` |
| `task-handover-daemon.timer` | 5 min | `task-handover-daemon.service` |

**Disabled**: `agent-cron-all.timer` (redundant)

---

## Process Documents

| Document | Status | Purpose |
|----------|--------|---------|
| `kanban-process.md` | ✅ v5.0 | Core task lifecycle |
| `message-board.md` | ✅ v2.0 | Communication protocol |
| `project-process.md` | ✅ | Project lifecycle |
| `memory-process.md` | ✅ v1.0 | Memory lifecycle |
| `vectordb-process.md` | ✅ v1.0 | Vector DB (superseded by data-process.md) |
| `data-process.md` | ✅ v1.0 | Dual-tier embeddings + fine-tuning |

---

## Current Limitations

| Limitation | Cause | Resolution |
|------------|-------|------------|
| GPU acceleration | NVIDIA kernel module not loaded | `sudo apt install linux-headers-$(uname -r) dkms` + reboot (root) |
| Fine-tuning | nomic model + PEFT version mismatch | Switch to BGE/E5 or use llama-cpp-python embeddings |
| Archive tier 2 sync | CPU-only embeddings (~30 min) | GPU acceleration or accept CPU |

---

## Verification Commands

```bash
# ChromaDB health
python3 -c "import chromadb; c=chromadb.PersistentClient(path='vectordb'); [print(f'{n}: {c.get_collection(n).count()}') for n in ['task_cards_tier1','task_cards_tier2','message_threads_tier1','message_threads_tier2','reports_tier1','reports_tier2','archive_docs_tier1','archive_docs_tier2']]"

# Operator pending
sqlite3 TaskNotes/Messages/messages.db "select count(*) from messages where to_agent='Operator' and status='pending'"

# Task statuses
python3 -c "import pathlib, re; [print(f'{re.search(r\"id:\s*(.+)\", p.read_text()).group(1)}: {re.search(r\"status:\s*(.+)\", p.read_text()).group(1)}') for p in pathlib.Path('TaskNotes/Tasks').glob('*.md') if '202612' in p.name]"

# Systemd timers
systemctl --user list-timers --no-pager
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Sync vectors | `python3 agent-memory/Active/scripts/vector-sync.py --force-full` |
| Dry-run sync | `python3 agent-memory/Active/scripts/vector-sync.py --dry-run` |
| Search | `/search "query" --tier 1` |
| OMP cron | `python3 agent-memory/Active/scripts/agent-cron.py omp` |
| Check Operator pending | `python3 agent-memory/Active/scripts/agent-message-board.py unread Operator` |
| Systemd status | `systemctl --user list-timers --no-pager` |

---

*Generated: 2026-12-10 | System Version: 1.0*
