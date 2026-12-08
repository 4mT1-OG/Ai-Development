#!/usr/bin/env bash
# Pi-Bolt Kanban Scanner - Continuous Task Processing
# Scans agent-memory/Active/ for proposals and TaskNotes/Tasks/ for actionable tasks
# Ensures Pi-Bolt never idles when tasks are available

set -euo pipefail
cd /home/amti/AiResearch

python3 << 'PYEOF'
import sys
import importlib.util
import re
from pathlib import Path
import time
import sqlite3
from io import StringIO

sys.path.insert(0, '/home/amti/AiResearch/scripts')
spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner started")

# Connect to DB
conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# 1. SCAN agent-memory/Active/proposals/ FOR NEW PROPOSALS
proposals_dir = Path('/home/amti/AiResearch/agent-memory/Active/proposals')
proposals_dir.mkdir(parents=True, exist_ok=True)

for prop_file in sorted(proposals_dir.glob('*.md')):
    content = prop_file.read_text()
    def get_field(k):
        m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', content)
        return m.group(1).strip() if m else ''
    
    task_id = get_field('id') or prop_file.stem
    title = get_field('title') or prop_file.stem
    project_raw = get_field('projects')
    
    # Parse projects field - must have at least one project
    projects = []
    if project_raw:
        for line in project_raw.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                projects.append(line[2:].strip())
    
    # VALIDATE: Proposal must link to a project (source of truth for aim)
    if not projects:
        print(f"  REJECTED: {task_id} - no projects field. Proposal must link to a project.")
        # Archive rejected proposal
        archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals/rejected')
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_file = archive_dir / prop_file.name
        prop_file.rename(archive_file)
        print(f"  Archived rejected proposal: {archive_file}")
        continue
    
    # Check if already ingested
    thread_id = f'task-{task_id}'
    cursor.execute('SELECT COUNT(*) FROM messages WHERE thread = ?', (thread_id,))
    if cursor.fetchone()[0] > 0:
        print(f"  Already ingested: {task_id}")
        # Archive the proposal file since it's already been processed
        archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals')
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_file = archive_dir / prop_file.name
        prop_file.rename(archive_file)
        print(f"  Archived proposal: {archive_file}")
        continue
    
    # Create Kanban task card in TaskNotes/Tasks/
    task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
    task_dir.mkdir(parents=True, exist_ok=True)
    task_file = task_dir / f'{title}.md'
    
    if not task_file.exists():
        # Format projects for YAML
        projects_yaml = "\n".join([f"  - {p}" for p in projects])
        task_content = f"""---
id: {task_id}
title: {title}
status: proposition
priority: high
projects:
{projects_yaml}
assignees:
  - Pi-Bolt
next_agent: Pi
tags:
  - task
  - proposition
dateCreated: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
dateModified: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
subtasks: []
---

{content}
"""
        task_file.write_text(task_content)
        print(f"Created task card: {task_file}")
    
    # Create message thread
    msg_id = module.send_message(
        from_agent='omp',
        to_agent='Pi-Bolt',
        content=f'NEW PROPOSITION ASSIGNED: {title}\n\nTask ID: {task_id}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with Pi if needed\n3. Move task to "planning" status\n4. Coordinate with Pi for implementation if needed\n\nTask thread: task-{task_id}',
        thread=thread_id,
        priority='high'
    )
    print(f'Ingested proposal: {task_id} -> notified Pi-Bolt: {msg_id}')
    
    # Archive the proposal after successful ingestion
    archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals')
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_file = archive_dir / prop_file.name
    prop_file.rename(archive_file)
    print(f"  Archived proposal: {archive_file}")
# 2. SCAN TaskNotes/Tasks/ FOR ACTIONABLE TASKS AND UPDATE ASSIGNEES
actionable = []
for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    s = f.read_text()
    
    # Extract frontmatter properly - only modify frontmatter
    fm_match = re.match(r'^---\n(.*?)\n---', s, re.DOTALL)
    if not fm_match:
        continue
    fm_content = fm_match.group(1)
    body = s[fm_match.end():]  # Everything after ---
    
    # Parse frontmatter with ruamel.yaml
    from ruamel.yaml import YAML
    from io import StringIO
    
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.default_flow_style = False
    yaml.indent(mapping=2, sequence=4, offset=2)
    
    try:
        fm = YAML().load(fm_content)
    except Exception as e:
        print(f"  Failed to parse frontmatter for {f.name}: {e}")
        continue
    
    status = fm.get('status', '')
    assignees = fm.get('assignees', [])
    title = fm.get('title', '')
    task_id = fm.get('id', '')
    
    # Ensure assignees is a list
    if not isinstance(assignees, list):
        assignees = []
    
    # Auto-assign unassigned tasks
    if status in {'proposition', 'planning', 'in-progress', 'verification'} and not assignees:
        # Determine appropriate assignee based on task type
        new_assignee = 'Pi-Bolt'  # Default
        title = fm.get('title', '')
        if 'Pi' in title or 'pi' in title.lower() or 'research' in title.lower() or 'plan' in title.lower():
            new_assignee = 'Pi'
        elif 'cron' in title.lower() or 'queue' in title.lower() or 'watch' in title.lower():
            new_assignee = 'Pi-Bolt'
        elif 'omp' in title.lower() or 'handover' in title.lower():
            new_assignee = 'omp'
        
        # Update frontmatter using ruamel.yaml (preserves formatting)
        fm['assignees'] = [new_assignee]
        
        # Dump frontmatter back to string
        stream = StringIO()
        yaml = YAML()
        yaml.preserve_quotes = True
        yaml.default_flow_style = False
        yaml.indent(mapping=2, sequence=4, offset=2)
        yaml.dump(fm, stream)
        new_fm = stream.getvalue()
        
        # Reconstruct the full file
        s = f"---\n{new_fm}---{s[fm_match.end():]}"
        f.write_text(s)
        assignees = [new_assignee]
        print(f"  Auto-assigned {task_id} to {new_assignee}")
    
    # Re-parse assignees after potential update
    fm = YAML().load(fm_content)
    assignees = fm.get('assignees', [])
    if not isinstance(assignees, list):
        assignees = []
    
    status = fm.get('status', '')
    title = fm.get('title', '')
    task_id = fm.get('id', '')
    
    if status in {'proposition', 'planning', 'in-progress', 'verification'}:
        actionable.append({
            'file': f.name,
            'title': title,
            'status': status,
            'assignees': assignees,
            'task_id': task_id
        })

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Found {len(actionable)} actionable tasks:")

for task in actionable:
    print(f"  {task['task_id']} | {task['title']} | {task['status']} | {task['assignees']}")

# 3. PROCESS EACH ACTIONABLE TASK
for task in actionable:
    assignees = task.get('assignees', [])
    is_pibolt_task = 'Pi-Bolt' in assignees
    is_pi_task = 'Pi' in assignees
    is_omp_task = 'omp' in assignees or 'OMP' in assignees
    
    # Only Pi-Bolt processes tasks assigned to it
    if not is_pibolt_task:
        continue
    
    print(f"Processing: {task['title']} ({task['task_id']})")
    
    thread_id = f'task-{task["task_id"]}'
    
    # Check recent messages to avoid spam
    cursor.execute('''
        SELECT COUNT(*) FROM messages 
        WHERE thread = ? AND from_agent = 'omp' AND to_agent = 'Pi-Bolt'
        AND created_at > datetime('now', '-1 hour')
    ''', (thread_id,))
    recent_count = cursor.fetchone()[0]
    
    if recent_count > 0:
        print(f"  Skipping - already sent {recent_count} message(s) in last hour")
        continue
    
    if task['status'] == 'proposition':
        print(f"Processing proposition: {task['title']} ({task['task_id']})")
        
        # Notify Pi-Bolt to review and move to planning
        msg_id = module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'NEW PROPOSITION ASSIGNED: {task["title"]}\n\nTask ID: {task["task_id"]}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with Pi if needed\n3. Move task to "planning" status\n4. Coordinate with Pi for implementation if needed\n\nTask thread: task-{task["task_id"]}',
            thread=thread_id,
            priority='high'
        )
        print(f'Notified Pi-Bolt of new proposition: {msg_id}')
    
    elif task['status'] == 'planning':
        print(f"Task in planning: {task['title']} - waiting for Pi plan")
    
    elif task['status'] == 'in-progress':
        print(f"Task in progress: {task['title']} - Pi-Bolt should execute")
    
    elif task['status'] == 'verification':
        print(f"Task in verification: {task['title']} - waiting for OMP verification")

# 4. HANDLE COMPLETED TASKS - NOTIFY ORCHESTRATOR
for task in actionable:
    if task['status'] == 'done':
        print(f"Task completed: {task['title']}")
        thread_id = f'task-{task["task_id"]}'
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE thread = ? AND from_agent = 'system' AND to_agent = 'omp'
            AND created_at > datetime('now', '-1 hour')
        ''', (thread_id,))
        recent_count = cursor.fetchone()[0]
        
        if recent_count == 0:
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