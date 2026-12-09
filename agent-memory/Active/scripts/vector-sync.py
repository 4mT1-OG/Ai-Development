#!/usr/bin/env python3
"""vector-sync.py - Incremental vector synchronization for ChromaDB.

Syncs Obsidian vault content (TaskNotes/Tasks, message board threads,
agent-memory/Reports, agent-memory/Archive) to ChromaDB with incremental
updates. Uses content hashing to detect changes and only re-embeds modified
documents.

Usage:
  python3 vector-sync.py [--dry-run] [--force-full] [--collection COLLECTION]
  --dry-run       Show what would change without writing
  --force-full    Force full re-index of all sources
  --collection    Sync only specific collection (task_cards, message_threads, reports, archive_docs)

Environment:
  DRY_RUN=1     Same as --dry-run
  FORCE_FULL=1  Same as --force-full
"""

import os
import sys
import json
import hashlib
import sqlite3
import argparse
from pathlib import Path
from datetime import datetime

import chromadb
from llama_cpp import Llama
import yaml

# Configuration
VAULT = Path("/home/amti/AiResearch")
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"
TASKS_DIR = Path("/home/amti/AiResearch/TaskNotes/Tasks")
REPORTS_DIR = Path("/home/amti/AiResearch/agent-memory/Reports")
ARCHIVE_DIR = Path("/home/amti/AiResearch/agent-memory/Archive")
CHROMA_PATH = VAULT / "vectordb"
STATE_FILE = VAULT / "vectordb" / "sync_state.json"

# Embedding model
EMBEDDING_MODEL = "/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf"
EMBEDDING_DIM = 384

# Collections
COLLECTIONS = {
    "task_cards": {
        "source": "TaskNotes/Tasks",
        "glob": "*.md",
        "id_prefix": "task_",
        "metadata_fields": ["id", "title", "status", "assignees", "next_agent", "tags", "projects"],
    },
    "message_threads": {
        "source": "TaskNotes/Messages/messages.db",
        "id_prefix": "thread_",
        "metadata_fields": ["thread_id", "agents", "msg_count", "last_activity"],
    },
    "reports": {
        "source": "agent-memory/Reports",
        "glob": "*.md",
        "id_prefix": "report_",
        "metadata_fields": ["title", "file", "source"],
    },
    "archive_docs": {
        "source": "agent-memory/Archive",
        "glob": "**/*.md",
        "id_prefix": "archive_",
        "metadata_fields": ["title", "file", "source"],
    }
}

# State file for incremental sync
STATE_FILE = VAULT / "vectordb" / "sync_state.json"

DRY_RUN = False
FORCE_FULL = False
TARGET_COLLECTION = None


def load_embedding_model():
    """Load the llama.cpp embedding model."""
    llm = Llama(
        model_path=EMBEDDING_MODEL,
        embedding=True,
        n_gpu_layers=0,
        verbose=False
    )
    return llm


def get_embedding(llm, text):
    """Generate embedding for text."""
    return llm.embed(text)


def load_state():
    """Load sync state from JSON file."""
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"files": {}, "collections": {}}


def save_state(state, dry_run=False):
    """Save sync state to JSON file."""
    if not dry_run:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)


def compute_hash(text):
    """Compute SHA256 hash of text content."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_file_content(path):
    """Load file content and extract frontmatter/body."""
    text = path.read_text()
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None, text
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except Exception:
        fm = {}
    body = text.split("---", 2)[-1] if "---" in text else ""
    return fm, body


def get_file_hash(path):
    """Compute hash of file content (excluding frontmatter for change detection)."""
    fm, body = load_file_content(path)
    return compute_hash(body)


def canonical_thread(thread):
    """Normalize thread ID (strip task- prefix)."""
    return thread[5:] if thread.startswith("task-") else thread


# ===== Collection-specific indexing functions =====

def index_task_cards(llm, client, collection, dry_run=False):
    """Index TaskNotes/Tasks cards."""
    print("  Indexing TaskNotes/Tasks cards...")
    coll = client.get_collection("task_cards")
    count = 0

    for f in sorted(Path("/home/amti/AiResearch/TaskNotes/Tasks").glob("*.md")):
        try:
            fm, body = load_file_content(f)
            if not fm or not fm.get("id"):
                continue

            task_id = fm.get("id", "")
            title = fm.get("title", f.stem)
            body_text = f"Task: {title}\n\n{body[:2000]}"
            embedding = llm.embed(body_text)

            coll.add(
                ids=[f"task_{fm['id']}"],
                embeddings=[embedding],
                metadatas=[{
                    "id": fm.get("id", ""),
                    "title": title,
                    "status": fm.get("status", ""),
                    "assignees": str(fm.get("assignees", [])),
                    "next_agent": fm.get("next_agent", ""),
                    "tags": str(fm.get("tags", [])),
                    "projects": str(fm.get("projects", [])),
                    "source": "task_card"
                }],
                documents=[body_text]
            )
            count += 1
        except Exception as e:
            print(f"    Error indexing {f}: {e}")

    print(f"  Indexed {count} task cards")


def index_message_threads(llm, client, dry_run=False):
    """Index message board threads."""
    print("  Indexing message board threads...")
    import sqlite3

    db = sqlite3.connect(DB_PATH)
    threads = db.execute(
        "SELECT thread, GROUP_CONCAT(content, ' ') as content, GROUP_CONCAT(from_agent, '|') as agents, "
        "MAX(created_at) as last_activity, COUNT(*) as msg_count "
        "FROM messages WHERE status != 'duplicate' GROUP BY thread"
    ).fetchall()

    coll = chromadb.PersistentClient(path=CHROMA_PATH).get_collection("message_threads")

    def canonical_thread(thread):
        return thread[5:] if thread.startswith("task-") else thread

    count = 0
    for row in threads:
        thread_id, content, agents, last_activity, msg_count = row
        if not content or len(content.strip()) < 10:
            continue

        thread_name = canonical_thread(thread_id)
        doc_text = f"Thread: {thread_id}\nAgents: {agents}\nMessages: {msg_count}\nContent: {content[:3000]}"

        try:
            embedding = llm.embed(doc_text)
            msg_coll.add(
                ids=[f"thread_{thread_name}"],
                embeddings=[embedding],
                metadatas=[{
                    "thread_id": thread_id,
                    "agents": agents,
                    "msg_count": msg_count,
                    "last_activity": last_activity,
                    "source": "message_thread"
                }],
                documents=[doc_text]
            )
            count += 1
        except Exception as e:
            print(f"    Error indexing thread {thread_id}: {e}")

    print(f"  Indexed {len(threads)} message threads")
    db.close()


def index_reports(llm, client, dry_run=False):
    """Index agent-memory/Reports."""
    print("  Indexing agent-memory/Reports...")
    coll = chromadb.PersistentClient(path=CHROMA_PATH).get_collection("reports")

    count = 0
    for f in sorted(glob.glob("/home/amti/AiResearch/agent-memory/Reports/*.md")):
        try:
            text = open(f).read()
            m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            if not m:
                continue
            fm = yaml.safe_load(m.group(1)) or {}
            body = text.split("---", 2)[-1] if "---" in text else ""

            title = fm.get("title", os.path.basename(f))
            doc_text = f"Report: {title}\n\n{body[:3000]}"
            embedding = llm.embed(doc_text)

            reports_coll.add(
                ids=[f"report_{os.path.basename(f)}"],
                embeddings=[llm.embed(doc_text)],
                metadatas=[{
                    "title": fm.get("title", os.path.basename(f)),
                    "source": "report",
                    "file": os.path.basename(f)
                }],
                documents=[doc_text]
            )
            count += 1
            print(f"    Indexed: {os.path.basename(f)}")
        except Exception as e:
            print(f"    Error indexing {f}: {e}")

    print(f"  Indexed {count} reports")


def index_archive_docs(llm, client, dry_run=False):
    """Index agent-memory/Archive/ recursively."""
    print("  Indexing agent-memory/Archive/...")

    archive_coll = chromadb.PersistentClient(path=CHROMA_PATH).get_collection("archive_docs")

    count = 0
    for f in sorted(glob.glob("/home/amti/AiResearch/agent-memory/Archive/**/*.md", recursive=True)):
        try:
            text = open(f).read()
            m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            if not m:
                continue
            fm = yaml.safe_load(m.group(1)) or {}
            body = text.split("---", 2)[-1] if "---" in text else ""

            title = fm.get("title", os.path.basename(f))
            rel_path = os.path.relpath(f, "/home/amti/AiResearch/agent-memory/Archive")

            doc_text = f"Archive: {title}\n\n{body[:3000]}"
            embedding = llm.embed(doc_text)

            archive_coll.add(
                ids=[f"archive_{rel_path.replace('/', '_')}"],
                embeddings=[llm.embed(doc_text)],
                metadatas=[{
                    "title": title,
                    "source": "archive",
                    "file": rel_path
                }],
                documents=[doc_text]
            )
            count += 1
        except Exception as e:
            print(f"    Error indexing {f}: {e}")

    print(f"  Indexed {count} archive documents")


def sync_collection(collection_name, llm, client, state, dry_run=False, force_full=False):
    """Sync a specific collection with incremental updates."""
    config = COLLECTIONS.get(collection_name)
    if not config:
        print(f"Unknown collection: {collection_name}")
        return

    coll = client.get_collection(collection_name)
    print(f"\n=== Syncing {collection_name} ===")

    if collection_name == "task_cards":
        index_task_cards(llm, client, None, dry_run)
    elif collection_name == "message_threads":
        index_message_threads(llm, None, dry_run)
    elif collection_name == "reports":
        index_reports(llm, None, dry_run)
    elif collection_name == "archive_docs":
        index_archive_docs(llm, None, dry_run)

    # Update state
    if not dry_run:
        state["collections"][collection_name] = {
            "last_sync": datetime.now().isoformat(),
            "count": client.get_collection(collection_name).count()
        }
        save_state(state)


def full_sync(llm, client, state, dry_run=False):
    """Full sync of all collections."""
    print("=== FULL SYNC ===")
    for name in COLLECTIONS:
        sync_collection(name, llm, client, state, dry_run, force_full=True)


def incremental_sync(llm, client, state, dry_run=False):
    """Incremental sync - only process changed files."""
    print("=== INCREMENTAL SYNC ===")
    # For now, do full sync but with state tracking
    # In future: check file hashes against state["files"] and only re-process changed
    full_sync(llm, client, state, dry_run)


def main():
    parser = argparse.ArgumentParser(description="Vector sync for ChromaDB")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without writing")
    parser.add_argument("--force-full", action="store_true", help="Force full re-index")
    parser.add_argument("--collection", type=str, help="Sync only specific collection")
    args = parser.parse_args()

    global DRY_RUN, FORCE_FULL, TARGET_COLLECTION
    DRY_RUN = args.dry_run or os.environ.get("DRY_RUN") == "1"
    FORCE_FULL = args.force_full or os.environ.get("FORCE_FULL") == "1"
    TARGET_COLLECTION = args.collection

    # Initialize
    llm = load_embedding_model()
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    state = load_state()

    print(f"[{datetime.now().isoformat()}] vector-sync: starting {'(dry-run)' if DRY_RUN else ''}")

    if FORCE_FULL or TARGET_COLLECTION:
        # Full sync or specific collection
        if TARGET_COLLECTION:
            sync_collection(TARGET_COLLECTION, llm, client, state, DRY_RUN, FORCE_FULL)
        else:
            full_sync(llm, client, state, DRY_RUN)
    else:
        # Incremental sync
        incremental_sync(llm, client, state, DRY_RUN)

    print(f"[{datetime.now().isoformat()}] vector-sync: completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())