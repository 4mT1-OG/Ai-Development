#!/usr/bin/env python3
"""vector-sync.py - Incremental vector synchronization for ChromaDB.

Syncs Obsidian vault content (task cards, message threads, reports,
project notes, process docs, memory layer, skill docs, archive, general
sweep) to ChromaDB with incremental updates. An item is (re-)embedded only when its computed id is missing from
the target collection or its computed document text differs from the stored
one. --dry-run reports what would change without writing.

Usage:
  python3 vector-sync.py [--dry-run] [--force-full] [--collection COLLECTION]

Environment:
  DRY_RUN=1     Same as --dry-run
  FORCE_FULL=1  Same as --force-full
"""

import os
import sys
import re
import json
import sqlite3
import argparse
from pathlib import Path

import chromadb
import yaml
import os
import sys
import argparse
import hashlib
import sqlite3
import chromadb
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Generator, Any

# Add scripts directory for dual-tier embedder
sys.path.insert(0, str(Path(__file__).parent))
from dual_tier_embedder import embed, embed_with_tier, should_use_tier2

# Stale deletion guard - track missing items across sync runs
STALE_STATE_FILE = Path("/home/amti/AiResearch/TaskNotes/Messages/stale_sync_state.json")
STALE_THRESHOLD = 3  # Number of consecutive syncs before deletion

def load_stale_state():
    """Load persistent stale tracking state."""
    if STALE_STATE_FILE.exists():
        try:
            return json.loads(STALE_STATE_FILE.read_text())
        except Exception:
            return {}
    return {}

def save_stale_state(state):
    """Save persistent stale tracking state."""
    STALE_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STALE_STATE_FILE.write_text(json.dumps(state, indent=2))

# Configuration

VAULT = Path("/home/amti/AiResearch")
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"
TASKS_DIR = VAULT / "TaskNotes" / "Tasks"
REPORTS_DIR = VAULT / "agent-memory" / "Reports"
PROCESSES_DIR = VAULT / "agent-memory" / "References" / "processes"
PROJECTS_DIR = VAULT / "agent-memory" / "Active" / "project"
ARCHIVE_DIR = VAULT / "agent-memory" / "Archive"
AGENT_MEMORY_DIR = VAULT / "agent-memory"
MEMORY_LAYER_FILES = [
    AGENT_MEMORY_DIR / "MEMORY.md",
    AGENT_MEMORY_DIR / "Operation-Guide.md",
    AGENT_MEMORY_DIR / "USER.md",
    AGENT_MEMORY_DIR / "References" / "agent-remits.md",
]
SKILLS_DIR = AGENT_MEMORY_DIR / "References" / "skills"
CHROMA_PATH = VAULT / "vectordb"

# Embedding configuration
EMBEDDING_MODEL_TIER1 = "/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf"  # 384-dim
EMBEDDING_MODEL_TIER2 = "/home/amti/local-ai/models/nomic-embed-text-v1.5.Q4_K_M.gguf"  # 768-dim
# Collections (dual-tier: tier1=384-dim, tier2=768-dim)
COLLECTIONS = {
    "task_cards_tier1": {"source": "TaskNotes/Tasks", "id_prefix": "task_", "tier": 1, "dim": 384},
    "task_cards_tier2": {"source": "TaskNotes/Tasks", "id_prefix": "task_", "tier": 2, "dim": 768},
    "message_threads_tier1": {"source": "TaskNotes/Messages/messages.db", "id_prefix": "thread_", "tier": 1, "dim": 384},
    "message_threads_tier2": {"source": "TaskNotes/Messages/messages.db", "id_prefix": "thread_", "tier": 2, "dim": 768},
    "reports_tier1": {"source": "agent-memory/Reports", "id_prefix": "report_", "tier": 1, "dim": 384},
    "reports_tier2": {"source": "agent-memory/Reports", "id_prefix": "report_", "tier": 2, "dim": 768},
    "archive_docs_tier1": {"source": "agent-memory/Archive", "id_prefix": "archive_", "tier": 1, "dim": 384},
    "archive_docs_tier2": {"source": "agent-memory/Archive", "id_prefix": "archive_", "tier": 2, "dim": 768},
}

# Legacy collection names for backward compatibility
LEGACY_COLLECTIONS = {
    "task_cards": "task_cards_tier1",
    "message_threads": "message_threads_tier1",
    "reports": "reports_tier1",
    "archive_docs": "archive_docs_tier1",
}

# ===== source parsing helpers =====

def parse_frontmatter(text):
    """Return (frontmatter_dict, body) or (None, None) if no frontmatter."""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None, None
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None, None
    if not isinstance(fm, dict):
        return None, None
    body = text.split("---", 2)[-1] if "---" in text else ""
    return fm, body


def file_items(directory, recursive=False):
    """Yield .md file paths under directory (optionally recursive)."""
    if recursive:
        return sorted(Path(directory).glob("**/*.md"))
    return sorted(Path(directory).glob("*.md"))


def canonical_thread(thread_id):
    """Normalize thread ID (strip task- prefix)."""
    return thread_id[5:] if thread_id.startswith("task-") else thread_id


# ===== source item builders: each yields (id, doc_text, metadata) =====

def build_task_card_items():
    for f in file_items(TASKS_DIR):
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not fm or not fm.get("id"):
            continue
        task_id = fm["id"]
        title = fm.get("title", f.stem)
        body_text = f"Task: {title}\n\n{body[:2000]}"
        meta = {
            "id": task_id,
            "title": title,
            "status": fm.get("status", ""),
            "assignees": str(fm.get("assignees", [])),
            "next_agent": fm.get("next_agent", ""),
            "tags": str(fm.get("tags", [])),
            "projects": str(fm.get("projects", [])),
            "source": "task_card",
        }
        yield f"task_{task_id}", body_text, meta


def build_message_thread_items():
    import sqlite3
    db = sqlite3.connect(str(DB_PATH))
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT thread, GROUP_CONCAT(content, ' ') as content, "
        "GROUP_CONCAT(from_agent, '|') as agents, "
        "MAX(created_at) as last_activity, COUNT(*) as msg_count "
        "FROM messages WHERE status != 'duplicate' GROUP BY thread"
    ).fetchall()
    db.close()
    for row in rows:
        thread_id = row["thread"]
        content = row["content"] or ""
        if not content or not content.strip():
            continue
        thread_name = canonical_thread(thread_id)
        doc_text = (
            f"Thread: {thread_name}\n"
            f"Agents: {row['agents']}\n"
            f"Messages: {row['msg_count']}\n"
            f"Content: {content[:3000]}"
        )
        meta = {
            "thread_id": thread_name,
            "agents": row["agents"],
            "msg_count": row["msg_count"],
            "last_activity": row["last_activity"],
            "source": "message_thread",
        }
        yield f"thread_{thread_name}", doc_text, meta


def build_memory_layer_items():
    """Index the agent-memory core layer files (MEMORY.md, Operation-Guide.md,
    USER.md, References/agent-remits.md) and all skill docs under
    References/skills/ (memory consolidation: extract context + learn skills)."""
    for path in MEMORY_LAYER_FILES:
        if not path.is_file():
            continue
        text = path.read_text()
        fm, _ = parse_frontmatter(text)
        title = fm.get("title", path.name) if fm else path.name
        doc_text = f"Memory Layer: {title}\n\n{text[:3000]}"
        meta = {"title": title, "source": "memory_layer", "file": path.name}
        yield f"mem_{path.name}", doc_text, meta
    if SKILLS_DIR.exists():
        for f in sorted(SKILLS_DIR.glob("**/*.md")):
            text = f.read_text()
            title = f.name
            doc_text = f"Skill: {title}\n\n{text[:3000]}"
            meta = {"title": title, "source": "skill",
                    "file": f.relative_to(VAULT).as_posix()}
            yield f"skill_{f.relative_to(SKILLS_DIR).as_posix().replace('/', '_')}", \
                   doc_text, meta


def build_report_items():
    # Index both Reports/ and Active/project/ (project notes per projects-process.md)
    for f in file_items(REPORTS_DIR):
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not fm:
            # No frontmatter (e.g. bare report) - index the body
            if not text.strip():
                continue
            fm = {}
            body = text
        title = fm.get("title", f.name)
        doc_text = f"Report: {title}\n\n{body[:3000]}"
        meta = {
            "title": title,
            "source": "report",
            "file": f.name,
        }
        yield f"report_{f.name}", doc_text, meta
    
    # Project notes from Active/project/
    if PROJECTS_DIR.exists():
        for f in file_items(PROJECTS_DIR):
            text = f.read_text()
            fm, body = parse_frontmatter(text)
            if not fm:
                # No frontmatter - index the body
                if not text.strip():
                    continue
                fm = {}
                body = text
            title = fm.get("title", f.name)
            doc_text = f"Project Note: {title}\n\n{body[:3000]}"
            meta = {
                "title": title,
                "source": "project_note",
                "file": f.name,
                "project_id": fm.get("id", f.stem),
                "status": fm.get("status", ""),
                "owner": fm.get("owner", ""),
                "lifecycle": fm.get("lifecycle", ""),
            }
            yield f"project_{f.stem}", doc_text, meta
    
    # Process docs from References/processes/ (kanban-process.md, message-board.md,
    # project-process.md, vectordb-process.md, and any other process reference docs)
    if PROCESSES_DIR.exists():
        for f in file_items(PROCESSES_DIR):
            text = f.read_text()
            fm, body = parse_frontmatter(text)
            if not fm:
                # No frontmatter (e.g. PROCESS.md style) - still index the body
                if not text.strip():
                    continue
                fm = {}
                body = text
            title = fm.get("title", f.name)
            doc_text = f"Process Doc: {title}\n\n{body[:3000]}"
            meta = {
                "title": title,
                "source": "process_doc",
                "file": f.name,
            }
            yield f"process_{f.name}", doc_text, meta

    # Memory layer core files and skill docs
    yield from build_memory_layer_items()
    # General data sweep: uncovered vault .md files
    yield from build_general_items()


def build_archive_doc_items():
    for f in file_items(ARCHIVE_DIR, recursive=True):
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not fm:
            # No frontmatter - index the body
            if not text.strip():
                continue
            fm = {}
            body = text
        title = fm.get("title", f.name)
        rel_path = f.relative_to(ARCHIVE_DIR).as_posix()
        doc_text = f"Archive: {title}\n\n{body[:3000]}"
        meta = {
            "title": title,
            "source": "archive",
            "file": rel_path,
        }
        yield "archive_" + rel_path.replace('/', '_'), doc_text, meta


def build_general_items():
    """Index vault .md files not covered by the structured sources:
    References/pi-workflow.md, Active/ledger.md, Active/scripts/PONYTAIL_AUDIT_REPORT.md,
    Active/tasks/handoff-20261210-orchestration-complete.md, and agent-memory/local/**."""
    general_files = [
        AGENT_MEMORY_DIR / "References" / "pi-workflow.md",
        AGENT_MEMORY_DIR / "Active" / "ledger.md",
        AGENT_MEMORY_DIR / "Active" / "scripts" / "PONYTAIL_AUDIT_REPORT.md",
        AGENT_MEMORY_DIR / "Active" / "tasks" / "handoff-20261210-orchestration-complete.md",
    ]
    for path in sorted(AGENT_MEMORY_DIR.glob("local/*.md")):
        general_files.append(path)
    for f in general_files:
        if not f.is_file():
            continue
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if fm is None:
            # No frontmatter - index the body
            if not text.strip():
                continue
            title = f.name
            body = text
        else:
            title = fm.get("title", f.name)
        doc_text = f"General: {title}\n\n{body[:3000]}"
        meta = {
            "title": title,
            "source": "general",
            "file": f.relative_to(VAULT).as_posix(),
        }
        yield "general_" + f.relative_to(VAULT).as_posix().replace('/', '_'), doc_text, meta


# Each builder now produces items for both tiers
# The tier is determined by the collection config, not the builder
def build_task_card_items_tier1():
    for item in build_task_card_items():
        yield item
def build_task_card_items_tier2():
    for item in build_task_card_items():
        yield item
def build_message_thread_items_tier1():
    for item in build_message_thread_items():
        yield item
def build_message_thread_items_tier2():
    for item in build_message_thread_items():
        yield item
def build_report_items_tier1():
    for item in build_report_items():
        yield item
def build_report_items_tier2():
    for item in build_report_items():
        yield item
def build_archive_doc_items_tier1():
    for item in build_archive_doc_items():
        yield item
def build_archive_doc_items_tier2():
    for item in build_archive_doc_items():
        yield item

BUILDERS = {
    "task_cards_tier1": build_task_card_items_tier1,
    "task_cards_tier2": build_task_card_items_tier2,
    "message_threads_tier1": build_message_thread_items_tier1,
    "message_threads_tier2": build_message_thread_items_tier2,
    "reports_tier1": build_report_items_tier1,
    "reports_tier2": build_report_items_tier2,
    "archive_docs_tier1": build_archive_doc_items_tier1,
    "archive_docs_tier2": build_archive_doc_items_tier2,
}

# Legacy BUILDERS for backward compatibility
LEGACY_BUILDERS = {
    "task_cards": build_task_card_items_tier1,
    "message_threads": build_message_thread_items_tier1,
    "reports": build_report_items_tier1,
    "archive_docs": build_archive_doc_items_tier1,
}


# ===== sync engine =====

def load_embedding_model():
    """Return the dual-tier embedder module (functions: embed, embed_with_tier, should_use_tier2)."""
    from dual_tier_embedder import embed, embed_with_tier, should_use_tier2
    return {"embed": embed, "embed_with_tier": embed_with_tier, "should_use_tier2": should_use_tier2}


def embed_texts(embedder, texts, force_tier2=None):
    """Embed texts using dual-tier router. Returns list of (vector, tier_used) tuples."""
    return [embedder["embed_with_tier"](t, force_tier2=force_tier2) for t in texts]
_QUERY_LLM = None  # lazy singleton: bge-small loads at most once per process


def query_context(query_text, collections=None, top_k=5, max_chars=3000):
    """Return a dedupe-stable "Related context (vector)" block, or "" on any failure.

    Reads ChromaDB only; never writes. Each hit renders ONLY collection, source
    id and a doc-start preview (<=140 chars): volatile metadata (scores,
    last_activity, msg_count) is deliberately excluded so the block is
    byte-identical across cron cycles - board dedupe and the handover daemon
    depend on stable content. Hits are score-sorted desc, capped at top_k total
    across all requested collections; the block never exceeds max_chars. Any
    failure (missing store, embed-model load error, empty result) returns ""
    so the caller can degrade without blocking a gate post.
    """
    global _QUERY_LLM
    try:
        if not query_text or not str(query_text).strip():
            return ""
        requested = list(collections) if collections else list(LEGACY_COLLECTIONS.keys())
        names = list(dict.fromkeys(LEGACY_COLLECTIONS.get(n, n) for n in requested))
        client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        if _QUERY_LLM is None:
            _QUERY_LLM = load_embedding_model()
        # force_tier2=False pins the query to tier1 (384-dim): the four default
        # collections are all tier1, so auto-routing a long query to tier2 would
        # just dim-mismatch. Explicit tier2 collection names still work when asked.
        q_emb, _tier = _QUERY_LLM["embed_with_tier"](
            str(query_text)[:1800], force_tier2=False
        )
        hits = []
        for name in names:
            if name not in COLLECTIONS:
                print(f"  query_context: unknown collection: {name}")
                continue
            try:
                coll = client.get_collection(name)
                res = coll.query(
                    query_embeddings=[q_emb], n_results=top_k,
                    include=["documents", "distances"],
                )
            except Exception as e:
                print(f"  query_context: {name} query failed: {e}")
                continue
            ids = res.get("ids", [[]])[0]
            docs = res.get("documents", [[]])[0]
            dists = res.get("distances", [[]])[0]
            for i, doc_id in enumerate(ids):
                doc = docs[i] if i < len(docs) and docs[i] else ""
                dist = dists[i] if i < len(dists) else 0.0
                hits.append((1.0 - dist, name, doc_id, doc))
        if not hits:
            return ""
        hits.sort(key=lambda h: (-h[0], h[1], h[2]))
        lines = ["Related context (vector):"]
        used = len(lines[0]) + 1
        for score, name, doc_id, doc in hits[:top_k]:
            # thread docs embed a volatile 'Agents: <roster>' / 'Messages: N' roster:
            # normalize both to a placeholder BEFORE truncation so an active thread
            # cannot change the block (and defeat board/handover dedupe) just by
            # receiving new messages. Other collection docs never contain these
            # patterns, so they are unaffected.
            d = re.sub(r"Agents: [^\n]*", "Agents: _", doc or "")
            d = re.sub(r"Messages: \d+", "Messages: _", d)
            preview = " ".join(d.split())[:140]
            line = f"- [{name}] {doc_id}: {preview}"
            if len(lines) > 1 and used + len(line) + 1 > max_chars:
                break
            lines.append(line)
            used += len(line) + 1
        return "\n".join(lines)
    except Exception as e:
        print(f"  query_context failed: {e}")
        return ""


def collection_records(client, name):
    """Return {id: document} for an existing collection."""
    coll = client.get_collection(name)
    res = coll.get()
    return {i: d for i, d in zip(res.get('ids', []), res.get('documents', []))}


def sync(dry_run=False, force_full=False, target_collection=None):
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    embedder = None

    def get_embedder():
        nonlocal embedder
        if embedder is None:
            embedder = load_embedding_model()
        return embedder

    # Handle legacy collection names
    if target_collection and target_collection in LEGACY_COLLECTIONS:
        target_collection = LEGACY_COLLECTIONS[target_collection]

    names = [target_collection] if target_collection else list(COLLECTIONS.keys())
    for name in names:
        if name not in COLLECTIONS:
            print(f"Unknown collection: {name}")
            continue
        
        collection_config = COLLECTIONS[name]
        tier = collection_config.get("tier", 1)
        dim = collection_config.get("dim", 384)
        
        # Get or create collection
        try:
            coll = client.get_collection(name)
            print(f"  Using existing collection: {name}")
        except Exception:
            coll = client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine", "dimension": collection_config.get("dim", 384)}
            )
            print(f"  Created new collection: {name} (dim={collection_config.get('dim', 384)})")
        
        # Get the appropriate builder
        builder = BUILDERS[name]
        existing = collection_records(client, name)

        items = list(builder())
        # dedupe by id (e.g. legacy 'task-<id>' threads canonicalize to the same id)
        seen_ids = set()
        dedup_items = []
        for item_id, doc_text, meta in items:
            if item_id in seen_ids:
                continue
            seen_ids.add(item_id)
            dedup_items.append((item_id, doc_text, meta))
        items = dedup_items
        emb = None if dry_run else get_embedder()
        # Prune: existing ids not produced by current sources are stale
        # But guard: only delete after STALE_THRESHOLD consecutive syncs missing
        expected_ids = {i for i, _, _ in items}
        missing_ids = [i for i in existing if i not in expected_ids]

        # Load stale tracking state
        stale_state = load_stale_state()
        collection_state = stale_state.get(name, {})
        
        # Update counters for missing items
        new_collection_state = {}
        for missing_id in missing_ids:
            count = collection_state.get(missing_id, 0) + 1
            new_collection_state[missing_id] = count
        
        # Items present in this sync reset their counter
        for item_id in expected_ids:
            new_collection_state[item_id] = 0
        
        # Determine which items to actually delete
        stale_ids = [i for i, count in new_collection_state.items() if count >= STALE_THRESHOLD]
        
        # Save updated state
        if not dry_run:
            stale_state[name] = new_collection_state
            save_stale_state(stale_state)

        adds, updates = [], []
        for item_id, doc_text, meta in items:
            if force_full:
                if item_id in existing and existing[item_id] == doc_text:
                    continue  # skip unchanged even on force_full
                updates.append((item_id, doc_text, meta))
            elif item_id in existing:
                if existing[item_id] != doc_text:
                    updates.append((item_id, doc_text, meta))
            else:
                adds.append((item_id, doc_text, meta))
        # Determine force_tier2 based on collection tier config
        force_tier2 = (tier == 2)
        
        if dry_run:
            if adds:
                print(f"  dry-run: would add {len(adds)}")
            if updates:
                print(f"  dry-run: would update {len(updates)}")
            if stale_ids:
                print(f"  dry-run: would remove {len(stale_ids)} stale item(s)")
        else:
            if adds:
                vectors, tiers_used = zip(*embed_texts(emb, [d for _, d, _ in adds], force_tier2=force_tier2))
                coll.add(
                    ids=[i for i, _, _ in adds],
                    embeddings=list(vectors),
                    documents=[d for _, d, _ in adds],
                    metadatas=[m for _, _, m in adds],
                )
                print(f"  added {len(adds)} (tiers: {set(tiers_used)})")

            if updates:
                vectors, tiers_used = zip(*embed_texts(emb, [d for _, d, _ in updates], force_tier2=force_tier2))
                coll.update(
                    ids=[i for i, _, _ in updates],
                    embeddings=list(vectors),
                    documents=[d for _, d, _ in updates],
                    metadatas=[m for _, _, m in updates],
                )
                print(f"  updated {len(updates)} (tiers: {set(tiers_used)})")

            if stale_ids:
                coll.delete(ids=stale_ids)
                print(f"  removed {len(stale_ids)} stale item(s)")
def sync_task_card(task_id, dry_run=False):
    """Index a single task card into both tier1 and tier2 collections."""
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    results = {}
    for tier in (1, 2):
        name = f"task_cards_tier{tier}"
        if name not in COLLECTIONS:
            continue
        try:
            coll = client.get_collection(name)
        except Exception:
            coll = client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine", "dimension": COLLECTIONS[name]["dim"]},
            )
        items = list(build_task_card_items())
        item = next(((i, d, m) for i, d, m in items if i == f"task_{task_id}"), None)
        if not item:
            print(f"  task card {task_id} not found in {name}")
            results[name] = "not_found"
            continue
        item_id, doc_text, meta = item
        existing = collection_records(client, name)
        if item_id in existing and existing[item_id] == doc_text and not dry_run:
            results[name] = "unchanged"
            continue
        if dry_run:
            results[name] = "would_sync"
            continue
        emb = load_embedding_model()
        force_tier2 = COLLECTIONS[name]["tier"] == 2
        vectors, tiers_used = zip(*embed_texts(emb, [doc_text], force_tier2=force_tier2))
        if item_id in existing:
            coll.update(ids=[item_id], embeddings=list(vectors),
                        documents=[doc_text], metadatas=[meta])
            results[name] = "updated"
        else:
            coll.add(ids=[item_id], embeddings=list(vectors),
                     documents=[doc_text], metadatas=[meta])
            results[name] = "added"
    return results


def sync_message_thread(thread_id, dry_run=False):
    """Index all messages in a thread into both tier1 and tier2 collections."""
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    results = {}
    for tier in (1, 2):
        name = f"message_threads_tier{tier}"
        if name not in COLLECTIONS:
            continue
        try:
            coll = client.get_collection(name)
        except Exception:
            coll = client.create_collection(
                name=name,
                metadata={"hnsw:space": "cosine", "dimension": COLLECTIONS[name]["dim"]},
            )
        items = list(build_message_thread_items())
        thread_items = [(i, d, m) for i, d, m in items if m.get("thread") == thread_id]
        if not thread_items:
            print(f"  thread {thread_id} not found in {name}")
            results[name] = "not_found"
            continue
        emb = load_embedding_model()
        force_tier2 = COLLECTIONS[name]["tier"] == 2
        for item_id, doc_text, meta in thread_items:
            existing = collection_records(client, name)
            if item_id in existing and existing[item_id] == doc_text and not dry_run:
                results.setdefault(name, []).append("unchanged")
                continue
            if dry_run:
                results.setdefault(name, []).append("would_sync")
                continue
            vectors, tiers_used = zip(*embed_texts(emb, [doc_text], force_tier2=force_tier2))
            if item_id in existing:
                coll.update(ids=[item_id], embeddings=list(vectors),
                            documents=[doc_text], metadatas=[meta])
                results.setdefault(name, []).append("updated")
            else:
                coll.add(ids=[item_id], embeddings=list(vectors),
                         documents=[doc_text], metadatas=[meta])
                results.setdefault(name, []).append("added")
    return results


def verify_sync(target_collection):
    """Compare DB row count to vector DB row count; report drift."""
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    if target_collection not in COLLECTIONS:
        return {"ok": False, "error": f"unknown collection {target_collection}"}
    config = COLLECTIONS[target_collection]
    tier = config["tier"]
    source = config["source"]
    try:
        coll = client.get_collection(target_collection)
        vector_count = coll.count()
    except Exception as e:
        return {"ok": False, "error": str(e), "vector_count": 0}
    if "task_cards" in target_collection:
        db_count = len(list(file_items(VAULT / source)))
    elif "message_threads" in target_collection:
        import sqlite3
        conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
        cursor = conn.cursor()
        db_count = cursor.execute("SELECT COUNT(DISTINCT thread) FROM messages").fetchone()[0]
        conn.close()
    else:
        db_count = len(list(BUILDERS[target_collection]()))
    drift = vector_count - db_count
    return {
        "ok": drift == 0,
        "collection": target_collection,
        "tier": tier,
        "db_count": db_count,
        "vector_count": vector_count,
        "drift": drift,
    }

def main():
    parser = argparse.ArgumentParser(description="Vector sync for ChromaDB")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without writing")
    parser.add_argument("--force-full", action="store_true", help="Force full re-index")
    parser.add_argument("--collection", type=str, help="Sync only specific collection (task_cards, message_threads, reports, archive_docs)")
    args = parser.parse_args()
    dry_run = args.dry_run or os.environ.get("DRY_RUN") == "1"
    force_full = args.force_full or os.environ.get("FORCE_FULL") == "1"
    sync(dry_run=dry_run, force_full=force_full, target_collection=args.collection)


if __name__ == "__main__":
    main()
