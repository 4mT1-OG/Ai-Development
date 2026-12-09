# Vector Database Process

**Version:** 1.0  
**Status:** Active  
**Owner:** Pi (vector-ops)  
**Last Updated:** 2026-12-09

---

## 1. Purpose

This document defines the operational process for the ChromaDB vector database with llama.cpp bge-small.en.v1.5 embeddings. It serves as the reference for the entire agentic network to understand, query, and maintain the vector store.

The vector DB provides **semantic search** over all agent knowledge:
- Task cards (TaskNotes/Tasks)
- Message board threads (TaskNotes/Messages)
- Reports (agent-memory/Reports)
- Archive documents (agent-memory/Archive/)

---

## 2. Architecture

### 2.1 Components

| Component | Location | Role |
|-----------|----------|------|
| **ChromaDB** | `/home/amti/AiResearch/vectordb` | Persistent vector store (v1.5.9) |
| **Embedding Model** | `/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf` | bge-small.en.v1.5 via llama.cpp (384-dim) |
| **Sync Script** | `agent-memory/Active/scripts/vector-sync.py` | Incremental indexing |
| **Query API** | `/search` command via message board | Agent-facing search |

### 2.2 Collections

| Collection | Source | Count | Description |
|------------|--------|-------|-------------|
| `task_cards` | TaskNotes/Tasks/*.md | 17 | Kanban task cards with frontmatter |
| `message_threads` | TaskNotes/Messages/messages.db | 17 | Conversation threads grouped by task |
| `reports` | agent-memory/Reports/*.md | 4 | Formal agent reports |
| `archive_docs` | agent-memory/Archive/**/*.md | 64 | Archived documents (recursive) |

**Total: 102 vectors** across 4 collections.

### 2.3 Embedding Details

- **Model:** bge-small.en.v1.5 (BAAI General Embedding)
- **Format:** GGUF (llama.cpp compatible)
- **Dimensions:** 384
- **Size:** ~67 MB
- **GPU Layers:** 0 (CPU-only for portability)
- **Context:** 512 tokens (truncated for embedding)

---

## 3. Sync Process

### 3.1 Automatic Sync (Agent Cron)

The vector DB is kept in sync via **agent-cron.py** which runs every 15 minutes for each agent:

```python
# In agent-cron.py (runs on every cron cycle)
try:
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location(
        'vector_sync',
        '/home/amti/AiResearch/agent-memory/Active/scripts/vector-sync.py'
    )
    _vs = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_vs)
    _vs.sync(dry_run=DRY)
except Exception as _e:
    print(f'  vector-sync unavailable: {_e}')
```

**Trigger:** Every cron run (15 min intervals)  
**Scope:** All 4 collections  
**Mode:** Incremental (only changed items re-embedded)

### 3.2 Manual Sync

```bash
# Dry run (show what would change)
python3 agent-memory/Active/scripts/vector-sync.py --dry-run

# Full re-index (force all)
python3 agent-memory/Active/scripts/vector-sync.py --force-full

# Single collection
python3 agent-memory/Active/scripts/vector-sync.py --collection task_cards
```

### 3.3 Incremental Logic

For each source item:
1. Compute stable ID (e.g., `task_<id>`, `thread_<name>`, `report_<filename>`)
2. Compute document text (frontmatter + body, truncated)
3. Check ChromaDB:
   - **New ID** → `add` (embed + insert)
   - **Existing ID, different text** → `upsert` (re-embed + update)
   - **Existing ID, same text** → **skip** (no embedding call)

**Deduplication:** Thread IDs canonicalized (`task-123` → `123`) to prevent duplicates.

---

## 4. Query API (`/search`)

Agents query the vector DB via the message board `/search` command.

### 4.1 Syntax

```
/search <query> [--collection NAME] [--top-k N]
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `<query>` | required | Natural language search query |
| `--collection` | all | Specific collection: task_cards, message_threads, reports, archive_docs |
| `--top-k` | 5 | Number of results |

### 4.2 Examples

```
/search "kanban process status transitions"
/search "vector database configuration" --collection reports --top-k 3
/search "handoff storm archive" --collection archive_docs
```

### 4.3 Response Format

Results are posted as a `system` message to the requesting agent's inbox:

```
VECTOR SEARCH RESULTS: "kanban process status transitions"
Collections: task_cards, message_threads, reports, archive_docs | Top-5

1. [task_cards] task_xxx (score: -0.42)
   Task: Some Task | status: in-progress
   Tags: ['task']
   Preview: Task: Some Task ...

2. [message_threads] thread_xxx (score: -0.50)
   Thread: xxx | Agents: Pi|omp | Messages: 5
   Preview: Thread: xxx Agents: ... Content: ...

3. [reports] report_xxx (score: -0.60)
   Report: Some Report
   Preview: Report: Some Report ...

4. [archive_docs] archive_xxx (score: -0.70)
   Archive: Some Archived Doc | File: proposals/xxx.md
   Preview: Archive: Some Archived Doc ...
```

---

## 5. Agent Network Integration

### 5.1 Access Patterns

| Agent | Use Case | Collections |
|-------|----------|-------------|
| **Pi** | Task planning, research, context retrieval | All |
| **omp** | Process verification, audit trails | task_cards, reports |
| **Pi-Bolt** | Intake triage, proposition analysis | task_cards, message_threads |
| **Operator** | Oversight, decision support | reports, archive_docs |

### 5.2 Best Practices

1. **Query broadly first** — omit `--collection` to search all knowledge
2. **Use natural language** — embeddings understand semantic meaning, not just keywords
3. **Check scores** — results >0.7 are highly relevant; 0.5-0.7 are related
4. **Follow up** — use result IDs to fetch full documents via `coll.get(ids=[...])` or file reads

### 5.3 Local Optimization

- All embeddings run **locally** via llama.cpp (no API calls)
- ChromaDB is **file-based** (no server required)
- Sync runs in **background** during cron (non-blocking)
- Model loaded once per sync (vector-sync); `/search` loads it on demand (bge-small is ~67 MB)

---

## 6. Maintenance

### 6.1 Health Checks

```bash
# Collection counts
python3 -c "
import chromadb
c = chromadb.PersistentClient(path='/home/amti/AiResearch/vectordb')
for name in ['task_cards', 'message_threads', 'reports', 'archive_docs']:
    print(f'{name}: {c.get_collection(name).count()}')
"

# Test embedding
python3 -c "
from llama_cpp import Llama
llm = Llama(model_path='/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf', embedding=True, verbose=False)
print('Embedding dim:', len(llm.embed('test')))
"
```

### 6.2 Rebuild from Scratch

```bash
# 1. Stop cron timers
systemctl --user stop pi-cron.timer omp-cron.timer pi_bolt-cron.timer operator-cron.timer

# 2. Remove DB
rm -rf /home/amti/AiResearch/vectordb

# 3. Full sync
python3 agent-memory/Active/scripts/vector-sync.py --force-full

# 4. Restart cron
systemctl --user start pi-cron.timer omp-cron.timer pi_bolt-cron.timer operator-cron.timer
```

### 6.3 Monitoring

- **Sync failures** appear in cron logs (journalctl --user -u pi-cron)
- **Embedding errors** logged to stdout (check `journalctl --user -u pi-cron -f`)
- **Collection drift** detected by comparing file counts vs vector counts

---

## 7. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| "vector-sync unavailable" | Import path error | Check `agent-memory/Active/scripts/vector-sync.py` exists |
| 0 results for known content | Sync hasn't run | Run `python3 vector-sync.py --force-full` |
| Embedding dimension mismatch | Model changed | Rebuild DB (see 6.2) |
| Out of memory | Model too large | bge-small is 67MB; verify no other llama.cpp processes |
| Duplicate threads | Canonicalization bug | Verify `canonical_thread()` strips `task-` prefix |

---

## 8. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-12-09 | Initial release: ChromaDB + bge-small.en.v1.5, 4 collections, 102 vectors, /search API, cron integration |

---

## 9. Related Documents

- [kanban-process.md](kanban-process.md) — Task lifecycle and cron triggers
- [message-board.md](message-board.md) — Message board and `/search` command
- `agent-memory/Active/scripts/vector-sync.py` — Sync implementation
- `agent-memory/Active/scripts/agent-cron.py` — Cron integration
- `agent-memory/Active/scripts/message-commands.py` — `/search` command handler