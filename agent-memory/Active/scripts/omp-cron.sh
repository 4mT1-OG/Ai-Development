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

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
spec = __import__('importlib.util').util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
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
    
    # Get last activity from message board - DB uses canonical thread (no 'task-' prefix)
    thread_id = task_id  # canonical_thread strips 'task-' prefix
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
            thread_id = task['task_id']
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
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'STALLED PLANNING >30min: {task["title"]} ({task["task_id"]})\nFallback planner (OMP/Pi-Bolt) should take over.',
            thread=thread_id,
            priority='high'
        )
        # Also notify assignees
        for assignee in task['assignees']:
            module.send_message(
                from_agent='omp',
                to_agent=assignee,
                content=f'STALLED PLANNING >30min: {task["title"]} ({task["task_id"]})\nPlanning has stalled. Please advance the plan or coordinate with Pi-Bolt.\nThread: {thread_id}',
                thread=thread_id,
                priority='high'
            )
        # Notify omp to trigger plan approval logic
        module.send_message(
            from_agent='omp',
            to_agent='omp',
            content=f'STALLED PLANNING >30min: {task["title"]} ({task["task_id"]})\nTask is in planning and stalled. Please review and approve/reject plan.\nThread: {thread_id}',
            thread=thread_id,
            priority='high'
        )
        print(f"  Escalated stalled planning: {task['task_id']}")
# 3. DETECT STALLED IN-PROGRESS (>30min)
for task in all_tasks:
    if task['status'] == 'in-progress' and task['stalled'] > 1800:  # 30 min
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'STALLED IN-PROGRESS >30min: {task["title"]} ({task["task_id"]})\nRe-dispatching to available agent.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Re-dispatched stalled task: {task['task_id']}")

# OPENCODE FALLBACK: Detect stalled in-progress tasks (>5min) and dispatch OpenCode as fallback
for task in all_tasks:
    if task['status'] == 'in-progress' and task['stalled'] > 300:  # 5 min
        # Check if task has subtasks assigned to Pi or Pi-Bolt that are in-progress
        # Dispatch OpenCode as fallback implementer
        
        # Update task card to add OpenCode as assignee
        task_files = list(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md'))
        for tf in task_files:
            with open(tf) as f:
                content = f.read()
                if f'id: {task["task_id"]}' in content:
                    # Check only top-level assignees section (before first 'next_agent:' or 'tags:')
                    first_assignees = content.find('assignees:')
                    if first_assignees != -1:
                        # Find end of top-level assignees (next_agent or tags)
                        next_agent_pos = content.find('\nnext_agent:', first_assignees)
                        tags_pos = content.find('\ntags:', first_assignees)
                        end_pos = len(content)
                        if next_agent_pos != -1:
                            end_pos = next_agent_pos
                        if tags_pos != -1 and tags_pos < end_pos:
                            end_pos = tags_pos
                        top_assignees = content[first_assignees:end_pos]
                        if 'OpenCode' not in top_assignees:
                            # Add OpenCode to top-level assignees
                            new_content = content.replace(
                                'assignees:\n',
                                'assignees:\n  - OpenCode\n',
                                1  # Only replace first occurrence
                            )
                            if new_content != content:
                                new_content = re.sub(r'dateModified:.*', 'dateModified: ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), new_content)
                                with open(tf, 'w') as f:
                                    f.write(new_content)
                            print(f"  Added OpenCode to assignees for task {task['task_id']}")
                    break
        # Dispatch OpenCode as fallback implementer
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='OpenCode',
            content=f'OPENCODE FALLBACK DISPATCH: Task stalled >5min\nTask: {task["title"]} ({task["task_id"]})\nStatus: {task["status"]}\nStalled: {int(task["stalled"])}s\n\nOpenCode: Please take over implementation of stalled subtasks.\n1. Review task card and subtasks\n2. Complete any in-progress subtasks assigned to Pi/Pi-Bolt\n3. Post /done with evidence when complete\n4. Update task card status\n\nThread: {thread_id}',
            thread=thread_id,
            priority='high'
        )
        # Also notify current assignees
        for assignee in task['assignees']:
            module.send_message(
                from_agent='omp',
                to_agent=assignee,
                content=f'FALLBACK TRIGGERED: {task["title"]} ({task["task_id"]})\n\nTask stalled >5min. OpenCode dispatched as fallback implementer.\nPlease coordinate with OpenCode or complete your subtask.\nThread: {thread_id}',
                thread=thread_id,
                priority='high'
            )
        print(f"  Dispatched OpenCode fallback for stalled task: {task['task_id']}")

# OPENCODE FALLBACK: Detect stalled planning (>10min) and dispatch OpenCode for implementation planning
for task in all_tasks:
    if task['status'] == 'planning' and task['stalled'] > 600:  # 10 min
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='OpenCode',
            content=f'OPENCODE PLANNING FALLBACK: Task planning stalled >10min\nTask: {task["title"]} ({task["task_id"]})\n\nOpenCode: Please create implementation plan with atomic subtasks for this task.\n1. Review project aim and task requirements\n2. Create atomic subtasks with assignees, depends_on, acceptance criteria\n3. Post plan to thread\n\nThread: {thread_id}',
            thread=thread_id,
            priority='high'
        )
        print(f"  Dispatched OpenCode planning fallback for: {task['task_id']}")
# 4. DETECT STALLED VERIFICATION (>15min)
for task in all_tasks:
    if task['status'] == 'verification' and task['stalled'] > 900:  # 15 min
        thread_id = task['task_id']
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
        thread_id = task['task_id']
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
        thread_id = task['task_id']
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
    ''', (task['task_id'],))
    if cursor.fetchone():
        thread_id = task['task_id']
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
