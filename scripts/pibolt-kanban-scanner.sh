#!/usr/bin/env bash
# Pi-Bolt Kanban Scanner - Continuous Task Processing
# Scans Kanban board continuously, processes tasks per kanban process diagram
# Ensures Pi-Bolt never idles when tasks are available

set -euo pipefail
cd /home/amti/AiResearch

# Import the message queue module
python3 << 'PYEOF'
import sys
import importlib.util
import re
from pathlib import Path
import time
import sqlite3

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner started")

# Connect to DB to check for recent messages
conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# Scan for actionable tasks in TaskNotes/Tasks
root = Path('/home/amti/AiResearch/TaskNotes/Tasks')
actionable = []

for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    s = f.read_text()
    def get(k):
        m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
        return m.group(1).strip() if m else ''
    status = get('status')
    owner = get('owner')
    title = get('title')
    task_id = get('id')
    if status in {'proposition', 'planning', 'in-progress', 'verification'}:
        actionable.append({
            'file': f.name,
            'title': title,
            'status': status,
            'owner': owner,
            'task_id': task_id
        })

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner started")
print(f"Found {len(actionable)} actionable tasks:")

for task in actionable:
    print(f"  {task['task_id']} | {task['title']} | {task['status']} | {task['owner']}")

# Process each actionable task ONCE per scan
for task in actionable:
    if task['owner'] == 'Pi-Bolt' and task['status'] in {'proposition', 'planning', 'in-progress', 'verification'}:
        print(f"Processing: {task['title']} ({task['task_id']})")
        
        # Check if we already sent a message for this task recently (within last hour)
        thread_id = f'task-{task["task_id"]}'
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE thread = ? AND from_agent = 'omp' AND to_agent = 'Pi-Bolt'
            AND created_at > datetime('now', '-1 hour')
        ''', (thread_id,))
        recent_count = cursor.fetchone()[0]
        
        if recent_count > 0:
            print(f"  Skipping - already sent {recent_count} message(s) in last hour")
            continue
        
        # Handle proposition -> planning transition
        if task['status'] == 'proposition':
            print(f"Processing proposition: {task['title']} ({task['task_id']})")
            
            # Notify Pi-Bolt of new proposition (self-notification for processing)
            msg_id = module.send_message(
                from_agent='omp',
                to_agent='Pi-Bolt',
                content=f'NEW PROPOSITION ASSIGNED: {task["title"]}\n\nTask ID: {task["task_id"]}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with Pi if needed\n4. Move task to "planning" status\n5. Coordinate with Pi for implementation if needed\n\nTask thread: task-{task["task_id"]}',
                thread=thread_id,
                priority='high'
            )
            print(f'Notified Pi-Bolt of new proposition: {msg_id}')
        
        # Handle planning -> in-progress transition
        elif task['status'] == 'planning':
            print(f"Task in planning: {task['title']}")
            # Check if Pi has created a plan
            # Pi-Bolt should coordinate with Pi for implementation

        # Handle in-progress tasks
        elif task['status'] == 'in-progress':
            print(f"Task in progress: {task['title']}")
            # Continue working on task
            
        # Handle verification tasks
        elif task['status'] == 'verification':
            print(f"Task in verification: {task['title']}")

# Handle completed tasks - notify orchestrator
for task in actionable:
    if task['status'] == 'done':
        print(f"Task completed: {task['title']}")
        # Check if we already notified
        thread_id = f'task-{task["task_id"]}'
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE thread = ? AND from_agent = 'system' AND to_agent = 'omp'
            AND created_at > datetime('now', '-1 hour')
        ''', (thread_id,))
        recent_count = cursor.fetchone()[0]
        
        if recent_count == 0:
            # Notify orchestrator (omp) of completion
            module.send_message(
                from_agent='system',
                to_agent='omp',
                content=f'TASK COMPLETED: {task["title"]}\n\nTask ID: {task["task_id"]}\nCompleted by: Pi-Bolt\n\nPlease review and delegate next task or note completion.',
                thread=thread_id,
                priority='normal'
            )
            print(f'Notified orchestrator of completion: {task["title"]}')
        else:
            print(f"  Skipping completion notification - already sent")

conn.close()

print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner completed")

PYEOF
