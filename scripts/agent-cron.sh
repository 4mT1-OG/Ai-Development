#!/usr/bin/env bash
# Agent Cron Service - Task Awareness (every 15 minutes)
# Each agent runs this to check message board for their tasks

set -euo pipefail
AGENT="${1:-}"
if [ -z "$AGENT" ]; then
    echo "Usage: $0 <agent-name>"
    exit 1
fi

cd /home/amti/AiResearch

python3 -c "
import sys
import sqlite3
import re
import time
import glob
import os

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = __import__('importlib.util').util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = __import__('importlib.util').util.module_from_spec(spec)
spec.loader.exec_module(module)

agent = sys.argv[1]
print(f'[{time.strftime(\"%Y-%m-%d %H:%M:%S\")}] {agent} Cron: Checking message board')

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# Find messages where to_agent = this agent (created_at is Unix timestamp)
# Use strftime to get Unix timestamp for 1 hour ago
one_hour_ago = int(time.time()) - 3600

cursor.execute('''
    SELECT DISTINCT thread FROM messages 
    WHERE to_agent = ? AND created_at > ?
''', (agent, one_hour_ago))
threads = cursor.fetchall()

if not threads:
    print(f'  No messages for {agent} in last hour')
    conn.close()
    sys.exit(0)

for (thread_id,) in threads:
    cursor.execute('''
        SELECT content, from_agent, created_at FROM messages 
        WHERE thread = ? ORDER BY created_at DESC LIMIT 5
    ''', (thread_id,))
    messages = cursor.fetchall()
    
    if not messages:
        continue
    
    task_id = thread_id
    if thread_id.startswith('task-'):
        task_id = thread_id[5:]
    
    task_files = glob.glob('/home/amti/AiResearch/TaskNotes/Tasks/*.md')
    task_file = None
    for tf in task_files:
        with open(tf) as f:
            content = f.read()
            if f'id: {task_id}' in content:
                task_file = tf
                break
    
    if not task_file:
        continue
    
    with open(task_file) as f:
        content = f.read()
    
    def get_field(k):
        m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
        return m.group(1).strip() if m else ''
    
    status = get_field('status')
    assignees_raw = get_field('assignees')
    title = get_field('title')
    task_id_parsed = get_field('id')
    
    assignees = []
    if assignees_raw:
        for line in assignees_raw.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                assignees.append(line[2:].strip())
    
    next_agent = get_field('next_agent')
    
    is_assignee = agent in assignees
    is_next = (next_agent == agent)
    
    if not (is_assignee or is_next):
        continue
    
    latest_msg = messages[0][0] if messages else ''
    latest_from = messages[0][1] if messages else ''
    
    print(f'  Task: {task_id} | Status: {status} | Assignees: {assignees} | Next: {next_agent}')
    print(f'  Latest from {latest_from}: {latest_msg[:80]}...')
    
    action = None
    if is_assignee:
        if 'proposition' in status.lower():
            action = 'review_and_plan'
        elif 'planning' in status.lower():
            action = 'plan_and_create_subtasks'
        elif 'in-progress' in status.lower():
            action = 'execute'
        elif 'verification' in status.lower():
            action = 'verify'
    elif is_next:
        action = 'prepare_for_handoff'
    
    if action:
        print(f'  ACTION: {action} for {task_id}')
        
        thread_id = f'task-{task_id}'
        if action in ['review_and_plan', 'plan_and_create_subtasks']:
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Reviewing {task_id} - {action}',
                thread=thread_id,
                priority='normal'
            )
        elif action == 'execute':
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Executing {task_id}',
                thread=thread_id,
                priority='normal'
            )
        elif action == 'verify':
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Verifying {task_id}',
                thread=thread_id,
                priority='normal'
            )
        elif action == 'prepare_for_handoff':
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Preparing handoff for {task_id}',
                thread=thread_id,
                priority='normal'
            )
        
    print(f'  Processed {task_id}: {action}')

print(f'\n[{time.strftime(\"%Y-%m-%d %H:%M:%S\")}] {agent} Cron completed')
" "$1"
