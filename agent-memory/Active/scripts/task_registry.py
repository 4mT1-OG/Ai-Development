#!/usr/bin/env python3
"""Task Registry - Canonical task lookup for all agents.
Single source of truth for finding task files by ID."""
import os
import re
import sys
import yaml
from pathlib import Path
from functools import lru_cache
sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
from config import REGISTRY_PATH
TASK_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')


def parse_frontmatter(text):
    """Parse frontmatter using regex to handle YAML anchors/aliases."""
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        return {}
    fm_text = m.group(1)
    # Extract key fields using regex to avoid YAML anchor issues
    result = {}
    id_match = re.search(r'(?m)^id:\s*(.+)$', fm_text)
    if id_match:
        result['id'] = id_match.group(1).strip()
    status_match = re.search(r'(?m)^status:\s*(.+)$', fm_text)
    if status_match:
        result['status'] = status_match.group(1).strip()
    title_match = re.search(r'(?m)^title:\s*(.+)$', fm_text)
    if title_match:
        result['title'] = title_match.group(1).strip()
    priority_match = re.search(r'(?m)^priority:\s*(.+)$', fm_text)
    if priority_match:
        result['priority'] = priority_match.group(1).strip()
    # assignees
    assignees_match = re.search(r'(?m)^assignees:\s*\n((?:\s+- .+\n)*)', fm_text)
    if assignees_match:
        assignees = re.findall(r'-\s*(.+)', assignees_match.group(1))
        result['assignees'] = [a.strip() for a in assignees]
    next_agent_match = re.search(r'(?m)^next_agent:\s*(.+)$', fm_text)
    if next_agent_match:
        result['next_agent'] = next_agent_match.group(1).strip()
    projects_match = re.search(r'(?m)^projects:\s*\n((?:\s+- .+\n)*)', fm_text)
    if projects_match:
        projects = re.findall(r'-\s*(.+)', projects_match.group(1))
        result['projects'] = [p.strip() for p in projects]
    tags_match = re.search(r'(?m)^tags:\s*\n((?:\s+- .+\n)*)', fm_text)
    if tags_match:
        tags = re.findall(r'-\s*(.+)', tags_match.group(1))
        result['tags'] = [t.strip() for t in tags]
    depends_match = re.search(r'(?m)^depends_on:\s*\n((?:\s+- .+\n)*)', fm_text)
    if depends_match:
        depends = re.findall(r'-\s*(.+)', depends_match.group(1))
        result['depends_on'] = [d.strip() for d in depends]
    blocks_match = re.search(r'(?m)^blocks:\s*\n((?:\s+- .+\n)*)', fm_text)
    if blocks_match:
        blocks = re.findall(r'-\s*(.+)', blocks_match.group(1))
        result['blocks'] = [b.strip() for b in blocks]
    # subtasks
    subtask_ids = re.findall(r'(?m)^\s+- id:\s*(sub-\d+)', fm_text)
    result['subtasks'] = [{'id': sid} for sid in subtask_ids]
    return result


@lru_cache(maxsize=1)
def _scan_tasks():
    """Scan task directory and return dict of task_id -> (path, frontmatter)."""
    tasks = {}
    for path in sorted(TASK_DIR.glob("*.md")):
        text = path.read_text()
        if not text.startswith("---"):
            continue
        fm = parse_frontmatter(text)
        if fm.get('id'):
            tasks[fm['id']] = (path, fm)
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

def detect_duplicate_task_ids():
    """Scan all task files and return dict of duplicate task IDs and their file paths.
    
    Returns a dict mapping task_id -> list of file paths that have that ID.
    Only includes IDs that appear in more than one file.
    """
    import yaml
    from pathlib import Path
    
    task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
    id_to_paths = {}
    
    for path in sorted(task_dir.glob("*.md")):
        text = path.read_text()
        m = re.match(r"^---\\s*\\n(.*?)\\n---", text, re.DOTALL)
        if not m:
            continue
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except Exception:
            continue
        tid = fm.get("id", "")
        if tid:
            if tid not in id_to_paths:
                id_to_paths[tid] = []
            id_to_paths[tid].append(str(path))
    
    # Return only duplicates
    return {tid: paths for tid, paths in id_to_paths.items() if len(paths) > 1}
    _scan_tasks.cache_clear()


def get_active_projects():
    """Parse REGISTRY.md and return dict of project_id -> status."""
    if not REGISTRY_PATH.exists():
        return {}
    text = REGISTRY_PATH.read_text()
    projects = {}
    for line in text.split('\n'):
        if '|' in line and 'Project ID' not in line and '---' not in line:
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 4:
                pid = parts[1]
                status = parts[3]
                if pid and pid != 'Project ID':
                    projects[pid] = status
    return projects


def validate_projects(project_list):
    """Validate all projects exist and are active. Returns (valid, error_msg)."""
    active = get_active_projects()
    for pid in project_list:
        if pid not in active:
            return False, f"Project {pid} not found in registry"
        if active[pid].lower() not in ('active', 'proposition', 'planning'):
            return False, f"Project {pid} is {active[pid]} (not active/planning)"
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
    """Check if a subtask is flagged for SDD dispatch."""
    subtask = get_subtask(task_id, subtask_id)
    if not subtask:
        return False
    title = subtask.get('title', '').lower()
    criteria = subtask.get('criteria', '').lower()
    complex_keywords = ['implement', 'code', 'develop', 'build', 'refactor', 'test', 'fix', 'debug', 'api', 'database', 'migration', 'integration', 'deploy', 'security', 'performance', 'optimize']
    return any(kw in title for kw in complex_keywords) or any(kw in criteria for kw in complex_keywords)


def select_implementer_model(subtask):
    """Select the appropriate model for implementer based on task complexity."""
    if is_sdd_task(subtask.get('parent_task_id', ''), subtask.get('id', '')):
        return 'nvidia/nemotron-3-ultra-550b-a55b'
    return 'poolside/phi-4-mini-3.8b'


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'list':
        tasks = _scan_tasks()
        for tid, (path, fm) in tasks.items():
            print(f"{tid}: {path.name} status={fm.get('status')} assignees={fm.get('assignees')}")