#!/usr/bin/env python3
"""SDD Dispatcher - Integration point for subagent-driven development.

This module provides the logic to detect complex implementation tasks
and prepare them for subagent-driven development dispatch.

Part of the kanban process integration with SDD capability.
"""
import os
import re
import subprocess
import json
from pathlib import Path
from typing import Dict, Any, Optional

# SDD skill scripts location
SDD_SCRIPTS_DIR = Path('/home/amti/AiResearch/agent-memory/References/skills/OMP/subagent-driven-development/scripts')
PLANS_DIR = Path('/home/amti/AiResearch/AgentMemory/Plans')

# Model selection per SDD skill guidelines
IMPLEMENTER_MODELS = {
    'cheap': 'poolside/phi-4-mini-3.8b',  # For mechanical tasks (1-2 files, clear spec)
    'standard': 'poolside/laguna-xs-2.1',   # For integration/judgment tasks
    'capable': 'poolside/opus-3.1',         # For architecture/design tasks
}

REVIEWER_MODELS = {
    'cheap': 'poolside/phi-4-mini-3.8b',
    'standard': 'poolside/laguna-xs-2.1',
    'capable': 'poolside/opus-3.1',
}


def find_plan_file(task_id: str, task_cards: Dict) -> Optional[Path]:
    """Find the plan file for a task by searching for linked plan in task frontmatter.
    
    The plan file is typically named in the task card references or can be
    inferred from the task ID pattern.
    """
    task_path, fm = task_cards.get(task_id, (None, {}))
    if task_path:
        text = task_path.read_text()
        # Look for plan file references in the task body
        plan_matches = re.findall(r'plan[:\s]+`?([^`\n]+\.md)`?', text, re.IGNORECASE)
        for match in plan_matches:
            plan_path = Path(match)
            if plan_path.is_absolute():
                if plan_path.exists():
                    return plan_path
            else:
                # Check relative to task directory
                candidate = task_path.parent / match
                if candidate.exists():
                    return candidate.resolve()
                # Check in known Plans directories
                for plans_root in [PLANS_DIR.parent, PLANS_DIR]:
                    if plans_root.exists():
                        candidate = plans_root / match
                        if candidate.exists():
                            return candidate
    
    # Fallback: check in Plans directory with task ID
    if PLANS_DIR.exists():
        for p in PLANS_DIR.glob(f'*{task_id}*.md'):
            return p
        for p in PLANS_DIR.glob(f'*{task_id.replace("-", "")}*.md'):
            return p
    
    return None


def is_complex_implementation_task(subtask: Dict, task_id: str) -> bool:
    """Determine if a subtask requires subagent-driven development.
    
    Complex implementation tasks are those that:
    - Touch multiple files
    - Have integration concerns (cross-cutting changes, API contracts)
    - Require design judgment or broad codebase understanding
    - Involve refactoring or architectural changes
    """
    title = (subtask.get('title') or '').lower()
    criteria = (subtask.get('criteria') or [])
    all_criteria = ' '.join(criteria).lower() if isinstance(criteria, list) else str(criteria).lower()
    
    # Keywords suggesting complexity
    complex_keywords = [
        'integration', 'refactor', 'architect', 'design', 'multi-', 'cross-',
        'interface', 'api contract', 'shared', 'module', 'package',
        'migration', 'conversion', 'schema change', 'breaking change',
        'restructure', 'reorganize', 're-export', 'dependency',
        'pattern', 'structure', 'organization', 'layout',
        'dispatch', 'workflow', 'orchestration', 'coordination',
        'handler', 'middleware', 'interceptor', 'pipeline',
        'service', 'component', 'feature', 'implement', 'build',
        'sdd', 'subagent', 'multi-file', 'multi file',
    ]
    
    # Keywords suggesting simplicity
    simple_keywords = [
        'fix', 'bug', 'add', 'update', 'create', 'write', 'doc',
        'test', 'verify', 'check', 'list', 'extract', 'parse',
        'script', 'config', 'setting', 'setup', 'install',
    ]
    
    title_has_complex = any(kw in title for kw in complex_keywords)
    criteria_has_complex = any(kw in all_criteria for kw in complex_keywords)
    
    # If subtask explicitly marks as complex, treat it as such
    if subtask.get('requires_sdd'):
        return True
    
    # Simple tasks with clear specs don't need SDD
    if any(kw in title for kw in simple_keywords) and not title_has_complex:
        return False
    
    # Complex integration or design work needs SDD
    return title_has_complex or criteria_has_complex


def run_bash(args: list, i: str = '', check: bool = True, capture: bool = True):
    """Run a bash command and return result."""
    try:
        result = subprocess.run(
            args,
            capture_output=capture,
            text=True,
            check=check,
            timeout=60
        )
        return {'success': True, 'output': result.stdout.strip(), 'error': result.stderr.strip()}
    except subprocess.CalledProcessError as e:
        return {'success': False, 'output': e.stdout.strip() if e.stdout else '', 'error': e.stderr.strip() if e.stderr else str(e)}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def get_current_head() -> str:
    """Get current HEAD commit SHA."""
    result = run_bash(['git', 'rev-parse', 'HEAD'])
    return result['output'].strip() if result['success'] else ''


def create_sdd_workspace(plan_path: str) -> dict:
    """Create/isolate the SDD workspace for a plan.
    
    Returns dict with: success, workspace_dir, error
    """
    result = run_bash([str(SDD_SCRIPTS_DIR / 'sdd-workspace'), plan_path])
    if result['success']:
        return {'success': True, 'workspace_dir': result['output'].strip()}
    return {'success': False, 'error': result.get('error', result.get('output', 'unknown error'))}


def generate_task_brief(plan_path: str, task_idx: int) -> dict:
    """Generate the task brief using task-brief script.
    
    Returns dict with: success, brief_path, line_count, error
    """
    result = run_bash([str(SDD_SCRIPTS_DIR / 'task-brief'), plan_path, str(task_idx)])
    if result['success']:
        output = result['output'].strip()
        # Parse output: "wrote /path/to/file: 42 lines"
        brief_path = output.split(':')[0].strip() if ':' in output else output
        line_match = re.search(r'(\d+)\s*lines?', output)
        line_count = int(line_match.group(1)) if line_match else 0
        return {'success': True, 'brief_path': brief_path, 'line_count': line_count}
    return {'success': False, 'error': result.get('error', result.get('output', 'brief generation failed'))}


def generate_review_package(plan_path: str, base_sha: str, head_sha: str) -> dict:
    """Generate the review package using review-package script.
    
    Returns dict with: success, diff_path, error
    """
    result = run_bash([str(SDD_SCRIPTS_DIR / 'review-package'), plan_path, base_sha, head_sha])
    if result['success']:
        output = result['output'].strip()
        # Parse output: "wrote /path/to/file: 3 commits, 12345 bytes"
        diff_path = output.split(':')[0].strip() if ':' in output else output
        commit_match = re.search(r'(\d+)\s*commit', output)
        commit_count = int(commit_match.group(1)) if commit_match else 0
        return {'success': True, 'diff_path': diff_path, 'commit_count': commit_count}
    return {'success': False, 'error': result.get('error', result.get('output', 'review package generation failed'))}


def prepare_sdd_dispatch(task_id: str, subtask_idx: int, task_cards: Dict) -> dict:
    """Prepare for subagent-driven development dispatch.
    
    This function:
    1. Finds the plan file
    2. Creates/isolates the SDD workspace
    3. Generates the task brief
    4. Returns information for the dispatcher to use
    
    Returns dict with: success, workspace_dir, brief_path, base_sha, plan_path, error
    """
    plan_path = find_plan_file(task_id, task_cards)
    if not plan_path:
        return {'success': False, 'error': f'Plan file not found for task {task_id}'}
    
    base_sha = get_current_head()
    if not base_sha:
        return {'success': False, 'error': 'Cannot get current HEAD commit'}
    
    # Create workspace
    workspace_result = create_sdd_workspace(str(plan_path))
    if not workspace_result['success']:
        return {'success': False, 'error': workspace_result['error']}
    
    # Generate brief
    brief_result = generate_task_brief(str(plan_path), subtask_idx)
    if not brief_result['success']:
        return {'success': False, 'error': brief_result['error']}
    
    return {
        'success': True,
        'workspace_dir': workspace_result['workspace_dir'],
        'brief_path': brief_result['brief_path'],
        'line_count': brief_result.get('line_count', 0),
        'base_sha': base_sha,
        'plan_path': str(plan_path)
    }


def select_implementer_model(subtask: Dict) -> str:
    """Select the appropriate model for implementer based on task complexity.
    
    Per SDD skill guidelines:
    - Touches 1-2 files with complete spec → cheap model
    - Multi-file with integration → standard model
    - Requires design judgment → most capable model
    """
    title = (subtask.get('title') or '').lower()
    
    # Explicit model override
    if subtask.get('model_override'):
        return subtask['model_override']
    
    # Multi-file or integration work
    if is_complex_implementation_task(subtask, ''):
        return IMPLEMENTER_MODELS['standard']
    
    # Simple mechanical work
    return IMPLEMENTER_MODELS['cheap']


def select_reviewer_model(diff_size: int = 0, findings_count: int = 0) -> str:
    """Select reviewer model based on scope.
    
    Per SDD skill: scoped re-reviews of small fix diffs take cheap-to-mid tier.
    """
    if findings_count > 3 or diff_size > 50000:  # >50KB or multiple findings
        return REVIEWER_MODELS['standard']
    return REVIEWER_MODELS['cheap']


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        task_id = sys.argv[1]
        print(json.dumps(prepare_sdd_dispatch(task_id, 1, {}), indent=2))