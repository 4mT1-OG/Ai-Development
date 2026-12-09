#!/usr/bin/env python3
"""vector-sync.py - Incremental vector synchronization for ChromaDB.

Syncs Obsidian vault content (TaskNotes/Tasks, message board threads,
agent-memory/Reports, agent-memory/Archive) to ChromaDB with incremental
updates. An item is (re-)embedded only when its computed id is missing from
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
from llama_cpp import Llama

# Configuration
VAULT = Path("/home/amti/AiResearch")
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"
TASKS_DIR = VAULT / "TaskNotes" / "Tasks"
REPORTS_DIR = VAULT / "agent-memory" / "Reports"
PROCESSES_DIR = VAULT / "agent-memory" / "References" / "processes"
PROJECTS_DIR = VAULT / "agent-memory" / "Active" / "project"
ARCHIVE_DIR = VAULT / "agent-memory" / "Archive"
CHROMA_PATH = VAULT / "vectordb"
EMBEDDING_MODEL = "/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf"

# Collections
COLLECTIONS = {
    "task_cards": {"source": "TaskNotes/Tasks", "id_prefix": "task_"},
    "message_threads": {"source": "TaskNotes/Messages/messages.db", "id_prefix": "thread_"},
    "reports": {"source": "agent-memory/Reports", "id_prefix": "report_"},
    "archive_docs": {"source": "agent-memory/Archive", "id_prefix": "archive_"},
}

DRY_RUN = False
FORCE_FULL = False
TARGET_COLLECTION = None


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
        if not content or len(content.strip()) < 10:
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


def build_report_items():
    # Index both Reports/ and Active/project/ (project notes per projects-process.md)
    for f in file_items(REPORTS_DIR):
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not fm:
            continue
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
                continue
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


def build_archive_doc_items():
    for f in file_items(ARCHIVE_DIR, recursive=True):
        text = f.read_text()
        fm, body = parse_frontmatter(text)
        if not fm:
            continue
        title = fm.get("title", f.name)
        rel_path = f.relative_to(ARCHIVE_DIR).as_posix()
        doc_text = f"Archive: {title}\n\n{body[:3000]}"
        meta = {
            "title": title,
            "source": "archive",
            "file": rel_path,
        }
        yield "archive_" + rel_path.replace('/', '_'), doc_text, meta


BUILDERS = {
    "task_cards": build_task_card_items,
    "message_threads": build_message_thread_items,
    "reports": build_report_items,
    "archive_docs": build_archive_doc_items,
}


# ===== sync engine =====

def load_embedding_model():
    from llama_cpp import Llama
    return Llama(
        model_path=EMBEDDING_MODEL,
        embedding=True,
        n_gpu_layers=0,
        verbose=False
    )


def embed_texts(llm, texts):
    return [llm.embed(t) for t in texts]


# ===== query helper (dispatch context injection) =====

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
        names = list(collections) if collections else list(COLLECTIONS.keys())
        client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        if _QUERY_LLM is None:
            _QUERY_LLM = load_embedding_model()
        q_emb = _QUERY_LLM.embed(str(query_text)[:1800])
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
            preview = " ".join((doc or "").split())[:140]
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
    llm = None

    def get_llm():
        nonlocal llm
        if llm is None:
            llm = load_embedding_model()
        return llm

    names = [target_collection] if target_collection else list(COLLECTIONS.keys())
    for name in names:
        if name not in COLLECTIONS:
            print(f"Unknown collection: {name}")
            continue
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

        # Prune: existing ids not produced by current sources are stale
        expected_ids = {i for i, _, _ in items}
        stale_ids = [i for i in existing if i not in expected_ids]

        adds, updates = [], []
        for item_id, doc_text, meta in items:
            if force_full:
                updates.append((item_id, doc_text, meta))
            elif item_id in existing:
                if existing[item_id] != doc_text:
                    updates.append((item_id, doc_text, meta))
            else:
                adds.append((item_id, doc_text, meta))

        print(f"\n=== Syncing {name} ===")
        if stale_ids:
            print(f"  would remove {len(stale_ids)} stale item(s)")
        if adds:
            print(f"  would add/update {len(adds)} item(s)")
        if updates:
            print(f"  would update {len(updates)} item(s)")
        if dry_run:
            for item_id, doc_text, meta in adds[:5]:
                print(f"    + {item_id}")
            for item_id, doc_text, meta in updates[:5]:
                print(f"    ~ {item_id}")
            for item_id in stale_ids[:5]:
                print(f"    - {item_id}")
            continue

        if adds:
            coll = client.get_collection(name)
            coll.add(
                ids=[i for i, _, _ in adds],
                embeddings=embed_texts(get_llm(), [d for _, d, _ in adds]),
                metadatas=[m for _, _, m in adds],
                documents=[d for _, d, _ in adds],
            )
            print(f"  added {len(adds)}")
        if updates:
            coll = client.get_collection(name)
            ids = [i for i, _, _ in updates]
            docs = [d for _, d, _ in updates]
            metas = [m for _, _, m in updates]
            coll.upsert(ids=ids, embeddings=embed_texts(get_llm(), docs), metadatas=metas, documents=docs)
            print(f"  updated {len(updates)}")
        if stale_ids:
            coll = client.get_collection(name)
            coll.delete(ids=stale_ids)
            print(f"  removed {len(stale_ids)} stale item(s)")


def main():
    parser = argparse.ArgumentParser(description="Vector sync for ChromaDB")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without writing")
    parser.add_argument("--force-full", action="store_true", help="Force full re-index")
    parser.add_argument("--collection", type=str, help="Sync only specific collection (task_cards, message_threads, reports, archive_docs)")
    args = parser.parse_args()

    global DRY_RUN, FORCE_FULL, TARGET_COLLECTION
    DRY_RUN = args.dry_run or os.environ.get("DRY_RUN") == "1"
    FORCE_FULL = args.force_full or os.environ.get("FORCE_FULL") == "1"
    TARGET_COLLECTION = args.collection

    sync(dry_run=DRY_RUN, force_full=FORCE_FULL, target_collection=TARGET_COLLECTION)
    return 0


if __name__ == "__main__":
    sys.exit(main())
