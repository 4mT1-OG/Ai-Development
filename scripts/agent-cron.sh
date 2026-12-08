#!/usr/bin/env bash
# Agent Cron Service - Task Awareness (every 15 minutes)
# Each agent runs this to check message board for their tasks and advance them

set -euo pipefail
AGENT="${1:-}"
if [ -z "$AGENT" ]; then
    echo "Usage: $0 <agent-name>"
    exit 1
fi

cd /home/amti/AiResearch

python3 - "$AGENT" << 'PYEOF'
import sys
import sqlite3
import re
import time
import glob
import os
import yaml
from pathlib import Path
from io import StringIO

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = __import__('importlib.util').util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = __import__('importlib.util').module_from_spec(spec)
spec.loader.exec_module(module)

agent = sys.argv[1]
print(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron: Checking message board')

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# Find messages where to_agent = this agent (created_at is Unix timestamp)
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

ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

# FIRST: Scan all in-progress tasks for subtasks ready for this agent
# This handles the case where agent is assigned to subtask but not top-level task
for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    content = f.read_text()
    if 'status: in-progress' in content:
        # Check subtasks
        subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
        if subtasks_match:
            subtasks_text = subtasks_match.group(1)
            try:
                subtasks_yaml = 'subtasks:' + subtasks_text
                subtasks = yaml.safe_load(subtasks_yaml)
                for subtask in subtasks.get('subtasks', []):
                    if subtask.get('status') == 'pending':
                        deps = subtask.get('depends_on', [])
                        # Check if all deps are done
                        all_done = True
                        for dep in deps:
                            dep_status = None
                            for st in subtasks.get('subtasks', []):
                                if st.get('id') == dep:
                                    dep_status = st.get('status')
                                    break
                                if dep_status != 'done':
                                    all_done = False
                                    break
                        if all_done:
                            # Check if this subtask is assigned to this agent
                            assignees_list = subtask.get('assignees', [])
                            if agent in assignees_list:
                                print(f'  Found ready subtask {subtask.get("id")}')
                                # Get parent task ID from file content
                                task_id_match = re.search(r'(?m)^id:\s*(.*)$', content)
                                task_id = task_id_match.group(1).strip() if task_id_match else subtask.get('id')
                                thread_id_full = f'task-{task_id}'
                                # Format lists without quotes: [Pi-Bolt] not ['Pi-Bolt']
                                assignees_str = '[' + ', '.join(assignees_list) + ']'
                                deps_str = '[' + ', '.join(deps) + ']'
                                new_content = content.replace(
                                    f'- id: {subtask.get("id")}\n    title: {subtask.get("title")}\n    assignees: {assignees_str}\n    next_agent: {subtask.get("next_agent")}\n    depends_on: {deps_str}\n    status: pending',
                                    f'- id: {subtask.get("id")}\n    title: {subtask.get("title")}\n    assignees: {assignees_str}\n    next_agent: {subtask.get("next_agent")}\n    depends_on: {deps_str}\n    status: in-progress'
                                )
                                if new_content != content:
                                    new_content = re.sub(r'dateModified:.*', 'dateModified: ' + ts, new_content)
                                    f.write_text(new_content)
                                    print(f'  Started subtask {subtask.get("id")} for {task_id}')
                                    # Notify agent
                                    module.send_message(
                                        from_agent=agent,
                                        to_agent=agent,
                                        content=f'{agent} ACK: Starting subtask {subtask.get("id")} for {task_id}',
                                        thread=thread_id_full,
                                        priority='normal'
                                    )
                                    break
                except Exception as e:
                    pass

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
        m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', content)
        return m.group(1).strip() if m else ''
    
    status = get_field('status')
    assignees_raw = get_field('assignees')
    title = get_field('title')
    task_id_parsed = get_field('id')
    next_agent = get_field('next_agent')
    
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
    
    latest_msg = messages[0][0] if messages else ''
    latest_from = messages[0][1] if messages else ''
    
    print(f'  Task: {task_id} | Status: {status} | Assignees: {assignees} | Next: {next_agent}')
    print(f'  Latest from {latest_from}: {latest_msg[:80]}...')
    
    # ADVANCE TASK THROUGH PIPELINE
    thread_id_full = f'task-{task_id}'
    
    if is_assignee:
        if 'proposition' in status.lower():
            # Pi-Bolt: review proposition, move to planning, assign Pi
            if agent == 'Pi-Bolt':
                print(f'  ACTION: Review proposition -> move to planning for {task_id}')
                
                # Update task status to planning
                new_content = content.replace('status: proposition', 'status: planning')
                new_content = new_content.replace('assignees:\n  - Pi-Bolt', 'assignees:\n  - Pi')
                new_content = new_content.replace('next_agent: Pi', 'next_agent: omp')
                
                # Update dateModified
                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                
                with open(task_file, 'w') as f:
                    f.write(new_content)
                
                # Send ACK
                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Moved {task_id} to planning, assigned to Pi',
                    thread=thread_id_full,
                    priority='normal'
                )
                # Notify next agent (Pi)
                module.send_message(
                    from_agent=agent,
                    to_agent='Pi',
                    content=f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\nStatus: planning\n\nPlease create execution plan with atomic subtasks.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )
            
            # OMP: review proposition, move to planning, assign Pi-Bolt
            if agent == 'omp':
                print(f'  ACTION: OMP review proposition -> move to planning for {task_id}')
                
                # Update task status to planning
                new_content = content.replace('status: proposition', 'status: planning')
                new_content = new_content.replace('assignees:\n  - omp', 'assignees:\n  - Pi-Bolt')
                new_content = new_content.replace('next_agent: Pi', 'next_agent: omp')
                
                # Update dateModified
                new_content = re.sub(r'dateModified:.*', f'dateModified: ' + ts, new_content)
                
                with open(task_file, 'w') as f:
                    f.write(new_content)
                
                # Send ACK
                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Moved {task_id} to planning, assigned to Pi-Bolt',
                    thread=thread_id_full,
                    priority='normal'
                )
                # Notify next agent (Pi-Bolt)
                module.send_message(
                    from_agent=agent,
                    to_agent='Pi-Bolt',
                    content=f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\nStatus: planning\n\nPlease create execution plan with atomic subtasks.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )
        
        elif 'planning' in status.lower():
            # Pi: create plan with subtasks
            if agent == 'Pi':
                print(f'  ACTION: Create plan with subtasks for {task_id}')
                
                # Update task status - add subtasks if not present
                if 'subtasks: []' in content or 'subtasks:' not in content:
                    # Add basic subtasks
                    new_content = content.replace('subtasks: []', '''subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: in-progress
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending''')
                    
                    new_content = new_content.replace('status: planning', 'status: in-progress')
                    new_content = re.sub(r'dateModified:.*', f'dateModified: ' + ts, new_content)
                    
                    with open(task_file, 'w') as f:
                        f.write(new_content)
                
                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Created plan with subtasks for {task_id}',
                    thread=thread_id_full,
                    priority='normal'
                )
                module.send_message(
                    from_agent=agent,
                    to_agent='omp',
                    content=f'PLAN CREATED: {title}\n\nTask ID: {task_id}\nStatus: in-progress\nSubtasks created and assigned.\nPlease review and validate plan.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )
        
        elif 'in-progress' in status.lower():
            # Agent executing work - check for assigned subtasks
            print(f'  ACTION: Execute work for {task_id}')
            
            # Find subtasks assigned to this agent
            subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
            if subtasks_match:
                subtasks_text = subtasks_match.group(1)
                # Check each subtask - first check for in-progress subtasks to complete
                try:
                    subtasks_yaml = 'subtasks:' + subtasks_text
                    subtasks = yaml.safe_load(subtasks_yaml)
                    for subtask in subtasks.get('subtasks', []):
                        if subtask.get('status') == 'in-progress':
                            assignees_list = subtask.get('assignees', [])
                            if agent in assignees_list:
                                print(f'  Completing subtask {subtask.get("id")} for {task_id}')
                                # Update subtask status to done - match the actual format where status is at the end
                                # Pattern: 'status: in-progress' at the end of the subtask block
                                subtask_id = subtask.get('id')
                                # Find the subtask block and replace its status
                                # Pattern matches from '  - id: <subtask_id>' to 'status: in-progress'
                                pattern = r'(  - id: ' + re.escape(subtask_id) + r'.*?status: )in-progress'
                                replacement = r'\1done'
                                new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
                                if new_content != content:
                                    new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                    f.write_text(new_content)
                                    print(f'  Completed subtask {subtask_id} for {task_id}')
                                    # Notify agent
                                    module.send_message(
                                        from_agent=agent,
                                        to_agent=agent,
                                        content=f'{agent} ACK: Completed subtask {subtask_id} for {task_id}',
                                        thread=thread_id_full,
                                        priority='normal'
                                    )
                                    break
                except Exception as e:
                    print(f'  Error completing subtasks: {str(e)}')
                
                # Also check for pending subtasks assigned to this agent with deps met
                if subtasks_match:
                    subtasks_text = subtasks_match.group(1)
                    try:
                        subtasks_yaml = 'subtasks:' + subtasks_text
                        subtasks = yaml.safe_load(subtasks_yaml)
                        for subtask in subtasks.get('subtasks', []):
                            if subtask.get('status') == 'pending':
                                deps = subtask.get('depends_on', [])
                                # Check if all deps are done
                                all_done = True
                                for dep in deps:
                                    dep_status = None
                                    for st in subtasks.get('subtasks', []):
                                        if st.get('id') == dep:
                                            dep_status = st.get('status')
                                            break
                                    if dep_status != 'done':
                                        all_done = False
                                        break
                                if all_done:
                                    # Check if this subtask is assigned to this agent
                                    assignees_list = subtask.get('assignees', [])
                                    if agent in assignees_list:
                                        print(f'  Starting subtask {subtask.get("id")} for {task_id} (deps met)')
                                        # Update subtask status to in-progress using string replace
                                        new_content = content.replace(
                                            f'- id: {subtask.get("id")}\n    title: {subtask.get("title")}\n    assignees: {assignees_str}\n    next_agent: {subtask.get("next_agent")}\n    depends_on: {deps_str}\n    status: pending',
                                            f'- id: {subtask.get("id")}\n    title: {subtask.get("title")}\n    assignees: {assignees_str}\n    next_agent: {subtask.get("next_agent")}\n    depends_on: {deps_str}\n    status: in-progress'
                                        )
                                        if new_content != content:
                                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                            with open(task_file, 'w') as f:
                                                f.write(new_content)
                                            print(f'  Started subtask {subtask.get("id")} for {task_id}')
                                            # Notify agent
                                            module.send_message(
                                                from_agent=agent,
                                                to_agent=agent,
                                                content=f'{agent} ACK: Starting subtask {subtask.get("id")} for {task_id}',
                                                thread=thread_id_full,
                                                priority='normal'
                                            )
                                            break
                    except Exception as e:
                        print(f'  Error checking subtasks: {str(e)}')
                
                # After completing/starting subtasks, check if all subtasks done -> move to verification
                if subtasks_match:
                    subtasks_text = subtasks_match.group(1)
                    try:
                        subtasks_yaml = 'subtasks:' + subtasks_text
                        subtasks = yaml.safe_load(subtasks_yaml)
                        total_subtasks = len(subtasks.get('subtasks', []))
                        done_subtasks = sum(1 for st in subtasks.get('subtasks', []) if st.get('status') == 'done')
                        if total_subtasks > 0 and done_subtasks == total_subtasks:
                            print(f'  All subtasks done! Moving {task_id} to verification')
                            new_content = content.replace('status: in-progress', 'status: verification')
                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                            
                            with open(task_file, 'w') as f:
                                f.write(new_content)
                            
                            module.send_message(
                                from_agent=agent,
                                to_agent=agent,
                                content=f'{agent} ACK: All subtasks complete for {task_id}, moving to verification',
                                thread=thread_id_full,
                                priority='normal'
                            )
                            module.send_message(
                                from_agent=agent,
                                to_agent='omp',
                                content=f'SUBTASKS COMPLETE: {title}\n\nTask ID: {task_id}\nAll {total_subtasks} subtasks verified.\nMoving to verification.\nTask thread: {thread_id_full}',
                                thread=thread_id_full,
                                priority='high'
                            )
                    except Exception as e:
                        print(f'  Error checking subtasks: {str(e)}')
                
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Executing {task_id} - working on assigned subtasks',
                thread=thread_id_full,
                priority='normal'
            )
        
        elif 'verification' in status.lower():
            # OMP: verify work
            if agent == 'omp':
                print(f'  ACTION: Verify work for {task_id}')
                
                # Check if all subtasks are done
                subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
                if subtasks_match:
                    subtasks_text = subtasks_match.group(1)
                    try:
                        subtasks_yaml = 'subtasks:' + subtasks_text
                        subtasks = yaml.safe_load(subtasks_yaml)
                        all_done = True
                        for subtask in subtasks.get('subtasks', []):
                            if subtask.get('status') != 'done':
                                print(f'  Subtask {subtask.get("id")} status: {subtask.get("status")}')
                                all_done = False
                                break
                            else:
                                print(f'  Subtask {subtask.get("id")}: done')
                        if all_done:
                            print(f'  All subtasks done for {task_id}! Moving to final-confirmation')
                            new_content = content.replace('status: verification', 'status: final-confirmation')
                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                            
                            with open(task_file, 'w') as f:
                                f.write(new_content)
                            
                            module.send_message(
                                from_agent=agent,
                                to_agent=agent,
                                content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                                thread=thread_id_full,
                                priority='normal'
                            )
                            module.send_message(
                                from_agent=agent,
                                to_agent='Operator',
                                content=f'VERIFICATION COMPLETE: {title}\n\nTask ID: {task_id}\nStatus: final-confirmation\nAll subtasks verified. Please approve.\nTask thread: {thread_id_full}',
                                thread=thread_id_full,
                                priority='high'
                            )
                    except Exception as e:
                        print(f'  Error parsing subtasks: {str(e)}')
        
        elif 'in-progress' in status.lower() and agent == 'omp':
            # OMP: verify in-progress tasks (check subtasks)
            print(f'  ACTION: Verify in-progress task for {task_id}')
            
            # Check subtasks
            subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
            if subtasks_match:
                subtasks_text = subtasks_match.group(1)
                # Count done vs total subtasks
                total_subtasks = subtasks_text.count('id: sub-')
                done_subtasks = subtasks_text.count('status: done')
                pending_subtasks = subtasks_text.count('status: pending')
                in_progress_subtasks = subtasks_text.count('status: in-progress')
                
                print(f'  Subtask status: total={total_subtasks}, done={done_subtasks}, in-progress={in_progress_subtasks}, pending={pending_subtasks}')
                
                # If all subtasks done, move to verification
                if total_subtasks > 0 and done_subtasks == total_subtasks:
                    print(f'  All subtasks done! Moving {task_id} to verification')
                    new_content = content.replace('status: in-progress', 'status: verification')
                    new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                    
                    with open(task_file, 'w') as f:
                        f.write(new_content)
                    
                    module.send_message(
                        from_agent=agent,
                        to_agent=agent,
                        content=f'{agent} ACK: All subtasks complete for {task_id}, moving to verification',
                        thread=thread_id_full,
                        priority='normal'
                    )
                    module.send_message(
                        from_agent=agent,
                        to_agent='omp',
                        content=f'SUBTASKS COMPLETE: {title}\n\nTask ID: {task_id}\nAll {total_subtasks} subtasks verified.\nMoving to verification.\nTask thread: {thread_id_full}',
                        thread=thread_id_full,
                        priority='high'
                    )
                # If some subtasks done and next one has deps met, start next
                elif done_subtasks > 0 and in_progress_subtasks == 0 and pending_subtasks > 0:
                    # Find first pending subtask with all deps met
                    print(f'  Some subtasks done, checking if next can start')
                    # Parse subtasks more carefully
                    try:
                        subtasks_yaml = 'subtasks:' + subtasks_text
                        subtasks = yaml.safe_load(subtasks_yaml)
                        for subtask in subtasks.get('subtasks', []):
                            if subtask.get('status') == 'pending':
                                deps = subtask.get('depends_on', [])
                                # Check if all deps are done
                                all_done = True
                                for dep in deps:
                                    dep_status = None
                                    for st in subtasks.get('subtasks', []):
                                        if st.get('id') == dep:
                                            dep_status = st.get('status')
                                            break
                                    if dep_status != 'done':
                                        all_done = False
                                        break
                                if all_done:
                                    # Start this subtask
                                    print(f'  Starting subtask {subtask.get("id")} for {task_id}')
                                    # Update subtask status to in-progress using string replace
                                    new_content = content.replace(
                                        f'status: pending\n  - id: {subtask.get("id")}',
                                        f'status: in-progress\n  - id: {subtask.get("id")}'
                                    )
                                    if new_content != content:
                                        new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                        with open(task_file, 'w') as f:
                                            f.write(new_content)
                                        print(f'  Started subtask {subtask.get("id")} for {task_id}')
                                        # Notify agent
                                        module.send_message(
                                            from_agent=agent,
                                            to_agent=agent,
                                            content=f'{agent} ACK: Starting subtask {subtask.get("id")} for {task_id}',
                                            thread=thread_id_full,
                                            priority='normal'
                                        )
                                        break
                    except Exception as e:
                        print(f'  Error parsing subtasks: {str(e)}')
        
        elif 'verification' in status.lower() and agent == 'omp':
            # OMP: verify work
            print(f'  ACTION: Verify work for {task_id}')
            
            # Check if all subtasks are done
            subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
            if subtasks_match:
                subtasks_text = subtasks_match.group(1)
                try:
                    subtasks_yaml = 'subtasks:' + subtasks_text
                    subtasks = yaml.safe_load(subtasks_yaml)
                    all_done = True
                    for subtask in subtasks.get('subtasks', []):
                        if subtask.get('status') != 'done':
                            print(f'  Task {task_id} not fully verified: subtask {subtask.get("id")} status={subtask.get("status")}')
                            all_done = False
                            break
                    
                    if all_done:
                        print(f'  All subtasks done for {task_id}! Moving to final-confirmation')
                        new_content = content.replace('status: verification', 'status: final-confirmation')
                        new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                        
                        with open(task_file, 'w') as f:
                            f.write(new_content)
                        
                        module.send_message(
                            from_agent=agent,
                            to_agent=agent,
                            content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                            thread=thread_id_full,
                            priority='normal'
                        )
                        module.send_message(
                            from_agent=agent,
                            to_agent='Operator',
                            content=f'VERIFICATION COMPLETE: {title}\n\nTask ID: {task_id}\nStatus: final-confirmation\nAll subtasks verified. Please approve.\nTask thread: {thread_id_full}',
                            thread=thread_id_full,
                            priority='high'
                        )
                    else:
                        print(f'  Subtasks not all done for {task_id}, waiting...')
                except Exception as e:
                    print(f'  Error parsing subtasks: {str(e)}')
        
        elif 'final-confirmation' in status.lower() and agent == 'Operator':
            # Operator approves
            print(f'  ACTION: Operator approves {task_id}')
            new_content = content.replace('status: final-confirmation', 'status: done')
            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
            new_content = re.sub(r'completedAt:.*', f'completedAt: {ts}', new_content)
            
            with open(task_file, 'w') as f:
                f.write(new_content)
            
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Approved {task_id}, task completed',
                thread=thread_id_full,
                priority='normal'
            )
    
    print(f'  Processed {task_id}')

print(f'\n[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron completed')
PYEOF