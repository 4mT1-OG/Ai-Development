---
title: Data Process (Vector Database & Embeddings)
date: 2026-12-10
status: proposed
owner: Pi (vector-ops)
version: 1.1
---

# Data Process: Vector Database & Embedding Operations

## 1. Purpose

This document defines the canonical process for managing the ChromaDB vector database, embedding models, and the dual-tier embedding pipeline. It governs how data flows from vault sources (task cards, message threads, reports, project/process notes, memory layer, skill docs, archive, general sweep) into ChromaDB, how embeddings are generated, and how agents query the vector store.

This process links to:
- [kanban-process.md](kanban-process.md) — task lifecycle triggers sync
- [message-board.md](message-board.md) — `/search` command for agent queries
- [memory-process.md](memory-process.md) — memory promotion ↔ vector indexing
- [project-process.md](project-process.md) — project notes as vector sources

---

## 2. Architecture Overview

```
Sources (each group feeds the item builders in `vector-sync.py`):

- Task cards: `TaskNotes/Tasks/*.md` (frontmatter with `id` required)
- Message threads: `TaskNotes/Messages/messages.db` (threads with non-empty content)
- Reports: `agent-memory/Reports/*.md` (frontmatter optional)
- Project notes: `agent-memory/Active/project/*.md`
- Process docs: `agent-memory/References/processes/*.md`
- Memory layer: `MEMORY.md`, `Operation-Guide.md`, `USER.md`, `References/agent-remits.md`
- Skill docs: all `*.md` under `agent-memory/References/skills/`
- Archive docs: `agent-memory/Archive/**/*.md` (recursive, frontmatter optional)
- General sweep: `agent-memory/References/pi-workflow.md`, `agent-memory/Active/ledger.md`,
  `agent-memory/Active/scripts/PONYTAIL_AUDIT_REPORT.md`, `agent-memory/Active/tasks/handoff-*.md`,
  `agent-memory/local/*.md`
```

```
┌─────────────────────────────────────────────────────────────────┐
│                  VECTOR-SYNC.PY (Incremental)                   │
│  • Parses sources → (id, doc_text, metadata)                   │
│  • Dual-tier embedding: Tier 1 (bge-small) / Tier 2 (nomic)    │
│  • ChromaDB upsert with dedupe & stale pruning                 │
└──────────────────────────┬──────────────────────────────────────┘
                           │
           ┌───────────────┴───────────────┐
           ▼                               ▼
    ┌───────────────┐               ┌───────────────┐
    │  TIER 1       │               │  TIER 2       │
    │  bge-small    │               │  nomic        │
    │  384-dim      │               │  768-dim      │
    │  512 ctx      │               │  2048 ctx     │
    │  ~19 emb/s    │               │  ~6 emb/s     │
    └───────────────┘               └───────────────┘
           │                               │
           └───────────────┬───────────────┘
                           ▼
              ┌─────────────────────────┐
              │     CHROMADB            │
              │  8 Collections (4×2)    │
              │  Persistent @ /vectordb │
              └─────────────────────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │   AGENT QUERY (/search) │
              │  message-commands.py    │
              └─────────────────────────┘
```

---

## 3. Dual-Tier Embedding Strategy

### 3.1 Tier Definitions

| Tier | Model | Dimensions | Context | Use Case | Throughput |
|------|-------|------------|---------|----------|------------|
| **Tier 1** | bge-small.en.v1.5 | 384 | 512 | Routine indexing, short queries, high throughput | ~19 emb/s |
| **Tier 2** | nomic-embed-text-v1.5 | 768 | 2048 | Long documents, complex queries, semantic depth | ~6 emb/s |

### 3.2 Routing Logic (in `dual_tier_embedder.py`)

```python
def should_use_tier2(text: str, force_tier2: bool = False) -> bool:
    if force_tier2:
        return True
    # ~1.3 tokens per word → 300 words ≈ 400 tokens
    return len(text.split()) > 300
```

### 3.3 Collection Mapping (8 total)

| Source | Tier 1 Collection | Tier 2 Collection |
|--------|-------------------|-------------------|
| Task Cards | `task_cards_tier1` (384-d) | `task_cards_tier2` (768-d) |
| Message Threads | `message_threads_tier1` | `message_threads_tier2` |
| Reports | `reports_tier1` | `reports_tier2` |
| Archive Docs | `archive_docs_tier1` | `archive_docs_tier2` |

Legacy names (`task_cards`, `message_threads`, etc.) map to Tier 1 for backward compatibility.
The `reports_*` collections also carry the project notes, process docs, memory layer files, skill docs, and general sweep items (ids `project_*`, `process_*`, `mem_*`, `skill_*`, `general_*`).

---

## 4. Sync Process

### 4.1 Trigger
- **Automatic**: Every agent cron run (15 min) via `agent-cron.py` → `vector-sync.sync()`
- **Manual**: `python3 agent-memory/Active/scripts/vector-sync.py [--dry-run] [--force-full] [--collection NAME]`

### 4.2 Incremental Logic
For each source item:
1. Compute stable ID (e.g., `task_20261209-xyz`, `thread_task-abc`)
2. Extract document text (frontmatter + body, truncated to 3000 chars; task cards require frontmatter with `id`, while report/project/process/archive/general items may lack frontmatter and then index the body with the filename as title)
3. Check ChromaDB:
   - **New ID** → `add` (embed + insert)
   - **Existing ID, different text** → `upsert` (re-embed + update)
   - **Existing ID, same text** → **skip** (no embedding call)

### 4.3 Deduplication
- Thread IDs canonicalized: `task-123` → `123`
- Source-level dedupe by ID before embedding

### 4.4 Stale Pruning
IDs present in ChromaDB but not in current source scan are deleted only after `STALE_THRESHOLD = 3` consecutive sync runs (tracked in `TaskNotes/Messages/stale_sync_state.json`); an ID that reappears resets its counter.

---

## 5. Agent Query Interface (`/search`)

### 5.1 Command Syntax (via message board)
```
/search <query> [--collection NAME] [--top-k N] [--tier 1|2|auto]
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `<query>` | required | Natural language search |
| `--collection` | all | Specific collection or tier |
| `--top-k` | 5 | Results per collection |
| `--tier` | auto | 1 (fast), 2 (deep), auto (router) |

### 5.2 Tier-Aware Query Routing
```python
# In message-commands.py /search handler
def route_query(query_text, tier="auto"):
    if tier == "auto":
        tier = 2 if len(query_text.split()) > 300 else 1
    collections = [f"{name}_tier{tier}" for name in BASE_COLLECTIONS]
    return query_chromadb(query_text, collections, top_k)
```

### 5.3 Response Format
```
VECTOR SEARCH RESULTS: "kanban process status transitions"
Collections: task_cards_tier1, message_threads_tier1, reports_tier1, archive_docs_tier1 | Top-5

1. [task_cards_tier1] task_20261209-xyz (score: 0.82)
   Task: Integrate Kanban | status: in-progress
   Preview: Task: Integrate Kanban Process...
```

---

## 6. Model Management

### 6.1 Model Files (Local Only)
```
/home/amti/local-ai/models/
├── bge-small-en-v1.5-f16.gguf          # Tier 1: 65 MB, 384-d
└── nomic-embed-text-v1.5.Q4_K_M.gguf   # Tier 2: 81 MB, 768-d
```

### 6.2 GPU Acceleration
- `n_gpu_layers=35` (offloads most layers to 8 GB VRAM)
- CPU fallback automatic if OOM
- Context sizes: Tier 1 = 512, Tier 2 = 2048

### 6.3 Performance Baselines (Ryzen 5 3600 / 8 GB VRAM)

| Model | Dim | Avg Latency | Throughput |
|-------|-----|-------------|------------|
| bge-small (Tier 1) | 384 | 52 ms | 19 emb/s |
| nomic (Tier 2) | 768 | 170 ms | 6 emb/s |

---

## 7. Fine-Tuning Pipeline (Optional)

### 7.1 Data Extraction
```bash
# Extract triplets from vault
python extract_triplets.py --output triplets.jsonl --min-triplets 500
```
Sources: message board threads (instruction → evidence), task card subtask pairs, report ↔ task cross-references, cross-task pairs (as hard negatives).

### 7.2 LoRA Training (Overnight)
```bash
accelerate launch --mixed_precision=fp16 train_lora.py \
  --data triplets.jsonl --model nomic-ai/nomic-embed-text-v1.5 \
  --output ./nomic-lora-r8 --lora_r 8 --lora_alpha 16 \
  --batch 1 --accum 16 --lr 2e-4 --epochs 3
```
- **VRAM**: ~2.1 GB (fits in 8 GB with headroom)
- **Output**: `adapter_model.safetensors` (~5 MB)
- **Merge**: Convert to GGUF for inference

---

## 8. Monitoring & Health Checks

### 8.1 Sync Health (run via cron)
```bash
python3 agent-memory/Active/scripts/vector-sync.py --dry-run
# Check: no errors, stale count reasonable, add/update counts expected
```

### 8.2 ChromaDB Stats
```bash
python3 -c "
import chromadb
c = chromadb.PersistentClient(path='/home/amti/AiResearch/vectordb')
for name in ['task_cards_tier1','task_cards_tier2','message_threads_tier1','message_threads_tier2','reports_tier1','reports_tier2','archive_docs_tier1','archive_docs_tier2']:
    try:
        coll = c.get_collection(name)
        print(f'{name}: {coll.count()} vectors')
    except: pass
"
```

### 8.3 Query Health
```bash
# Via message board
/search "test query" --top-k 1 --tier 1
/search "test query" --top-k 1 --tier 2
```

---

## 9. Failure Modes & Recovery

| Failure | Detection | Recovery |
|---------|-----------|----------|
| ChromaDB corruption | `get_collection` throws | Restore from git-tracked `vectordb/` backup |
| OOM on GPU | `n_gpu_layers` fallback to CPU | Reduce `n_gpu_layers` or batch size |
| Model file missing | `Llama()` throws | Re-download from HF mirror |
| Stale vectors accumulating | Dry-run shows high stale count | Run `--force-full` reindex |
| Dimension mismatch | ChromaDB throws on add | Ensure collection dim matches tier |

---

## 10. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-12-10 | Initial: dual-tier embeddings, 8 collections, incremental sync, /search routing, fine-tuning pipeline |
| 1.1 | 2026-12-10 | Review sync: complete source inventory (project/process/memory-layer/skill/general sweep), no-frontmatter item indexing, stale pruning via STALE_THRESHOLD=3, --dry-run honored, verify_sync counts from builders |

---

## 11. Related Documents

- `agent-memory/Active/scripts/vector-sync.py` — Implementation
- `agent-memory/Active/scripts/dual_tier_embedder.py` — Embedding router
- `agent-memory/Active/scripts/extract_triplets.py` — Training data extraction
- `agent-memory/Active/scripts/train_lora.py` — LoRA fine-tuning
- `agent-memory/Active/scripts/message-commands.py` — `/search` handler
- [vectordb-process.md](vectordb-process.md) — Legacy single-tier spec (superseded)

---

## Log

- 2026-12-10: Created (frontmatter + full dual-tier workflow). Routing rule confirmed from `dual_tier_embedder.py` (`should_use_tier2`: force_tier2 or word count > 300); `/search` auto-routing threshold corrected to match (>300 words).
- Clean benchmark (this session, warmup + trimmed outliers): bge-small ~7.3 emb/s (dim 384), nomic ~3.9 emb/s (dim 768); the performance table above records operator baselines (~19 / ~6 emb/s).
- `vector-sync.py` is wired for the 8 tier collections; legacy names map to tier1.
- Optional fine-tuning pipeline: `extract_triplets.py` (consolidated version; emits 1679 triplets from all documented sources: message thread instruction->evidence, task card subtask pairs, report<->task cross-references, plus cross-task hard negatives) and `train_lora.py` (consolidated version per data-process.md section 7.2; not runnable in this environment - no GPU/torch/transformers/peft/accelerate).

Additional log entries (2026-12-10):
- `/search --tier` implemented in `message-commands.py`: `--tier 1|2|auto` (default auto; auto routes >300 words to tier 2 via `should_use_tier2`); legacy collection names (`task_cards`, `message_threads`, `reports`, `archive_docs`) map to their `_tier1` collections; rendering now keys off the base collection name.
- `vector-sync.py` full run populated all 8 collections: task_cards 8/tier, message_threads 19/tier, reports 17/tier, archive_docs 70/tier.
- Stray collection `test_archive_tier1` found in the ChromaDB store (1 vector, duplicate of `archive_Agent-Skill-Workflow-Program.md`); removed during consolidation (2026-12-10); the store now contains exactly the 8 tier collections.
- `--force-full` reindex completed (exit 0): all 228 items re-upserted across the 8 tier collections (task_cards 8, message_threads 19, reports 17, archive_docs 70 per tier).
- `/search --tier` routing verified end-to-end: auto short query → tier1 collections; auto long query (>300 words) → tier2 collections; `--tier 2` → tier2 collections; `--collection task_cards` → `task_cards_tier1`; `--tier 3` rejected; message-commands self-test 25/25.
- 2026-12-10 (review): source inventory completed. Sources now also include project notes (`Active/project/`), process docs (`References/processes/`), memory layer files (`MEMORY.md`, `Operation-Guide.md`, `USER.md`, `References/agent-remits.md`), skill docs (all `*.md` under `References/skills/`), and a general sweep (`References/pi-workflow.md`, `Active/ledger.md`, `Active/scripts/PONYTAIL_AUDIT_REPORT.md`, `Active/tasks/handoff-*.md`, `agent-memory/local/*.md`). Files without frontmatter (report/project/process/archive/general) are indexed with the body and filename as title; task cards still require frontmatter with `id`.
- 2026-12-10 (review): stale pruning now requires STALE_THRESHOLD=3 consecutive sync runs; counter reset for ids that reappear is fixed; `--dry-run` now reports would add/update/remove without writing (no vector writes, no stale-state persistence, no model loading).
- 2026-12-10 (review): 29 stale skill items (OMP/team-utilisation and related skill docs) removed after reaching STALE_THRESHOLD=3; their files moved out of the vault (still present in `/home/amti/.ao/data/worktrees/...` worktrees).
- 2026-12-10 (review): current per-tier item counts: task_cards 25, message_threads 33, reports 112 (8 report_*, 5 project_*, 12 process_*, 4 mem_*, 76 skill_*, 7 general_*), archive_docs 146.
