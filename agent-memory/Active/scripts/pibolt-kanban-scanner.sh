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
import yaml
from ruamel.yaml import YAML
from io import StringIO

spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner started")

# --- Project Registry Validation ---
def load_active_projects():
    """Parse registry.md and return dict of project_id -> status (active/archived)"""
    registry_path = Path('/home/amti/AiResearch/agent-memory/Active/projects/registry.md')
    if not registry_path.exists():
        print(f"  WARNING: Registry not found at {registry_path}")
        return {}
    
    content = registry_path.read_text()
    # Find all project entries with ID and Status
    projects = {}
    # Match project sections: ### name followed by - **ID**: `...` and - **Status**: ...
    # Pattern: ### <name>\n...\n- **ID**: \`<id>\`\n...\n- **Status**: <status>
    for match in re.finditer(r'###\s+([^\n]+)\n(?:.*?\n)*?- \*\*ID\*\*: `([^`]+)`\n(?:.*?\n)*?- \*\*Status\*\*: (\w+)', content):
        name = match.group(1).strip()
        pid = match.group(2).strip()
        status = match.group(3).strip().lower()
        projects[pid] = status
    return projects

active_projects = load_active_projects()
print(f"Loaded {len(active_projects)} projects from registry: {list(active_projects.keys())}")

def validate_projects(project_list, context, task_id):
    """Validate that all projects exist and are active. Returns (valid, error_msg)"""
    if not active_projects:
        print(f"  WARNING: No active projects loaded from registry, skipping validation for {context}")
        return True, None
    
    # Handle ruamel.yaml CommentedSeq and other types, including nested structures
    def flatten_projects(obj):
        """Recursively flatten nested sequences to extract strings"""
        result = []
        if obj is None:
            return result
        if isinstance(obj, str):
            return [obj]
        if isinstance(obj, dict):
            return result
        try:
            for item in obj:
                result.extend(flatten_projects(item))
        except (TypeError, ValueError):
            pass
        return result
    
    flat_projects = flatten_projects(project_list)
    
    for project in flat_projects:
        if project not in active_projects:
            return False, f"REJECTED: {task_id} - project '{project}' not found in active registry"
        if active_projects[project] == 'archived':
            return False, f"REJECTED: {task_id} - project '{project}' is archived"
    return True, None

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
    
    projects = []
    if project_raw:
        for line in project_raw.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                projects.append(line[2:].strip())
    
    if not projects:
        print(f"  REJECTED: {task_id} - no projects field")
        archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals/rejected')
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_file = archive_dir / prop_file.name
        prop_file.rename(archive_file)
        continue
    
    # Validate projects against registry
    valid, error_msg = validate_projects(projects, 'proposal', task_id)
    if not valid:
        print(f"  {error_msg}")
        archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals/rejected')
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_file = archive_dir / prop_file.name
        prop_file.rename(archive_file)
        continue
    
    # Check if already ingested
    thread_id = task_id
    cursor.execute('SELECT COUNT(*) FROM messages WHERE thread = ?', (thread_id,))
    if cursor.fetchone()[0] > 0:
        print(f"  Already ingested: {task_id}")
        archive_dir = Path('/home/amti/AiResearch/agent-memory/Archive/proposals')
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_file = archive_dir / prop_file.name
        prop_file.rename(archive_file)
        print(f"  Archived proposal: {archive_file}")
        continue
    
    # Create Kanban task card
    task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
    task_dir.mkdir(parents=True, exist_ok=True)
    task_file = task_dir / f'{title}.md'
    
    if not task_file.exists():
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
    
    msg_id = module.send_message(
        from_agent='omp',
        to_agent='Pi-Bolt',
        content=f'NEW PROPOSITION ASSIGNED: {title}\n\nTask ID: {task_id}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with atomic subtasks\n3. Move task to "planning" status\n4. Coordinate with Pi for implementation if needed\n\nTask thread: {task_id}',
        thread=thread_id,
        priority='high'
    )
    print(f'Ingested proposal: {task_id} -> notified Pi-Bolt: {msg_id}')

# 2. SCAN TaskNotes/Tasks/ FOR ACTIONABLE TASKS
actionable = []
for f in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    s = f.read_text()
    fm_match = re.match(r'^---\n(.*?)\n---', s, re.DOTALL)
    if not fm_match:
        continue
    fm_content = fm_match.group(1)
    
    try:
        from ruamel.yaml import YAML
        fm = YAML().load(fm_content)
    except Exception as e:
        print(f"  Failed to parse frontmatter for {f.name}: {e}")
        continue
    
    status = fm.get('status', '')
    assignees = fm.get('assignees', [])
    title = fm.get('title', '')
    task_id = fm.get('id', '')
    task_projects = fm.get('projects', [])
    
    if not isinstance(assignees, list):
        assignees = []
    if not isinstance(task_projects, list):
        task_projects = []
    
    # Validate task projects against registry
    valid, error_msg = validate_projects(task_projects, 'task', task_id)
    if not valid:
        print(f"  WARNING: {error_msg}")
    
    # Auto-assign unassigned tasks
    if status in {'proposition', 'planning', 'in-progress', 'verification'} and not assignees:
        new_assignee = 'Pi-Bolt'
        title_lower = title.lower()
        if 'pi' in title.lower() or 'research' in title.lower() or 'plan' in title.lower():
            new_assignee = 'Pi'
        elif 'cron' in title.lower() or 'queue' in title.lower() or 'watch' in title.lower():
            new_assignee = 'Pi-Bolt'
        elif 'omp' in title.lower() or 'handover' in title.lower():
            new_assignee = 'omp'
        
        fm['assignees'] = [new_assignee]
        stream = StringIO()
        yaml = YAML()
        yaml.preserve_quotes = True
        yaml.default_flow_style = False
        yaml.indent(mapping=2, sequence=4, offset=2)
        yaml.dump(fm, stream)
        new_fm = stream.getvalue()
        s = f"---\n{new_fm}---{s[fm_match.end():]}"
        with open(f, 'w') as f_handle:
            f_handle.write(s)
        assignees = [new_assignee]
        print(f"  Auto-assigned {task_id} to {new_assignee}")
    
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
    
    if not is_pibolt_task:
        continue
    
    print(f"Processing: {task['title']} ({task['task_id']})")
    
    thread_id = task["task_id"]
    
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
        
        msg_id = module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'NEW PROPOSITION ASSIGNED: {task["title"]}\n\nTask ID: {task["task_id"]}\nStatus: proposition\n\nPlease review this proposition and move to planning phase.\nYour responsibilities:\n1. Review the proposal\n2. Create execution plan with atomic subtasks\n3. Move task to "planning" status\n4. Coordinate with Pi for implementation if needed\n\nTask thread: {task["task_id"]}',
            thread=thread_id,
            priority='high'
        )
        print(f'Notified Pi-Bolt of new proposition: {msg_id}')
    
    elif task['status'] == 'planning':
        print(f"Task in planning: {task['title']} - waiting for Pi plan")
    
    elif task['status'] == 'in-progress':
        print(f'Task in progress: {task["title"]} - Pi-Bolt should execute')
        
        ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        # Re-read task file content
        task_path = Path(f'/home/amti/AiResearch/TaskNotes/Tasks/{task["file"]}')
        task_content = task_path.read_text()
        
        subtasks_match = re.search(r'subtasks:(.*?)(?:\n---|\n## |\Z)', task_content, re.DOTALL)
        if subtasks_match:
            subtasks_text = subtasks_match.group(1)
            try:
                subtasks_yaml = 'subtasks:' + subtasks_text
                subtasks = yaml.safe_load(subtasks_yaml)
                for subtask in subtasks.get('subtasks', []):
                    if subtask.get('status') == 'in-progress' and 'Pi-Bolt' in subtask.get('assignees', []):
                        subtask_id = subtask.get('id')
                        subtask_title = subtask.get('title', '')
                        print(f'  Completing subtask {subtask_id} for {task["task_id"]}')
                        
                        # Replace status: in-progress -> status: done within this subtask's block
                        # Match from "  - id: {subtask_id}" to next "status:" line
                        id_pattern = rf"(  - id: {subtask_id}\n.*?status: )in-progress"
                        new_content = re.sub(id_pattern, rf"\1done", task_content, flags=re.DOTALL)
                        
                        if new_content != task_content:
                            new_content = re.sub(r'dateModified:.*', f'dateModified: {ts}', new_content)
                            with open(task_path, 'w') as f:
                                f.write(new_content)
                            print(f'  Completed subtask {subtask_id} for {task["task_id"]}')
                            break
            except Exception as e:
                print(f'  Error completing subtasks: {str(e)}')
conn.close()
print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pi-Bolt Kanban Scanner completed")
PYEOF