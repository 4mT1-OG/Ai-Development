#!/usr/bin/env python3
"""Task Registry - Canonical task lookup for all agents.
Single source of truth for finding task files by ID."""
import os
import re
import yaml
from pathlib import Path
from functools import lru_cache
TASK_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')
REGISTRY_PATH = Path('/home/amti/AiResearch/agent-memory/Active/project/REGISTRY.md')


@lru_cache(maxsize=1)
def _scan_tasks():
    """Scan task directory and return dict of task_id -> (path, frontmatter)."""
    tasks = {}
    for path in sorted(TASK_DIR.glob('*.md')):
        text = path.read_text()
        m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        task_id = fm.get('id') or path.stem
        tasks[task_id] = (path, fm)
    return tasks


def get_task(task_id: str):
    """Return (path, frontmatter) for task_id, or (None, None) if not found."""
    tasks = _scan_tasks()
    return tasks.get(task_id, (None, None))


def get_task_path(task_id: str):
    """Return Path for task_id, or None if not found."""
    path, _ = get_task(task_id)
    return path


def get_task_frontmatter(task_id: str):
    """Return frontmatter dict for task_id, or None if not found."""
    _, fm = get_task(task_id)
    return fm


def invalidate_cache():
    """Clear the cached task scan (call after writing task files)."""
    _scan_tasks.cache_clear()


def get_active_projects():
    """Parse REGISTRY.md and return dict of project_id -> status."""
    if not REGISTRY_PATH.exists():
        return {}
    
    content = REGISTRY_PATH.read_text()
    projects = {}
    
    # Match table rows: | `project-id` | ... | status |
    for match in re.finditer(r'\|\s*`([^`]+)`\s*\|\s*[^|]*\|\s*[^|]*\|\s*(\w+)', content):
        pid = match.group(1).strip()
        status = match.group(2).strip().lower()
        projects[pid] = status
    
    return projects


def validate_projects(project_list):
    """Validate all projects exist and are active. Returns (valid, error_msg)."""
    active = get_active_projects()
    if not active:
        return True, None  # No registry = skip validation
    
    for project in project_list:
        if project not in active:
            return False, f"project '{project}' not found in active registry"
        if active[project] == 'archived':
            return False, f"project '{project}' is archived"
    return True, None


def get_task_subtasks(task_id: str):
    """Return list of subtasks for task_id, or []."""
    _, fm = get_task(task_id)
    return fm.get('subtasks', [])


def get_subtask(task_id: str, subtask_id: str):
    """Return specific subtask dict, or None if not found."""
    subtasks = get_task_subtasks(task_id)
    return next((s for s in subtasks if s.get('id') == subtask_id), None)


def get_ready_subtasks(task_id: str):
    """Get subtasks that are pending or in-progress."""
    subtasks = get_task_subtasks(task_id)
    return [s for s in subtasks if s.get('status') in ('pending', 'in-progress', 'sdd-dispatch')]


def is_sdd_task(task_id: str, subtask_id: str) -> bool:
    """Check if a subtask is flagged for SDD dispatch.
    
    Uses the 'requires_sdd' field or keyword analysis.
    """
    subtask = get_subtask(task_id, subtask_id)
    if not subtask:
        return False
    if subtask.get('requires_sdd'):
        return True
    
    # Check title for complexity keywords
    title = (subtask.get('title') or '').lower()
    criteria = (subtask.get('criteria') or [])
    all_criteria = ' '.join(criteria).lower() if isinstance(criteria, list) else str(criteria).lower()
    
    complex_keywords = [
        'integration', 'refactor', 'architect', 'design', 'multi-', 'cross-',
        'interface', 'api contract', 'shared', 'module', 'package',
        'migration', 'conversion', 'schema change', 'breaking change',
        'restructure', 'reorganize', 're-export', 'dependency',
        'pattern', 'structure', 'organization', 'layout',
        'dispatch', 'workflow', 'orchestration', 'coordination',
        'handler', 'middleware', 'interceptor', 'pipeline',
        'service', 'component', 'feature', 'implement', 'build',
    ]
    
    return any(kw in title for kw in complex_keywords) or any(kw in all_criteria for kw in complex_keywords)


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        path, fm = get_task(sys.argv[1])
        if path:
            print(f"Found: {path}")
            print(f"Frontmatter: {fm}")
        else:
            print(f"Task {sys.argv[1]} not found")
            sys.exit(1)
    else:
        # List all tasks
        tasks = _scan_tasks()
        for tid, (path, fm) in tasks.items():
            print(f"{tid}: {path.name} status={fm.get('status')} assignees={fm.get('assignees')}")