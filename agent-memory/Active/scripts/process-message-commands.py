#!/usr/bin/env python3
"""Process message commands from SQLite database: /done, /blocked, /assign, etc.
Updates corresponding task cards based on message content.
Replaces process-message-commands.sh which only worked with markdown files.
"""
import re
import sys
import sqlite3
import time
from pathlib import Path
import yaml

# Add agent-message-board to path
sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
import importlib.util

spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py',
)
amb_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(amb_module)

DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
TASK_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')


def normalize_id(task_id: str) -> str:
    """Normalize task ID to consistent format (YYYYMMDD-name) for lookups."""
    task_id = task_id.strip()
    if re.match(r'^\d{4}-\d{2}-\d{2}-', task_id):
        parts = task_id.split('-', 3)
        if len(parts) == 4:
            return parts[0] + parts[1] + parts[2] + '-' + parts[3]
    return task_id


def frontmatter(text: str) -> dict:
    m = re.match(r'^---\r?\n(.*?)\r?\n---', text, re.DOTALL)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}


def load_task_cards():
    """Load all task cards into a dict keyed by normalized ID."""
    cards = {}
    for path in TASK_DIR.glob('*.md'):
        text = path.read_text()
        fm = frontmatter(text)
        if fm.get('id'):
            cards[normalize_id(fm['id'])] = (path, text, fm)
    return cards


def update_task_card(task_id: str, subtask_id: str = None, status: str = None, assignees: list = None, next_agent: str = None):
    """Update task card with new status/assignees/next_agent or subtask status."""
    cards = load_task_cards()
    task_id = normalize_id(task_id)
    
    if task_id not in cards:
        print(f"Task not found: {task_id}")
        return False
    
    path, text, fm = cards[task_id]
    changed = False
    
    # Update subtask status if specified
    if subtask_id:
        subtasks = fm.get('subtasks') or []
        for s in subtasks:
            if s.get('id') == subtask_id:
                if status:
                    s['status'] = status
                    changed = True
                break
    
    # Update top-level fields
    if status:
        fm['status'] = status
        changed = True
    if assignees:
        fm['assignees'] = assignees
        changed = True
    if next_agent:
        fm['next_agent'] = next_agent
        changed = True
    
    if changed:
        fm['dateModified'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        
        # Rebuild with full YAML to preserve subtasks
        parts = text.split('---', 3)
        body = parts[2] if len(parts) > 2 else ''
        new_fm_text = '---\n' + yaml.dump(fm, default_flow_style=False, sort_keys=False, allow_unicode=True) + '---\n'
        new_text = new_fm_text + body
        path.write_text(new_text)
        print(f"Updated task {task_id}")
        return True
    
    return False


def process_message_commands():
    """Process pending command messages from the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Find pending messages addressed to 'omp' or 'all' that contain commands
    cursor.execute(
        """SELECT id, thread, from_agent, content FROM messages
           WHERE to_agent IN ('omp', 'all') AND status = 'pending'
           AND (content LIKE '/done %' OR content LIKE '% /done %' 
                OR content LIKE '/blocked %' OR content LIKE '% /blocked %'
                OR content LIKE '/assign %' OR content LIKE '% /assign %'
                OR content LIKE '/verify %' OR content LIKE '% /verify %')
           ORDER BY created_at""",
    )
    rows = cursor.fetchall()
    
    if not rows:
        print("No command messages to process")
        return
    
    for row in rows:
        msg_id = row['id']
        thread = row['thread']
        from_agent = row['from_agent']
        content = row['content']
        task_id = thread[5:] if thread.startswith('task-') else thread
        task_id = normalize_id(task_id)
        
        print(f"Processing command from {from_agent} in {thread}: {content[:80]}")
        
        # Parse /done <subtask_id> <evidence>
        done_match = re.match(r'.*?/done\s+(\S+)\s+(.+)', content, re.DOTALL)
        if done_match:
            subtask_id = done_match.group(1).strip()
            evidence = done_match.group(2).strip()
            update_task_card(task_id, subtask_id=subtask_id, status='done')
            print(f"  Marked subtask {subtask_id} done for task {task_id}")
        
        # Parse /blocked <reason>
        blocked_match = re.match(r'.*?/blocked\s+(.+)', content, re.DOTALL)
        if blocked_match:
            reason = blocked_match.group(1).strip()
            update_task_card(task_id, status='blocked')
            print(f"  Marked task {task_id} blocked: {reason}")
        
        # Parse /assign @agent
        assign_match = re.match(r'.*?/assign\s+@?(\S+)', content)
        if assign_match:
            agent = assign_match.group(1).strip()
            update_task_card(task_id, assignees=[agent])
            print(f"  Assigned task {task_id} to {agent}")
        
        # Parse /verify
        verify_match = re.match(r'.*?/verify', content)
        if verify_match:
            update_task_card(task_id, status='verification')
            print(f"  Set task {task_id} to verification")
        
        # Mark message as processed
        cursor.execute(
            "UPDATE messages SET status = 'read' WHERE id = ?",
            (msg_id,),
        )
    
    conn.commit()
    conn.close()
    print("Done processing command messages")


if __name__ == '__main__':
    process_message_commands()