#!/usr/bin/env python3
"""
SQLite Message Queue for Agent Communication
Dual-write: SQLite (automation) + Markdown (Operator view in Obsidian)
"""

import sqlite3
import uuid
import time
import os
from pathlib import Path
from typing import Optional, List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
DB_PATH = Path("/home/amti/AiResearch/TaskNotes/Messages/messages.db")
MESSAGES_DIR = Path("/home/amti/AiResearch/TaskNotes/Messages")

SCHEMA = """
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
CREATE INDEX IF NOT EXISTS idx_status ON messages(status);
CREATE INDEX IF NOT EXISTS idx_created ON messages(created_at);
"""

def init_db():
    """Initialize database with schema."""
    db_path = Path(DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.executescript(SCHEMA)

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
  - message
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


def get_messages(to_agent: Optional[str] = None, thread: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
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
        query += " ORDER BY created_at DESC"
        cursor = db.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def update_status(message_id: str, status: str):
    """Update message status in SQLite."""
    with sqlite3.connect(DB_PATH) as db:
        db.execute("UPDATE messages SET status = ?, updated_at = ? WHERE id = ?", 
                   (status, time.time(), message_id))


def get_messages_for_kanban() -> list:
    """Get all messages formatted for Kanban view."""
    messages = get_messages()
    return [{
        "id": m["id"],
        "title": m["title"],
        "status": m["status"],
        "thread": m["thread"],
        "from": m["from_agent"],
        "to": m["to_agent"],
        "priority": m["priority"],
        "created_at": m["created_at"],
    } for m in messages]


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Quick test
        init_db()
        msg_id = send_message("omp", "Pi-Bolt", "Test from Python", "thread-test", "high")
        print(f"Sent message: {msg_id}")
        msgs = get_messages()
        print(f"Total messages: {len(msgs)}")
