#!/usr/bin/env python3
"""
Agent Message Board - SQLite + Markdown dual-write message system
Used by all agents for task communication and coordination.
"""

import sqlite3
import uuid
import time
import re
import os
from pathlib import Path
from typing import Optional, List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
DB_PATH = Path("/home/amti/AiResearch/TaskNotes/Messages/messages.db")
MESSAGES_DIR = Path("/home/amti/AiResearch/TaskNotes/Messages")

def init_db():
    """Initialize database with schema."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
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
    title: Optional[str] = None,
    projects: Optional[List[str]] = None,
    _db: Optional[sqlite3.Connection] = None
) -> str:
    """Send a message - dual writes to SQLite and Markdown.
    
    thread = task_id (enforces 1 taskid = 1 thread = 1 message board)
    """
    import uuid
    init_db()
    
    msg_id = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}"
    thread_id = thread or f"{int(time.time())}"  # Use task-id format (thread_id == task_id)
    
    title = title or f"Message from {from_agent} to {to_agent}"
    to_agent = to_agent or "all"
    projects = projects or ["[[Agent-Skill-Workflow-Program]]"]
    
    # 1. Write to SQLite (automation layer)
    def _write_sqlite(db):
        db.execute("""
            INSERT INTO messages (id, thread, from_agent, to_agent, status, priority, title, content, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?, ?)
        """, (msg_id, thread_id, from_agent, to_agent, priority, title or f"Message from {from_agent} to {to_agent}", content, time.time(), time.time()))
    
    if _db is not None:
        _write_sqlite(_db)
    else:
        with sqlite3.connect(DB_PATH, timeout=30) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA busy_timeout=30000")
            _write_sqlite(db)
    
    # 2. Write Markdown for Operator view (Obsidian)
    messages_dir = Path("/home/amti/AiResearch/TaskNotes/Messages")
    messages_dir.mkdir(parents=True, exist_ok=True)
    
    filename = f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}.md"
    filepath = Path("/home/amti/AiResearch/TaskNotes/Messages") / filename
    
    projects_yaml = "\n".join([f"  - {p}" for p in projects])
    
    content_md = f"""---
id: {msg_id}
title: "{title}"
status: pending
priority: {priority}
thread: "{thread_id}"
from: "{from_agent}"
to: "{to_agent}"
projects:
{projects_yaml}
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
{thread_id}

## Progress
- {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} | {from_agent} | pending | Message sent via agent-manager | next: {to_agent}
"""
    filepath.write_text(content_md)
    
    # 3. Push to live channel if server is running
    if thread_id:
        try:
            import requests
            requests.post(
                f"http://127.0.0.1:8765/channel/{thread_id}/send",
                json={"agent": from_agent, "content": content, "type": "message"},
                timeout=0.5
            )
        except Exception:
            pass  # Server not running, skip silently
    
    return msg_id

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
            params.append(thread)
        if status:
            query += " AND status = ?"
            params.append(status)
        if from_agent:
            query += " AND from_agent = ?"
            params.append(from_agent)
        
        query += " ORDER BY created_at DESC"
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
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.execute("""
            SELECT DISTINCT thread, MAX(created_at) as last_activity
            FROM messages 
            WHERE from_agent = ? OR to_agent = ?
            GROUP BY thread
            ORDER BY last_activity DESC
        """, (agent, agent))
        return [dict(row) for row in cursor.fetchall()]

def get_thread_history(thread: str) -> List[Dict]:
    """Get full conversation history for a thread."""
    return get_thread_messages(thread)

def mark_message_read(message_id: str, agent: str):
    """Mark a message as read by an agent (could extend with read_receipts table)."""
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
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        db.row_factory = sqlite3.Row
        cursor = db.execute("SELECT thread, to_agent FROM messages WHERE id = ?", (original_msg_id,))
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Original message {original_msg_id} not found")
        thread = row["thread"]
        to_agent = row["from_agent"]
    
    return send_message(
        from_agent=from_agent,
        to_agent=to_agent,
        content=content,
        thread=thread,
        priority=priority,
        title=f"Re: {original_msg_id}",
    )

def get_unread_count(agent: str) -> int:
    """Get count of unread messages for agent (pending messages addressed to them)."""
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=30000")
        cursor = db.execute("""
            SELECT COUNT(*) FROM messages 
            WHERE to_agent = ? AND status = 'pending'
        """, (agent,))
        return cursor.fetchone()[0]

# Command handlers
def handle_command(agent: str, thread: str, command: str, args: str) -> bool:
    """Process a command from an agent. Returns True if command was handled."""
    # This is a placeholder - actual command processing is in process-message-commands.py
    return False

if __name__ == "__main__":
    import sys
    init_db()
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Quick test
        send_message("omp", "Pi", "Test message", thread="task-20261208-test", priority="high")
        print("Test message sent")
        print("Threads for omp:", get_threads_for_agent("omp"))