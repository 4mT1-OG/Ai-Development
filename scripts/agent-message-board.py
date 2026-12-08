#!/usr/bin/env python3
"""
Agent Message Board Interface
Allows agents (Pi, Pi-Bolt, omp) to read, follow, and comment on message board threads.
"""

import sqlite3
import json
import uuid
import time
from pathlib import Path
from typing import Optional, List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
DB_PATH = Path("/home/amti/AiResearch/TaskNotes/Messages/messages.db")
MESSAGES_DIR = Path("/home/amti/AiResearch/TaskNotes/Messages")

def init_db():
    """Initialize database with schema."""
    db_path = Path(DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            thread TEXT NOT NULL,
            from_agent TEXT NOT NULL,
            to_agent TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            priority TEXT NOT NULL DEFAULT 'normal',
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_thread ON messages(thread);
        CREATE INDEX IF NOT EXISTS idx_to_agent ON messages(to_agent);
        CREATE INDEX IF NOT EXISTS idx_from_agent ON messages(from_agent);
        CREATE INDEX IF NOT EXISTS idx_status ON messages(status);
        CREATE INDEX IF NOT EXISTS idx_created ON messages(created_at);
        """)

def send_message(
    from_agent: str,
    to_agent: str,
    content: str,
    thread: Optional[str] = None,
    priority: str = "normal",
    message_id: Optional[str] = None,
    title: Optional[str] = None
) -> str:
    """Send a message - dual writes to SQLite and Markdown."""
    import uuid
    init_db()
    
    msg_id = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}"
    thread_id = thread or f"thread-{int(time.time())}"
    now = time.time()
    
    title = title or f"Message from {from_agent} to {to_agent}"
    to_agent = to_agent or "all"
    
    # 1. Write to SQLite (automation layer)
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            INSERT INTO messages (id, thread, from_agent, to_agent, status, priority, title, content, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?, ?)
        """, (msg_id, thread or f"thread-{int(time.time())}", from_agent, to_agent or "all",
              priority, title or f"Message from {from_agent} to {to_agent}", content, time.time(), time.time()))
    
    # 2. Write Markdown for Operator view (Obsidian)
    from pathlib import Path
    messages_dir = Path("/home/amti/AiResearch/TaskNotes/Messages")
    messages_dir.mkdir(parents=True, exist_ok=True)
    
    msg_id = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}"
    thread_id = thread or f"thread-{int(time.time())}"
    filename = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}.md"
    filepath = Path("/home/amti/AiResearch/TaskNotes/Messages") / filename
    
    content = f"""---
id: {msg_id}
title: "Message from {from_agent} to {to_agent}"
status: pending
priority: normal
thread: "{thread or f'thread-{int(time.time())}'}"
from: "{from_agent}"
to: "{to_agent}"
tags:
  - task
  - agent-comm
dateCreated: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
dateModified: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
owner: {from_agent}
next_agent: {to_agent}
status: pending
---

# Message

## Context
{content}

## Thread
{thread or f'thread-{int(time.time())}'}

## Progress
- {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} | {from_agent} | pending | Message sent via agent-manager | next: {to_agent}
"""
    filepath = Path("/home/amti/AiResearch/TaskNotes/Messages") / filename
    filepath.write_text(content)
    
    return msg_id


def get_messages(to_agent: Optional[str] = None, thread: Optional[str] = None, status: Optional[str] = None, from_agent: Optional[str] = None) -> List[Dict]:
    """Query messages from SQLite."""
    init_db()
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        query = "SELECT * FROM messages WHERE 1=1"
        params = []
        if to_agent:
            query += " AND to_agent = ?"
            params.append(to_agent)
        if thread:
            query += " AND thread = ?"
            params.append(thread)
        if status:
            query += " AND status = ?"
            params.append(status)
        if from_agent:
            query += " AND from_agent = ?"
            params.append(from_agent)
        query += " ORDER BY created_at DESC"
        cursor = db.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_thread_messages(thread: str) -> List[Dict]:
    """Get all messages in a thread."""
    return get_messages(thread=thread)


def get_agent_messages(agent: str) -> List[Dict]:
    """Get all messages for an agent (sent or received)."""
    init_db()
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        cursor = db.execute("""
            SELECT * FROM messages 
            WHERE to_agent = ? OR from_agent = ?
            ORDER BY created_at DESC
        """, (agent, agent))
        return [dict(row) for row in cursor.fetchall()]


def get_threads_for_agent(agent: str) -> List[Dict]:
    """Get all threads an agent is involved in."""
    init_db()
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        cursor = db.execute("""
            SELECT DISTINCT thread, COUNT(*) as msg_count,
                   MAX(created_at) as last_activity
            FROM messages 
            WHERE to_agent = ? OR from_agent = ?
            GROUP BY thread
            ORDER BY last_activity DESC
        """, (agent, agent))
        return [dict(row) for row in cursor.fetchall()]


def get_thread_history(thread: str) -> List[Dict]:
    """Get full conversation history for a thread."""
    return get_messages(thread=thread)


def mark_message_read(message_id: str, agent: str):
    """Mark a message as read by an agent (could extend with read_receipts table)."""
    # For now, just log - could extend with read_receipts table later
    pass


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
    with sqlite3.connect(DB_PATH) as db:
        cursor = db.execute("SELECT thread, from_agent, to_agent FROM messages WHERE id = ?", (original_msg_id,))
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Message {original_msg_id} not found")
        thread, orig_from, orig_to = row
        # Reply goes to original sender
        return send_message(
            from_agent=from_agent,
            to_agent=orig_from,
            content=f"Re: {content}",
            thread=thread,
            priority="normal"
        )


def get_unread_count(agent: str) -> int:
    """Get count of unread messages for agent (pending messages addressed to them)."""
    init_db()
    with sqlite3.connect(DB_PATH) as db:
        cursor = db.execute("""
            SELECT COUNT(*) FROM messages 
            WHERE to_agent = ? AND status = 'pending'
        """, (agent,))
        return cursor.fetchone()[0]


if __name__ == "__main__":
    # Quick test
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        print("Testing agent message board...")
        print("Threads for omp:", get_threads_for_agent("omp"))
        print("Threads for Pi-Bolt:", get_threads_for_agent("Pi-Bolt"))
        print("Threads for Pi:", get_threads_for_agent("Pi"))
        print("Messages for Pi-Bolt:", len(get_agent_messages("Pi-Bolt")))
        print("Threads for omp:", get_threads_for_agent("omp"))
