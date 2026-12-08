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

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner started")

# Continuous loop - run every 30 seconds within the 30-minute timer window
# The systemd timer runs this script every 30 minutes, but we can also loop internally
# For systemd timer, we run once per trigger. Let's make it process all available tasks.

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

# Process each actionable task
for task in actionable:
    if task['owner'] == 'Pi-Bolt' and task['status'] in {'proposition', 'planning', 'in-progress', 'verification'}:
        print(f"Processing: {task['title']} ({task['task_id']})")
        
        # Handle proposition -> planning transition
        if task['status'] == 'proposition':
            print(f"Processing proposition: {task['title']} ({task['task_id']})")
            
            # Notify Pi-Bolt of new proposition (self-notification for processing)
            msg_id = module.send_message(
                from_agent='omp',
                to_agent='Pi-Bolt',
                content=f'NEW PROPOSITION ASSIGNED: {task["title"]}\n\nTask ID: {task["task_id"]}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with Pi if needed\n4. Move task to "planning" status\n5. Coordinate with Pi for implementation if needed\n\nTask thread: task-{task["task_id"]}',
                thread=f'task-{task["task_id"]}',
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
            # Notify orchestrator (omp) of completion
            module.send_message(
                from_agent='system',
                to_agent='omp',
                content=f'TASK COMPLETED: {task["title"]}\n\nTask ID: {task["task_id"]}\nCompleted by: Pi-Bolt\n\nPlease review and delegate next task or note completion.',
                thread=f'task-{task["task_id"]}',
                priority='normal'
            )
            print(f'Notified orchestrator of completion: {task["title"]}')

    # CRITICAL: After completing a task, immediately check for next available task
    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Checking for next available task...")
    
    # Re-scan for any new actionable tasks after completing current work
    actionable_next = []
    for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
        s = f.read_text()
        def get(k):
            m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
            return m.group(1).strip() if m else ''
        status = get('status')
        owner = get('owner')
        title = get('title')
        task_id = get('id')
        if status in {'proposition', 'planning', 'in-progress', 'verification'} and owner == 'Pi-Bolt':
            actionable.append({
                'file': f.name,
                'title': get('title'),
                'status': status,
                'owner': owner,
                'task_id': task_id
            })
    
    if actionable:
        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] NEXT TASK AVAILABLE: {actionable[0]['title']} ({actionable[0]['task_id']}) - IMMEDIATELY PROCESSING")
        # Immediately process the next task
        for task in actionable:
            if task['status'] == 'proposition':
                print(f"IMMEDIATELY PROCESSING NEXT: {task['title']} ({task['task_id']})")
                # Auto-transition to planning
                print(f"AUTO-TRANSITION: {task['title']} -> planning")
                # Could auto-update task status here via message board
        else:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] No more tasks available for Pi-Bolt. Waiting for next assignment.")

print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner completed")

PYEOF
