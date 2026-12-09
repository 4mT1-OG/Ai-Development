#!/usr/bin/env bash
# Task Handover Daemon - Idle Detection & Handover Request
# Runs every 5 minutes, detects idle agents and facilitates task handovers
# Prevents agent idle time and stuck loops

set -euo pipefail
cd /home/amti/AiResearch

python3 << 'PYEOF'
import sys
import sqlite3
import re
import time
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
import importlib.util
spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Task Handover Daemon started")

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

def already_notified(thread_id, kind, sig):
    """True if a system message of `kind` was already sent for this exact task state."""
    cursor.execute(
        "SELECT COUNT(*) FROM messages WHERE thread = ? AND from_agent = 'system' "
        "AND content LIKE ? AND content LIKE ?",
        (thread_id, kind + '%', '%STATE: [' + sig + ']%'),
    )
    return cursor.fetchone()[0] > 0

# Configuration
IDLE_THRESHOLD = 300  # 5 minutes in seconds
HANDOVER_DELAY = 600  # 10 minutes before forced handover

# Get all agents
agents = ['Pi-Bolt', 'Pi', 'omp', 'Operator', 'OpenCode']

for agent in agents:
    # Check agent's last activity
    cursor.execute('''
        SELECT MAX(created_at) FROM messages 
        WHERE from_agent = ?
    ''', (agent,))
    last_activity = cursor.fetchone()[0]
    
    if not last_activity:
        continue
    
    idle_time = time.time() - last_activity
    
    if idle_time < IDLE_THRESHOLD:
        continue
    
    print(f"  Agent {agent} idle for {idle_time:.0f}s")
    
    # Find tasks where this agent is assignee or next_agent
    task_files = list(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md'))
    
    for task_file in task_files:
        content = task_file.read_text()
        
        def get_field(k):
            m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
            return m.group(1).strip() if m else ''
        
        task_id = get_field('id')
        status = get_field('status')
        assignees_raw = get_field('assignees')
        next_agent = get_field('next_agent')
        title = get_field('title')
        
        assignees = []
        if assignees_raw:
            for line in assignees_raw.split('\n'):
                line = line.strip()
                if line.startswith('- '):
                    assignees.append(line[2:].strip())
        
        is_assignee = agent in assignees
        is_next = (next_agent == agent)
        
        if not (is_assignee or is_next):
            continue
        
        # Skip completed tasks
        if status == 'done':
            continue
        
        # DB stores threads canonically (no 'task-' prefix); canonical_thread() strips it
        thread_id = task_id
        
        # Get task's last activity
        cursor.execute('''
            SELECT MAX(created_at) FROM messages WHERE thread = ?
        ''', (thread_id,))
        task_last_activity = cursor.fetchone()[0] or 0
        task_idle = time.time() - task_last_activity
        
        # Notify once per task state: any status/assignee/next_agent edit bumps dateModified
        sig = f"{status}|{get_field('dateModified')}|{next_agent}"
        # shortcut: assignee and next branches dedup separately, so a task with both can
        # emit one REQUEST(+NOTIFICATION) and one READY per state. Bounded/one-time, not a
        # loop. Upgrade to a per-recipient state ledger if this proves noisy.
        kind = 'HANDOVER REQUEST' if is_assignee else 'TASK READY FOR HANDOVER'
        if already_notified(thread_id, kind, sig):
            continue
        
        # Determine handover type
        if is_assignee and task_idle > HANDOVER_DELAY:
            # Agent stuck on task - request completion
            print(f"  HANDOVER REQUEST: {task_id} (assignee {agent} idle {task_idle:.0f}s)")
            
            # Send handover request to current assignee
            handover_id = f"hr-{task_id}-{agent}-{int(time.time())}"
            module.send_message(
                from_agent='system',
                to_agent=agent,
                content=f"HANDOVER REQUEST {handover_id} - Task completion status needed\n\n"
                        f"Task: {title} ({task_id})\n"
                        f"Current status: {status}\n"
                        f"You are assignee. Last activity: {task_idle:.0f}s ago.\n"
                        f"Next agent: {next_agent}\n\n"
                        f"Please respond with:\n"
                        f"1. Current progress (%)\n"
                        f"2. Blockers (if any)\n"
                        f"3. Estimated completion time\n"
                        f"4. Confirm ready for handover to {next_agent}\n\n"
                        f"Use /done [evidence] to complete, /blocked [reason] to block, "
                        f"or /assign @{next_agent} to hand over.\n"
                        f"STATE: [{sig}]",
                thread=thread_id,
                priority='high'
            )
            
            # Notify next agent
            if next_agent and next_agent != agent:
                module.send_message(
                    from_agent='system',
                    to_agent=next_agent,
                    content=f"HANDOVER NOTIFICATION: {title} ({task_id})\n\n"
                            f"Current assignee ({agent}) has been idle {task_idle:.0f}s.\n"
                            f"Handover requested. You are next_agent.\n"
                            f"Current status: {status}\n"
                            f"Task thread: {thread_id}\n\n"
                            f"Stand by for handover or take over if urgent.",
                    thread=thread_id,
                    priority='high'
                )
        
        elif is_next and task_idle > HANDOVER_DELAY:
            # Next agent should be aware task is ready (dedup handled above by state)
            print(f"  NEXT AGENT NOTIFICATION: {task_id} ready for {agent}")
            
            module.send_message(
                from_agent='system',
                to_agent=agent,
                content=f"TASK READY FOR HANDOVER: {title} ({task_id})\n\n"
                        f"Previous assignee idle {task_idle:.0f}s.\n"
                        f"Status: {status}\n"
                        f"You are next_agent. Task thread: {thread_id}\n\n"
                        f"Review task status and take over when ready.\n"
                        f"Use /assign @{agent} to accept handover.\n"
                        f"STATE: [{sig}]",
                thread=thread_id,
                priority='normal'
            )

# COMPLETION-TRIGGERED HANDOVER: Detect recently completed tasks and notify next_agent
# This runs regardless of idle detection - fires immediately after task completion
cursor.execute('''
    SELECT thread, MAX(created_at) as completed_at
    FROM messages 
    WHERE content LIKE '%/done%' 
    AND created_at > ?
    GROUP BY thread
''', (time.time() - 3600,))
recent_completions = cursor.fetchall()

for (thread_id, completed_at) in recent_completions:
    if not thread_id.startswith('task-'):
        continue
    task_id = thread_id[5:]
    
    # Find task card
    task_files = list(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md'))
    for task_file in task_files:
        content = task_file.read_text()
        
        def get_field(k):
            m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
            return m.group(1).strip() if m else ''
        
        if f'id: {task_id}' not in content:
            continue
        
        status = get_field('status')
        next_agent = get_field('next_agent')
        title = get_field('title')
        
        # Verify task is done and has next_agent
        if status == 'done' and next_agent:
            sig = f"{status}|{get_field('dateModified')}|{next_agent}"
            if not already_notified(thread_id, 'COMPLETION HANDOVER', sig):
                print(f"  COMPLETION HANDOVER: {task_id} -> {next_agent}")
                
                # Notify next_agent immediately
                module.send_message(
                    from_agent='system',
                    to_agent=next_agent,
                    content=f"COMPLETION HANDOVER: {title} ({task_id})\n\n"
                            f"Task completed at {datetime.fromtimestamp(completed_at).strftime('%Y-%m-%d %H:%M:%S')}.\n"
                            f"Status: {status}\n"
                            f"You are next_agent. Task thread: {thread_id}\n\n"
                            f"Please take over the next phase. Review task card for context.\n"
                            f"Use /assign @{next_agent} to confirm acceptance.\n"
                            f"STATE: [{sig}]",
                    thread=thread_id,
                    priority='high'
                )
                
                # Also notify Operator for tracking
                module.send_message(
                    from_agent='system',
                    to_agent='Operator',
                    content=f"TASK COMPLETED: {title} ({task_id})\n\n"
                            f"Handover to {next_agent} initiated.\n"
                            f"Task thread: {thread_id}",
                    thread=thread_id,
                    priority='normal'
                )
        break

# Also check for tasks that moved to final-confirmation (awaiting Operator approval)
cursor.execute('''
    SELECT DISTINCT thread FROM messages 
    WHERE content LIKE '%final-confirmation%' 
    AND created_at > ?
''', (time.time() - 3600,))
final_confirmations = cursor.fetchall()

for (thread_id,) in final_confirmations:
    if not thread_id.startswith('task-'):
        continue
    task_id = thread_id[5:]
    
    task_files = list(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md'))
    for task_file in task_files:
        content = task_file.read_text()
        
        def get_field(k):
            m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
            return m.group(1).strip() if m else ''
        
        if f'id: {task_id}' not in content:
            continue
        
        status = get_field('status')
        title = get_field('title')
        
        if status == 'final-confirmation':
            sig = f"{status}|{get_field('dateModified')}|{get_field('next_agent')}"
            if not already_notified(thread_id, 'FINAL-CONFIRMATION READY', sig):
                print(f"  FINAL-CONFIRMATION READY: {task_id} -> Operator")
                
                module.send_message(
                    from_agent='system',
                    to_agent='Operator',
                    content=f"FINAL-CONFIRMATION READY: {title} ({task_id})\n\n"
                            f"All subtasks verified. Task awaiting your approval.\n"
                            f"Status: {status}\n"
                            f"Task thread: {thread_id}\n\n"
                            f"Please review and approve with /done or request changes.\n"
                            f"STATE: [{sig}]",
                    thread=thread_id,
                    priority='high'
                )
        break

conn.close()
print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Task Handover Daemon completed")
PYEOF