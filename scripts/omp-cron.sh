#!/usr/bin/env bash
# OMP Cron Service - Continuous Board Orchestration (every 5 minutes)
# Scans all tasks, prevents breakdowns, orchestrates flow

set -euo pipefail
cd /home/amti/AiResearch

python3 << 'PYEOF'
import sys
import sqlite3
import re
from pathlib import Path
import time

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = __import__('importlib.util').util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = __import__('importlib.util').util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron Service started")

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# Scan all tasks
tasks_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
all_tasks = []

for f in sorted(tasks_dir.glob('*.md')):
    s = f.read_text()
    def get(k):
        m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', s)
        return m.group(1).strip() if m else ''
    
    status = get('status')
    assignees_raw = get('assignees')
    title = get('title')
    task_id = get('id')
    owner = get('owner') or ''
    
    # Parse assignees
    assignees = []
    if assignees_raw:
        for line in assignees_raw.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                assignees.append(line[2:].strip())
    
    # Get last activity from message board
    thread_id = f'task-{task_id}'
    cursor.execute('''
        SELECT MAX(created_at) FROM messages WHERE thread = ?
    ''', (thread_id,))
    last_activity = cursor.fetchone()[0] or 0
    
    stalled = time.time() - last_activity if last_activity else float('inf')
    
    all_tasks.append({
        'task_id': task_id,
        'title': title,
        'status': status,
        'assignees': assignees,
        'owner': owner,
        'stalled': stalled,
        'thread_id': thread_id
    })

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron: Scanned {len(all_tasks)} tasks")

# 1. DETECT STALLED PROPOSITIONS (>10min)
for task in all_tasks:
    if task['status'] == 'proposition' and task['stalled'] > 600:  # 10 min
        if not task['assignees']:
            # Auto-assign investigator + planner
            thread_id = f'task-{task["task_id"]}'
            module.send_message(
                from_agent='omp',
                to_agent='Pi-Bolt',
                content=f'AUTO-ASSIGN: Proposition stalled >10min\nTask: {task["title"]} ({task["task_id"]})\nAssigning Pi-Bolt as investigator + planner.',
                thread=thread_id,
                priority='high'
            )
            print(f"  Auto-assigned stalled proposition: {task['task_id']}")

# 2. DETECT STALLED PLANNING (>30min)
for task in all_tasks:
    if task['status'] == 'planning' and task['stalled'] > 1800:  # 30 min
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'STALLED PLANNING >30min: {task["title"]} ({task["task_id"]})\nFallback planner (OMP/Pi-Bolt) should take over.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Escalated stalled planning: {task['task_id']}")

# 3. DETECT STALLED IN-PROGRESS (>30min)
for task in all_tasks:
    if task['status'] == 'in-progress' and task['stalled'] > 1800:  # 30 min
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'STALLED IN-PROGRESS >30min: {task["title"]} ({task["task_id"]})\nRe-dispatching to available agent.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Re-dispatched stalled task: {task['task_id']}")

# 4. DETECT STALLED VERIFICATION (>15min)
for task in all_tasks:
    if task['status'] == 'verification' and task['stalled'] > 900:  # 15 min
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='omp',
            content=f'STALLED VERIFICATION >15min: {task["title"]} ({task["task_id"]})\nAttempting auto-verify or escalating to OMP.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Escalated stalled verification: {task['task_id']}")

# 5. DETECT STALLED FINAL-CONFIRMATION (>60min)
for task in all_tasks:
    if task['status'] == 'final-confirmation' and task['stalled'] > 3600:  # 60 min
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='Operator',
            content=f'STALLED FINAL-CONFIRMATION >60min: {task["title"]} ({task["task_id"]})\nNudging Operator for approval.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Nudged Operator: {task['task_id']}")

# 6. DETECT UNASSIGNED TASKS
for task in all_tasks:
    if task['status'] in {'proposition', 'planning', 'in-progress', 'verification'} and not task['assignees']:
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'UNASSIGNED TASK: {task["title"]} ({task["task_id"]})\nAuto-assigning by skill + availability.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Auto-assigned unassigned task: {task['task_id']}")

# 7. DETECT BLOCKED TASKS
for task in all_tasks:
    cursor.execute('''
        SELECT content FROM messages WHERE thread = ? AND from_agent = 'system' AND content LIKE '%blocked%'
        ORDER BY created_at DESC LIMIT 1
    ''', (f'task-{task["task_id"]}',))
    if cursor.fetchone():
        thread_id = f'task-{task["task_id"]}'
        module.send_message(
            from_agent='omp',
            to_agent='Operator',
            content=f'BLOCKED TASK: {task["title"]} ({task["task_id"]})\nEscalating to Operator.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Escalated blocked task: {task['task_id']}")

# 8. DETECT DEPENDENCIES MET - DISPATCH READY SUBTASKS
# (Simplified for now)

print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron completed")

conn.close()
PYEOF
