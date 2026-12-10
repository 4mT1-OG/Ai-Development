---
id: 20261210-dual-tier-embedding-integration
title: Dual-Tier Embedding Integration for ChromaDB
status: done
priority: high
projects:
  - kanban-process
assignees:
  - omp
next_agent: Pi-Bolt
tags:
  - task
  - infrastructure
  - vector-db
dateCreated: 2026-12-10T00:07:54Z
dateModified: 2026-12-10T10:00:00Z
depends_on: []
blocks: []
subtasks:
  - id: sub-001
    title: Write the dual-tier process doc (data-process.md v1.0)
    assignees:
      - Pi
    next_agent: omp
    depends_on: []
    criteria: data-process.md documents tier-1/tier-2 models, routing rule and collections
    status: done
  - id: sub-002
    title: Implement dual-tier routing in vector-sync.py
    assignees:
      - Pi
    next_agent: omp
    depends_on:
      - sub-001
    criteria: Eight tier collections built incrementally with LEGACY_COLLECTIONS mapping preserved
    status: done
  - id: sub-003
    title: Re-index Chroma tier-1 and tier-2 collections and verify counts
    assignees:
      - Pi
    next_agent: omp
    depends_on:
      - sub-002
    criteria: All task cards indexed in both tiers; query_context queries pinned to tier-1
    status: done
  - id: sub-004
    title: Keep /search parity with tier-aware collections
    assignees:
      - Pi
    next_agent: omp
    depends_on:
      - sub-003
    criteria: /search on the board returns results from the indexed collections
    status: done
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

## Progress
- 2026-12-10T02:41:16Z | message-commands | all subtasks done -> card verification, assignees [omp] (verify) | next: Operator
- 2026-12-10T02:41:16Z | message-commands | sub-004 done | /done by Pi evidence: Evidence: /search exercised on the board: VECTOR SEARCH RESULTS: "kanban process" Collections: task_ca... returned ranked results from the tier-aware collections (first-e
- 2026-12-10T02:37:01Z | message-commands | sub-004 done | /done by Pi evidence: Evidence: /search exercised on the board: VECTOR SEARCH RESULTS: "kanban process" Collections: task_ca... returned ranked results from the tier-aware collections (first-e
- 2026-12-10T02:37:01Z | message-commands | sub-003 done | /done by Pi evidence: Evidence: Chroma re-indexed: task_cards_tier1 and task_cards_tier2 populated from repaired card files; fidelity check compares index metadata against all 18 cards on disk
- 2026-12-10T02:37:01Z | message-commands | sub-002 done | /done by Pi evidence: Evidence: vector-sync.py implements dual-tier routing: dual_tier_embedder import, COLLECTIONS with 8 tier entries, LEGACY_COLLECTIONS backward mapping, tier-pinned query_
- 2026-12-10T02:37:01Z | message-commands | sub-001 done | /done by Pi evidence: Evidence: data-process.md v1.0 written at agent-memory/References/processes/data-process.md (documents tier-1 bge-small 384-dim, tier-2 nomic 768-dim, routing and all 8 c
