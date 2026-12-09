#!/usr/bin/env python3
"""
Agent Message Board - Dual write to SQLite and Markdown for Obsidian Kanban.
Thread ID = Task ID. All agents see all messages on a thread.
Commands: /done [evidence], /blocked [reason], /assign @agent
"""

import sqlite3
import time
import uuid
import re
from pathlib import Path
from typing import Optional, List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
DB_PATH = Path("/home/amti/AiResearch/TaskNotes/Messages/messages.db")
MESSAGES_DIR = Path("/home/amti/AiResearch/TaskNotes/Messages")

# Process rules: 1 task = 1 thread = thread_id `task-<id>`; names are canonical.
# Owner: omp. See agent-memory/References/processes/message-board.md
AGENT_ALIASES = {"operator": "Operator", "omp-bolt": "Pi-Bolt", "pi-bolt": "Pi-Bolt"}
DEDUPE_WINDOW = 1800  # seconds; same thread+from+to+content inside this is one message


def canonical_agent(name: str) -> str:
    name = (name or "all").strip()
    return AGENT_ALIASES.get(name.lower(), name)


def canonical_thread(thread: str) -> str:
    thread = (thread or "").strip()
    if not thread:
        return f"task-{int(time.time())}"
    return thread if thread.startswith("task-") else f"task-{thread}"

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
    """Send a message - dual writes to SQLite and Markdown.
    
    thread = task_id (enforces 1 taskid = 1 thread = 1 message board)
    """
    import uuid
    init_db()

    from_agent = canonical_agent(from_agent)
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
    """Query messages from SQLite."""
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.cursor()
        query = "SELECT * FROM messages WHERE 1=1"
        params = []
        if to_agent:
            query += " AND to_agent = ?"
            params.append(to_agent)
        if thread:
            query += " AND thread = ?"
            params.append(canonical_thread(thread))
        if status:
            query += " AND status = ?"
            params.append(status)
        if from_agent:
            query += " AND from_agent = ?"
            params.append(from_agent)
        query += " ORDER BY created_at ASC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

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


def normalize_board() -> Dict[str, int]:
    """One-time/idempotent repair: canonical thread + names, flag duplicate rows.

    Duplicates are flagged `status='duplicate'`, never deleted (reversible).
    """
    init_db()
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA busy_timeout=30000")
        t = db.execute("UPDATE messages SET thread='task-'||thread "
                       "WHERE thread NOT LIKE 'task-%'").rowcount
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

# Command handlers
def handle_command(agent: str, thread: str, command: str, args: str) -> bool:
    """Process a command from an agent. Returns True if command was handled."""
    thread_id = thread
    init_db()
    
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.cursor()
        
        # Verify agent is part of this thread
        cursor.execute("SELECT thread FROM messages WHERE thread = ? AND (from_agent = ? OR to_agent = ?)", 
                      (thread_id, agent, agent))
        if not cursor.fetchone():
            return False
        
        if command == "/done":
            evidence = args.strip()
            # Update message status
            cursor.execute("""
                UPDATE messages SET status = 'verified', updated_at = ? 
                WHERE thread = ? AND from_agent = ?
            """, (time.time(), thread_id, agent))
            
            # Post evidence to thread
            send_message(
                from_agent=agent,
                to_agent="omp",  # OMP verifies
                content=f"/done {evidence}",
                thread=thread_id,
                priority="high",
                _db=db  # Pass the existing connection
            )
            return True
            
        elif command == "/blocked":
            reason = args.strip()
            cursor.execute("""
                UPDATE messages SET status = 'blocked', updated_at = ? 
                WHERE thread = ? AND from_agent = ?
            """, (time.time(), thread_id, agent))
            
            send_message(
                from_agent=agent,
                to_agent="omp",
                content=f"/blocked {reason}",
                thread=thread_id,
                priority="high",
                _db=db  # Pass the existing connection
            )
            return True
            
        elif command == "/assign":
            # Parse @agent from args
            match = re.match(r'@(\w+)', args.strip())
            if not match:
                return False
            new_assignee = match.group(1)
            
            # Update task card assignees (would need to update TaskNotes/Tasks/*.md)
            # For now, post to thread
            send_message(
                from_agent=agent,
                to_agent=new_assignee,
                content=f"/assign @{new_assignee}",
                thread=thread_id,
                priority="high",
                _db=db  # Pass the existing connection
            )
            return True
            
    return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        init_db()
        print("Database initialized")
        print("Threads for omp:", get_threads_for_agent("omp"))
    elif len(sys.argv) > 1 and sys.argv[1] == "normalize":
        print(normalize_board())
    elif len(sys.argv) > 1 and sys.argv[1] == "export":
        print(f"exported {export_markdown()} message notes")
    elif len(sys.argv) > 2 and sys.argv[1] == "ack":
        print(f"acked {mark_thread_read(sys.argv[2], sys.argv[3])} messages")
    elif len(sys.argv) > 2 and sys.argv[1] == "unread":
        print(get_unread_count(sys.argv[2]))