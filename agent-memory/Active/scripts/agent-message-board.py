#!/usr/bin/env python3
"""
Agent Message Board - Dual write to SQLite and Markdown for Obsidian Kanban.
Thread ID = Task ID. All agents see all messages on a thread.
Commands: /done [evidence], /blocked [reason], /assign @agent
"""

import calendar
import sqlite3
import time
import uuid
import re
from pathlib import Path
from typing import Optional, List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
DB_PATH = Path("/home/amti/AiResearch/TaskNotes/Messages/messages.db")
MESSAGES_DIR = Path("/home/amti/AiResearch/TaskNotes/Messages")

# Process rules: 1 task = 1 thread = thread_id (== task_id); names are canonical.
# Owner: omp. See agent-memory/References/processes/message-board.md
AGENT_ALIASES = {
    "operator": "Operator",
    "omp-bolt": "Pi-Bolt",
    "pi-bolt": "Pi-Bolt",
    "antigravity": "Antigravity",
    "agy": "Antigravity",
    "freebuff": "Freebuff",
}
ALLOWED_FROM_AGENTS = frozenset({"omp", "OMP", "Pi", "Pi-Bolt", "Operator", "OpenCode", "system", "Antigravity", "Freebuff"})
DEDUPE_WINDOW = 1800  # seconds; same thread+from+to+content inside this is one message


def canonical_agent(name: str) -> str:
    name = (name or "all").strip()
    return AGENT_ALIASES.get(name.lower(), name)


def canonical_thread(thread: str) -> str:
    thread = (thread or "").strip()
    if thread.startswith("task-"):
        thread = thread[len("task-"):]
    if not thread:
        return f"{int(time.time())}"
    return thread

def init_db():
    """Initialize database with schema."""
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                thread TEXT NOT NULL,
                from_agent TEXT NOT NULL,
                to_agent TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                priority TEXT NOT NULL DEFAULT 'normal',
                title TEXT,
                content TEXT NOT NULL,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_thread ON messages(thread)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_to_agent ON messages(to_agent)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_from_agent ON messages(from_agent)")

def send_message(
    from_agent: str,
    to_agent: str,
    content: str,
    thread: Optional[str] = None,
    priority: str = "normal",
    title: Optional[str] = None,
    projects: Optional[List[str]] = None,
    _db: Optional[sqlite3.Connection] = None
) -> str:
    """Send a message - markdown is source of truth, SQLite is derived cache.
    
    thread = task_id (enforces 1 taskid = 1 thread = 1 message board)
    """
    import uuid
    init_db()

    from_agent = canonical_agent(from_agent)
    if from_agent not in ALLOWED_FROM_AGENTS:
        raise ValueError(f"Unauthorized from_agent: {from_agent!r}")
    to_agent = canonical_agent(to_agent or "all")
    thread_id = canonical_thread(thread)
    content = (content or "").strip()

    msg_id = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}"

    title = title or f"Message from {from_agent} to {to_agent}"
    projects = projects or ["[[Agent-Skill-Workflow-Program]]"]

    # 1. Write to SQLite (automation layer)
    def _write_sqlite(db):
        # Idempotency: cron loops re-post the same ACK every run. Return the
        # existing id instead of a second row (and no second .md file).
        dup = db.execute(
            "SELECT id FROM messages WHERE thread=? AND from_agent=? AND to_agent=? "
            "AND content=? AND created_at > ? ORDER BY created_at DESC LIMIT 1",
            (thread_id, from_agent, to_agent, content, time.time() - DEDUPE_WINDOW),
        ).fetchone()
        if dup:
            return dup[0]
        db.execute("""
            INSERT INTO messages (id, thread, from_agent, to_agent, status, priority, title, content, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?, ?)
        """, (msg_id, thread_id, from_agent, to_agent, priority, title or f"Message from {from_agent} to {to_agent}", content, time.time(), time.time()))
        return None

    if _db is not None:
        existing = _write_sqlite(_db)
    else:
        with sqlite3.connect(DB_PATH, timeout=30) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA busy_timeout=30000")
            existing = _write_sqlite(db)
    if existing:
        return existing
    
    # 2. Write Markdown for the human view (derived; rebuild with `export`)
    _write_md({"id": msg_id, "title": title, "status": "pending", "priority": priority,
               "thread": thread_id, "from_agent": from_agent, "to_agent": to_agent,
               "content": content, "created_at": time.time()}, projects)
    return msg_id


def _write_md(row: Dict[str, Any], projects: Optional[List[str]] = None) -> Path:
    """Render one DB row as a TaskNotes message note. Markdown is a view, not state."""
    projects = projects or ["[[Agent-Skill-Workflow-Program]]"]
    projects_yaml = "\n".join([f"  - {p}" for p in projects])
    ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(row["created_at"]))
    content_md = f"""---
id: {row['id']}
title: "{row['title']}"
status: {row['status']}
priority: {row['priority']}
thread: "{row['thread']}"
from: "{row['from_agent']}"
to: "{row['to_agent']}"
projects:
{projects_yaml}
tags:
  - task
  - agent-comm
dateCreated: {ts}
dateModified: {ts}
owner: {row['from_agent']}
next_agent: {row['to_agent']}
---

# Message

## Context
{row['content']}

## Thread
{row['thread']}

## Progress
- {ts} | {row['from_agent']} | {row['status']} | next: {row['to_agent']}
"""
    MESSAGES_DIR.mkdir(parents=True, exist_ok=True)
    path = MESSAGES_DIR / f"{row['id']}.md"
    path.write_text(content_md)
    return path


def write_thread_chat(thread_id: str) -> Path:
    """Write one IRC-style chat note per task thread (all messages of the thread, in order)."""
    rows = get_thread_messages(thread_id)
    ts0 = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    lines = [
        "---",
        f"id: chat-{thread_id}",
        f'title: "Chat: {thread_id}"',
        "status: pending",
        "priority: normal",
        f'thread: "{thread_id}"',
        'from: "system"',
        'to: "Operator"',
        "projects:",
        "  - [[Agent-Skill-Workflow-Program]]",
        "tags:",
        "  - task",
        "  - agent-comm",
        f"dateCreated: {ts0}",
        f"dateModified: {ts0}",
        'owner: "system"',
        'next_agent: "Operator"',
        "---",
        "",
        f"# Chat: {thread_id}",
        "",
        "## Conversation",
        "",
    ]
    if not rows:
        lines.append("_No messages._")
    for row in rows:
        created = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(row["created_at"]))
        lines.append(f"- **{row['from_agent']} -> {row['to_agent']}** ({created}) — {row['title']}")
        for ln in (row["content"] or "").splitlines():
            lines.append(f"  {ln}")
    MESSAGES_DIR.mkdir(parents=True, exist_ok=True)
    path = MESSAGES_DIR / f"chat-{thread_id}.md"
    path.write_text("\n".join(lines) + "\n")
    return path


def write_thread_chat_notes() -> int:
    """Write one chat note per task thread. Returns count."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        threads = [r[0] for r in db.execute(
            "SELECT DISTINCT thread FROM messages WHERE status <> 'duplicate' ORDER BY thread"
        )]
    count = 0
    for t in threads:
        write_thread_chat(t)
        count += 1
    return count


def export_markdown() -> int:
    """Rebuild the markdown view from the DB (skips duplicates). Returns file count."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT * FROM messages WHERE status <> 'duplicate' ORDER BY created_at"
        ).fetchall()
    for row in rows:
        _write_md(dict(row))
    return len(rows)

def get_messages(to_agent: Optional[str] = None, thread: Optional[str] = None, status: Optional[str] = None, from_agent: Optional[str] = None) -> List[Dict]:
    """Query messages from markdown (source of truth)."""
    return get_messages_from_markdown(
        to_agent=to_agent, thread=thread, status=status, from_agent=from_agent
    )
def _parse_md_message(path: Path) -> Optional[Dict[str, Any]]:
    """Parse a message markdown file into a message dict. Markdown is the source of truth."""
    try:
        text = path.read_text()
    except OSError:
        return None
    if not text.startswith("---\n"):
        return None
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return None
    fm_text, rest = parts[1], parts[2]
    fm: Dict[str, Any] = {}
    list_key = None
    for line in fm_text.splitlines():
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        stripped = line.lstrip()
        if stripped.startswith("- "):
            if list_key is not None:
                fm.setdefault(list_key, []).append(stripped[2:].strip())
            continue
        if ": " in line:
            key, _, val = line.partition(": ")
            key = key.strip()
            val = val.strip()
            list_key = None
            if val == "":
                list_key = key
                fm[key] = []
            else:
                fm[key] = val.strip('"').strip("'")
    content = ""
    if "## Context" in rest:
        ctx_part = rest.split("## Context", 1)[1]
        for marker in ("## Thread", "## Progress"):
            if marker in ctx_part:
                ctx_part = ctx_part.split(marker, 1)[0]
                break
        content = ctx_part.strip()
    return {
        "id": fm.get("id", path.stem),
        "thread": fm.get("thread", ""),
        "from_agent": fm.get("from", fm.get("owner", "")),
        "to_agent": fm.get("to", fm.get("next_agent", "all")),
        "status": fm.get("status", "pending"),
        "priority": fm.get("priority", "normal"),
        "title": fm.get("title", ""),
        "content": content,
        "created_at": _parse_ts(fm.get("dateCreated", "")),
        "updated_at": _parse_ts(fm.get("dateModified", "")),
    }


def _parse_ts(ts: str) -> float:
    """Parse an ISO-ish timestamp to epoch seconds (UTC)."""
    if not ts:
        return 0.0
    try:
        return calendar.timegm(time.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return 0.0


def get_messages_from_markdown(
    to_agent: Optional[str] = None,
    thread: Optional[str] = None,
    status: Optional[str] = None,
    from_agent: Optional[str] = None,
) -> List[Dict]:
    """Read messages from markdown files (source of truth) with optional filters."""
    results: List[Dict] = []
    MESSAGES_DIR.mkdir(parents=True, exist_ok=True)
    for path in MESSAGES_DIR.glob("msg-*.md"):
        row = _parse_md_message(path)
        if row is None:
            continue
        if thread is not None and row["thread"] != canonical_thread(thread):
            continue
        if to_agent is not None and row["to_agent"] != canonical_agent(to_agent):
            continue
        if from_agent is not None and row["from_agent"] != canonical_agent(from_agent):
            continue
        if status is not None and row["status"] != status:
            continue
        results.append(row)
    results.sort(key=lambda r: r["created_at"])
    return results


def _message_path(msg_id: str) -> Path:
    return MESSAGES_DIR / f"{msg_id}.md"


def _markdown_row(row: Dict[str, Any], projects: Optional[List[str]] = None) -> Dict[str, Any]:
    """Normalize a row dict to match markdown file shape."""
    return {
        "id": row["id"],
        "thread": row.get("thread", ""),
        "from_agent": row.get("from_agent", ""),
        "to_agent": row.get("to_agent", "all"),
        "status": row.get("status", "normal"),
        "priority": row.get("priority", "normal"),
        "title": row.get("title", ""),
        "content": row.get("content", ""),
        "created_at": row.get("created_at", time.time()),
        "updated_at": row.get("updated_at", time.time()),
    }

def get_thread_messages(thread: str) -> List[Dict]:
    """Get all messages in a thread."""
    return get_messages(thread=thread)

def get_agent_messages(agent: str) -> List[Dict]:
    """Get all messages for an agent (sent or received)."""
    return get_messages(to_agent=agent) + get_messages(from_agent=agent)

def get_threads_for_agent(agent: str) -> List[Dict]:
    """Get all threads an agent is involved in."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.cursor()
        cursor.execute("""
            SELECT DISTINCT thread FROM messages 
            WHERE from_agent = ? OR to_agent = ?
        """, (agent, agent))
        return [dict(row) for row in cursor.fetchall()]

def get_thread_history(thread: str) -> List[Dict]:
    """Get full conversation history for a thread."""
    return get_thread_messages(thread)

def mark_message_read(message_id: str, agent: str) -> None:
    """Ack one message: pending -> read for its recipient."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA busy_timeout=30000")
        db.execute(
            "UPDATE messages SET status='read', updated_at=? "
            "WHERE id=? AND to_agent=? AND status='pending'",
            (time.time(), message_id, canonical_agent(agent)),
        )


def mark_thread_read(thread: str, agent: str) -> int:
    """Ack every pending message in a thread addressed to agent. Returns count."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA busy_timeout=30000")
        cur = db.execute(
            "UPDATE messages SET status='read', updated_at=? "
            "WHERE thread=? AND to_agent=? AND status='pending'",
            (time.time(), canonical_thread(thread), canonical_agent(agent)),
        )
        return cur.rowcount

# Agent-facing functions
def get_my_messages(agent: str) -> List[Dict]:
    """Get all messages for an agent (sent or received)."""
    return get_agent_messages(agent)

def get_my_threads(agent: str) -> List[Dict]:
    """Get all threads an agent is involved in."""
    return get_threads_for_agent(agent)

def get_thread_conversation(thread: str) -> List[Dict]:
    """Get full conversation for a thread."""
    return get_thread_history(thread)

def reply_to_message(original_msg_id: str, from_agent: str, content: str, priority: str = "normal") -> str:
    """Reply to a message in the same thread."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.cursor()
        cursor.execute("SELECT thread, to_agent, title FROM messages WHERE id = ?", (original_msg_id,))
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Original message {original_msg_id} not found")
        return send_message(
            from_agent=from_agent,
            to_agent=row["to_agent"],
            content=content,
            thread=row["thread"],
            priority=priority,
            title=f"Re: {row['title']}"
        )

def get_unread_count(agent: str) -> int:
    """Get count of unread messages for agent (pending messages addressed to them)."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        cursor = db.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM messages 
            WHERE to_agent = ? AND status = 'pending' AND from_agent <> ?
        """, (canonical_agent(agent), canonical_agent(agent)))
        return cursor.fetchone()[0]


def get_inbox(agent: str, ack: bool = False) -> List[Dict]:
    """Pending messages addressed to agent, oldest first. Optionally ack them."""
    agent = canonical_agent(agent)
    rows = [m for m in get_messages(to_agent=agent, status="pending") if m["from_agent"] != agent]
    if ack:
        for m in rows:
            mark_message_read(m["id"], agent)


def post_handoff(from_agent: str, to_agent: str, task_id: str, content: str,
                 thread: Optional[str] = None, priority: str = "normal") -> str:
    """Handoff wrapper: enforces to_agent != from_agent, sets next_agent on thread."""
    from_agent = canonical_agent(from_agent)
    to_agent = canonical_agent(to_agent)
    if to_agent == from_agent:
        raise ValueError(f"handoff to_agent == from_agent ({to_agent})")
    thread_id = canonical_thread(thread or task_id)
    return send_message(from_agent=from_agent, to_agent=to_agent, content=content,
                        thread=thread_id, priority=priority,
                        title=f"Handoff: {task_id} -> {to_agent}")

def get_pending_handoffs(agent: str) -> List[Dict]:
    """Return pending messages addressed to agent (to_agent == agent, status == pending)."""
    agent = canonical_agent(agent)
    return [m for m in get_messages(to_agent=agent, status="pending")
            if m["from_agent"] != agent]


def normalize_board() -> Dict[str, int]:
    """One-time/idempotent repair: canonical thread + names, flag duplicate rows.

    Duplicates are flagged `status='duplicate'`, never deleted (reversible).
    """
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA busy_timeout=30000")
        t = db.execute("UPDATE messages SET thread=substr(thread, 6) "
                       "WHERE thread LIKE 'task-%'").rowcount
        a = 0
        for alias, canon in AGENT_ALIASES.items():
            a += db.execute("UPDATE messages SET from_agent=? WHERE lower(from_agent)=?", (canon, alias)).rowcount
            a += db.execute("UPDATE messages SET to_agent=? WHERE lower(to_agent)=?", (canon, alias)).rowcount
        d = db.execute("""
            UPDATE messages SET status='duplicate', updated_at=?
            WHERE status <> 'duplicate' AND id IN (
                SELECT id FROM (
                    SELECT id, ROW_NUMBER() OVER (
                        PARTITION BY thread, from_agent, to_agent, content
                        ORDER BY created_at, id) rn
                    FROM messages WHERE status <> 'duplicate')
                WHERE rn > 1)
        """, (time.time(),)).rowcount
    return {"threads_renamed": t, "agents_normalised": a, "duplicates_flagged": d}

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        init_db()
        print("Database initialized")
        print("Threads for omp:", get_threads_for_agent("omp"))
    elif len(sys.argv) > 1 and sys.argv[1] == "normalize":
        print(normalize_board())
    elif len(sys.argv) > 1 and sys.argv[1] == "export":
        n = export_markdown()
        m = write_thread_chat_notes()
        print(f"exported {n} message notes, {m} chat notes")
    elif len(sys.argv) > 2 and sys.argv[1] == "ack":
        print(f"acked {mark_thread_read(sys.argv[2], sys.argv[3])} messages")
    elif len(sys.argv) > 2 and sys.argv[1] == "unread":
        print(get_unread_count(sys.argv[2]))
    elif len(sys.argv) > 2 and sys.argv[1] == "inbox":
        msgs = get_inbox(sys.argv[2], ack="--ack" in sys.argv[3:])
        for m in msgs:
            print(f"{m['thread']} | {m['from_agent']} | {m['priority']} | {m['title']}")
        print(f"-- {len(msgs)} message(s)" + (" [acked]" if "--ack" in sys.argv else ""))