#!/usr/bin/env python3
# Fix all task cards: remove duplicate frontmatter, populate assignees correctly
import re
from pathlib import Path

task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')

# Role mapping: each task gets assignee based on its pipeline stage
# Proposition → Pi-Bolt reviews → planning
# Planning → Pi creates plan → in-progress  
# In-progress → Pi-Bolt executes → verification
# Verification → OMP verifies → final-confirmation
# Final-confirmation → Operator approves → done

TASK_CONFIG = {
    # task_id: {status, assignees, next_agent}
    '2026-12-08-shared-loop-proposal': {'status': 'proposition', 'assignees': ['Pi-Bolt'], 'next_agent': 'Pi'},
    '20261208-agent': {'status': 'proposition', 'assignees': ['Pi-Bolt'], 'next_agent': 'Pi'},
    '20261208-fix-message-board': {'status': 'proposition', 'assignees': ['Pi-Bolt'], 'next_agent': 'Pi'},
    '20261208-setup-message-commands': {'status': 'planning', 'assignees': ['Pi'], 'next_agent': 'omp'},
    '20261208-obsidian': {'status': 'planning', 'assignees': ['Pi'], 'next_agent': 'omp'},
    '2026-12-08-opencode-reintegration': {'status': 'in-progress', 'assignees': ['Pi-Bolt'], 'next_agent': 'omp'},
    '20261208-pi': {'status': 'planning', 'assignees': ['Pi'], 'next_agent': 'omp'},
    '20261205-pibolt-queue-watch': {'status': 'verification', 'assignees': ['omp'], 'next_agent': 'Operator'},
    '20261208-setup-cron-services': {'status': 'in-progress', 'assignees': ['Pi-Bolt'], 'next_agent': 'omp'},
    '20261208-setup-pi-agent': {'status': 'planning', 'assignees': ['Pi'], 'next_agent': 'omp'},
    '20261208-skill': {'status': 'planning', 'assignees': ['Pi'], 'next_agent': 'omp'},
    'test-archive': {'status': 'in-progress', 'assignees': ['Pi-Bolt'], 'next_agent': 'omp'},
    'test-with-project': {'status': 'in-progress', 'assignees': ['Pi-Bolt'], 'next_agent': 'omp'},
}

def strip_duplicate_frontmatter(content):
    lines = content.split('\n')
    delimiters = [i for i, l in enumerate(lines) if l.strip() == '---']
    if len(delimiters) <= 2:
        return content
    result = lines[:delimiters[1]+1] + lines[delimiters[-1]+1:]
    return '\n'.join(result)

def set_yaml_field(content, field, value):
    pattern = rf'(?m)^({re.escape(field)}:).*$'
    replacement = rf'\1 {value}'
    new_content = re.sub(pattern, replacement, content)
    if new_content == content:
        id_match = re.search(r'(?m)^id:.*$', content)
        if id_match:
            insert_pos = id_match.end()
            new_content = content[:insert_pos] + f'\n{field}: {value}' + content[insert_pos:]
    return new_content

def set_assignees(content, assignees):
    assignees_match = re.search(r'(?m)^assignees:.*?(?=\n\S|\Z)', content, re.DOTALL)
    if assignees_match:
        new_block = 'assignees:\n' + '\n'.join([f'  - {a}' for a in assignees])
        new_content = content[:assignees_match.start()] + new_block + content[assignees_match.end():]
    else:
        na_match = re.search(r'(?m)^next_agent:.*$', content)
        if na_match:
            new_block = '\nassignees:\n' + '\n'.join([f'  - {a}' for a in assignees])
            new_content = content[:na_match.end()] + new_block + content[na_match.end():]
        else:
            new_content = content
    return new_content

def set_next_agent(content, next_agent):
    return set_yaml_field(content, 'next_agent', next_agent)

def set_status(content, status):
    return set_yaml_field(content, 'status', status)

fixed = 0
total = 0
for f in sorted(task_dir.glob('*.md')):
    total += 1
    content = f.read_text()
    original = content
    
    content = strip_duplicate_frontmatter(content)
    
    id_match = re.search(r'(?m)^id:\s*(.+)$', content)
    task_id = id_match.group(1).strip() if id_match else f.stem
    
    if task_id in TASK_CONFIG:
        cfg = TASK_CONFIG[task_id]
        content = set_assignees(content, cfg['assignees'])
        content = set_next_agent(content, cfg['next_agent'])
        content = set_status(content, cfg['status'])
    
    if content != original:
        f.write_text(content)
        fixed += 1
        print(f"Fixed: {f.name} -> status={cfg.get('status','?')}, assignees={cfg.get('assignees','?')}, next={cfg.get('next_agent','?')}")
    else:
        print(f"OK: {f.name}")

print(f"\nFixed {fixed} of {total} task cards")
