---
id: 20261210-dual-tier-embedding-integration
title: Dual-Tier Embedding Integration for ChromaDB
status: planning
priority: high
projects:
  - kanban-process
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-10T00:07:54Z
dateModified: 2026-12-10T00:10:52Z
subtasks: []
---
---
id: 20261210-dual-tier-embedding-integration
title: Dual-Tier Embedding Integration for ChromaDB
status: proposition
priority: high
projects:
- kanban-process
assignees: []
next_agent: Pi-Bolt
tags:
- task
- infrastructure
- vector-db
dateCreated: 2026-12-10T00:00:00Z
dateModified: 2026-12-10T00:00:00Z
depends_on: []
blocks: []
---

# Dual-Tier Embedding Integration for ChromaDB

## Objective
Integrate dual-tier embedding pipeline (Tier 1: bge-small 384-dim, Tier 2: nomic 768-dim) into ChromaDB vector-sync, creating 8 collections with automatic tier routing based on document length/complexity.

## Background
- Current: Single-tier bge-small (384-dim) for all collections
- Models available locally: bge-small (Tier 1) + nomic-embed-text-v1.5 (Tier 2)
- Hardware: Ryzen 5 3600 / 32 GB RAM / 8 GB VRAM — both models fit with GPU acceleration
- Performance: Tier 1 ~19 emb/s, Tier 2 ~6 emb/s
- New process doc: `agent-memory/References/processes/data-process.md` (v1.0)

## Required Work

### 1. Dual-Tier Embedder Module (DONE)
- `agent-memory/Active/scripts/dual_tier_embedder.py` — routing logic + model loading
- Tier 1: bge-small (384-d, 512 ctx, ~19 emb/s)
- Tier 2: nomic (768-d, 2048 ctx, ~6 emb/s)
- Auto-routes: >300 words → Tier 2

### 2. Vector-Sync Integration (IN PROGRESS)
- Update `agent-memory/Active/scripts/vector-sync.py` for 8 collections
- Collections: `{task_cards,message_threads,reports,archive_docs}_tier{1,2}`
- Legacy names map to Tier 1 for backward compatibility
- Sync function uses dual-tier embedder with tier-aware collections

### 3. Search Command Integration (TODO)
- Update `agent-memory/Active/scripts/message-commands.py` `/search` handler
- Add `--tier 1|2|auto` flag
- Query routing: short queries → Tier 1, long/complex → Tier 2

### 4. Fine-Tuning Pipeline (OPTIONAL)
- `extract_triplets.py` — extract (anchor, pos, neg) from vault
- `train_lora.py` — LoRA r=8 on nomic (overnight, ~2 GB VRAM)
- Merge adapter → GGUF for production

### 5. Monitoring & Health Checks (TODO)
- Dry-run sync validation
- ChromaDB stats per collection
- Query latency tracking per tier

## Acceptance Criteria
- [ ] vector-sync.py runs `--dry-run` without errors for all 8 collections
- [ ] `--force-full` reindex completes, populates tier1/tier2 collections
- [ ] `/search` command works with `--tier 1|2|auto` flag
- [ ] Tier routing: short queries → Tier 1, long docs → Tier 2
- [ ] Legacy collection names still work (backward compatibility)
- [ ] No regression in existing agent workflows

## Dependencies
- Models in place: `/home/amti/local-ai/models/` (bge-small + nomic)
- Process doc: `agent-memory/References/processes/data-process.md` (v1.0)

## Evidence Location
All coordination in thread `task-20261210-dual-tier-embedding-integration`
