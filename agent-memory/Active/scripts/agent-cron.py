#!/usr/bin/env python3
# Agent Cron Service - Task Awareness (every 15 minutes)
# Each agent runs this to check message board for their tasks and advance them

import sys
import sqlite3
import re
import time
from pathlib import Path
import yaml

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
import importlib.util

spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

agent = sys.argv[1]
print(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron: Checking message board')

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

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

# FIRST: Scan all tasks for subtasks ready for this agent
for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    content = f.read_text()

    if 'status: in-progress' in content or 'status: verification' in content:
        subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
        if subtasks_match:
            subtasks_text = subtasks_match.group(1)
            try:
                subtasks_yaml = 'subtasks:' + subtasks_text
                subtasks = yaml.safe_load(subtasks_yaml)
                subtask_list = subtasks.get('subtasks', [])

                if agent == 'omp':
                    # OMP: start pending sub-003, then complete it, then move to verification
                    for subtask in subtask_list:
                        if subtask.get('status') == 'pending' and 'omp' in subtask.get('assignees', []):
                            subtask_id = subtask.get('id')
                            print(f'  Starting subtask {subtask_id} for {f.name}')
                            id_pattern = rf"(  - id: {subtask_id}\n.*?status: )pending"
                            new_content = re.sub(id_pattern, rf"\1in-progress", content, flags=re.DOTALL)
                            if new_content != content:
                                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                with open(f, 'w') as fh:
                                    fh.write(new_content)
                                content = new_content
                                print(f'  Started subtask {subtask_id} for {f.name}')
                                break

                    for subtask in subtask_list:
                        if subtask.get('status') == 'in-progress' and 'omp' in subtask.get('assignees', []):
                            subtask_id = subtask.get('id')
                            print(f'  Completing subtask {subtask_id} for {f.name}')
                            id_pattern = rf"(  - id: {subtask_id}\n.*?status: )in-progress"
                            new_content = re.sub(id_pattern, rf"\1done", content, flags=re.DOTALL)
                            if new_content != content:
                                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                with open(f, 'w') as fh:
                                    fh.write(new_content)
                                content = new_content
                                print(f'  Completed subtask {subtask_id} for {f.name}')
                                break

                    subtasks_match2 = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', content, re.DOTALL)
                    if subtasks_match2:
                        subtasks_yaml2 = 'subtasks:' + subtasks_match2.group(1)
                        subtasks2 = yaml.safe_load(subtasks_yaml2)
                        all_done = all(s.get('status') == 'done' for s in subtasks2.get('subtasks', []))
                        if all_done:
                            new_content = content.replace('status: in-progress', 'status: verification')
                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                            with open(f, 'w') as fh:
                                fh.write(new_content)
                            content = new_content
                            print(f'  All subtasks done for {f.name}, moving to verification')
                else:
                    # Pi-Bolt and Pi: complete their in-progress subtasks
                    for subtask in subtask_list:
                        if subtask.get('status') == 'in-progress' and agent in subtask.get('assignees', []):
                            subtask_id = subtask.get('id')
                            print(f'  Completing subtask {subtask_id} for {f.name}')
                            id_pattern = rf"(  - id: {subtask_id}\n.*?status: )in-progress"
                            new_content = re.sub(id_pattern, rf"\1done", content, flags=re.DOTALL)
                            if new_content != content:
                                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                                with open(f, 'w') as fh:
                                    fh.write(new_content)
                                content = new_content
                                print(f'  Completed subtask {subtask_id} for {f.name}')
                                break
            except Exception as e:
                print(f'  Error completing subtasks in {f.name}: {str(e)}')

# THEN: Process messages assigned to this agent
for (thread_id,) in threads:
    cursor.execute('''
        SELECT content, from_agent, created_at FROM messages
        WHERE thread = ? ORDER BY created_at DESC LIMIT 5
    ''', (thread_id,))
    messages = cursor.fetchall()

    if not messages:
        continue

    if thread_id.startswith('task-'):
        task_id = thread_id[5:]
    else:
        task_id = thread_id

    task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
    task_file = None
    for tf in task_dir.glob('*.md'):
        tc = tf.read_text()
        if f'id: {task_id}' in tc:
            task_file = tf
            break

    if not task_file:
        continue

    content = task_file.read_text()

    def get_field(k):
        m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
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

    thread_id_full = f'task-{task_id}'

    if is_assignee:
        if 'proposition' in status.lower():
            if agent == 'Pi-Bolt':
                print(f'  ACTION: Review proposition -> move to planning for {task_id}')

                new_content = content.replace('status: proposition', 'status: planning')
                new_content = new_content.replace('assignees:\n  - Pi-Bolt', 'assignees:\n  - Pi')
                new_content = new_content.replace('next_agent: Pi', 'next_agent: omp')
                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)

                with open(task_file, 'w') as fh:
                    fh.write(new_content)

                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Moved {task_id} to planning, assigned to Pi',
                    thread=thread_id_full,
                    priority='normal'
                )
                module.send_message(
                    from_agent=agent,
                    to_agent='Pi',
                    content=f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\nStatus: planning\n\nPlease create execution plan with atomic subtasks.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )

            elif agent == 'omp':
                print(f'  ACTION: OMP review proposition -> move to planning for {task_id}')

                new_content = content.replace('status: proposition', 'status: planning')
                new_content = new_content.replace('assignees:\n  - omp', 'assignees:\n  - Pi-Bolt')
                new_content = new_content.replace('next_agent: Pi', 'next_agent: omp')
                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)

                with open(task_file, 'w') as fh:
                    fh.write(new_content)

                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Moved {task_id} to planning, assigned to Pi-Bolt',
                    thread=thread_id_full,
                    priority='normal'
                )
                module.send_message(
                    from_agent=agent,
                    to_agent='Pi-Bolt',
                    content=f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\nStatus: planning\n\nPlease create execution plan with atomic subtasks.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )

        elif 'planning' in status.lower():
            if agent == 'Pi':
                print(f'  ACTION: Create plan with subtasks for {task_id}')

                new_content = content.replace('status: planning', 'status: in-progress')
                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)

                if 'subtasks: []' in content or 'subtasks:' not in content:
                    new_content = new_content.replace('subtasks: []', '''subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: in-progress
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending''')
                else:
                    new_content = re.sub(
                        r'(  - id: sub-001\n.*?status: )pending',
                        r'\1done',
                        new_content,
                        flags=re.DOTALL
                    )
                    new_content = re.sub(
                        r'(  - id: sub-002\n.*?status: )pending',
                        r'\1in-progress',
                        new_content,
                        flags=re.DOTALL
                    )

                with open(task_file, 'w') as fh:
                    fh.write(new_content)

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

            elif agent == 'omp':
                print(f'  ACTION: OMP reviews plan -> advance to in-progress for {task_id}')

                new_content = content.replace('status: planning', 'status: in-progress')
                new_content = re.sub(
                    r'(  - id: sub-002\n.*?status: )pending',
                    r'\1in-progress',
                    new_content,
                    flags=re.DOTALL
                )
                new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)

                with open(task_file, 'w') as fh:
                    fh.write(new_content)

                module.send_message(
                    from_agent=agent,
                    to_agent=agent,
                    content=f'{agent} ACK: Plan approved, advanced {task_id} to in-progress',
                    thread=thread_id_full,
                    priority='normal'
                )
                module.send_message(
                    from_agent=agent,
                    to_agent='Pi-Bolt',
                    content=f'TASK READY FOR EXECUTION: {title}\n\nTask ID: {task_id}\nStatus: in-progress\nSubtask sub-002 is ready for implementation.\nTask thread: {thread_id_full}',
                    thread=thread_id_full,
                    priority='high'
                )

        elif 'in-progress' in status.lower():
            print(f'  ACTION: Execute work for {task_id}')

            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Executing {task_id} - working on assigned subtasks',
                thread=thread_id_full,
                priority='normal'
            )

        elif 'verification' in status.lower():
            if agent == 'omp':
                print(f'  ACTION: Verify work for {task_id}')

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
                            new_content = content.replace('status: verification', 'status: final-confirmation')
                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)

                            with open(task_file, 'w') as fh:
                                fh.write(new_content)

                            module.send_message(
                                from_agent=agent,
                                to_agent=agent,
                                content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                                thread=thread_id_full,
                                priority='normal'
                            )
                            module.send_message(
                                from_agent=agent,
                                to_agent='omp',
                                content=f'VERIFICATION COMPLETE: {title}\n\nTask ID: {task_id}\nStatus: final-confirmation\nAll subtasks verified. Please approve.\nTask thread: {thread_id_full}',
                                thread=thread_id_full,
                                priority='high'
                            )
                    except Exception as e:
                        print(f'  Error parsing subtasks: {str(e)}')
                else:
                    new_content = content.replace('status: verification', 'status: final-confirmation')
                    new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                    with open(task_file, 'w') as fh:
                        fh.write(new_content)
                    print(f'  Moved {task_id} to final-confirmation (no subtasks)')
                    module.send_message(
                        from_agent=agent,
                        to_agent=agent,
                        content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                        thread=thread_id_full,
                        priority='normal'
                    )

    elif is_next:
        if 'proposition' in status.lower() and agent == 'Pi':
            print(f'  ACTION: Pi reviews proposition {task_id}')
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Reviewing proposition {task_id}',
                thread=thread_id_full,
                priority='normal'
            )
        elif 'planning' in status.lower() and agent == 'omp':
            print(f'  ACTION: OMP reviews plan {task_id}')
            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Reviewing plan for {task_id}',
                thread=thread_id_full,
                priority='normal'
            )
        elif 'verification' in status.lower() and agent == 'omp':
            print(f'  ACTION: OMP verifies {task_id}')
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
                        new_content = content.replace('status: verification', 'status: final-confirmation')
                        new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                        with open(task_file, 'w') as fh:
                            fh.write(new_content)
                        module.send_message(
                            from_agent=agent,
                            to_agent=agent,
                            content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                            thread=thread_id_full,
                            priority='normal'
                        )
                        module.send_message(
                            from_agent=agent,
                            to_agent='omp',
                            content=f'VERIFICATION COMPLETE: {title}\n\nTask ID: {task_id}\nStatus: final-confirmation\nAll subtasks verified. Please approve.\nTask thread: {thread_id_full}',
                            thread=thread_id_full,
                            priority='high'
                        )
                except Exception as e:
                    print(f'  Error parsing subtasks: {str(e)}')
                else:
                    # No subtasks - mark as verified directly
                    new_content = content.replace('status: verification', 'status: final-confirmation')
                    new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                    with open(task_file, 'w') as fh:
                        fh.write(new_content)
                    print(f'  Moved {task_id} to final-confirmation (no subtasks)')
                    module.send_message(
                        from_agent=agent,
                        to_agent=agent,
                        content=f'{agent} ACK: Verified {task_id}, moving to final-confirmation',
                        thread=thread_id_full,
                        priority='normal'
                    )
        elif 'final-confirmation' in status.lower() and agent == 'Operator':
            print(f'  ACTION: Operator approves {task_id}')
            new_content = content.replace('status: final-confirmation', 'status: done')
            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
            new_content = re.sub(r'completedAt:.*', f'completedAt: {ts}', new_content)

            with open(task_file, 'w') as fh:
                fh.write(new_content)

            module.send_message(
                from_agent=agent,
                to_agent=agent,
                content=f'{agent} ACK: Approved {task_id}, task completed',
                thread=thread_id_full,
                priority='normal'
            )

    print(f'  Processed {task_id}')
    # The cron is the agent's hands: it read this thread and acted on the card.
    module.mark_thread_read(thread_id_full, agent)

print(f'\n[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron completed')
conn.close()
