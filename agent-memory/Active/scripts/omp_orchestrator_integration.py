
# OMP Orchestrator Integration for omp-cron.sh
# This module provides functions that omp-cron.sh can call

import sys
sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')

from omp_orchestrator import OMPOrchestrator
import task_registry
import json
from pathlib import Path

def run_omp_orchestrator_cycle():
    """Run one cycle of OMP orchestrator tasks"""
    orchestrator = OMPOrchestrator()
    
    # 1. Check for tasks that need OMP orchestration (complex implementation)
    # Get tasks in 'in-progress' status assigned to implementation agents
    tasks = task_registry._scan_tasks()
    orchestration_tasks = []
    
    for task_id, (path, fm) in tasks.items():
        status = fm.get('status', '')
        assignees = fm.get('assignees', [])
        next_agent = fm.get('next_agent', '')
        subtasks = fm.get('subtasks', [])
        
        # Look for tasks that need multi-model orchestration
        # e.g., tasks with 'orchestration' tag or complex implementation subtasks
        if status == 'in-progress' and subtasks:
            # Check if any subtask is complex enough for OMP orchestration
            for st in subtasks:
                if st.get('assignees') == ['omp'] or 'orchestration' in str(st).lower():
                    orchestration_tasks.append({
                        'task_id': task_id,
                        'title': fm.get('title'),
                        'subtask': st,
                        'project': fm.get('projects', [None])[0]
                    })
    
    # 2. For each orchestration task, run OMP orchestrator
    results = []
    for ot in orchestration_tasks:
        print(f"Orchestrating task: {ot['task_id']} - {ot['subtask'].get('title')}")
        
        # Create lane for this subtask
        lane = orchestrator.create_lane(
            goal=ot['subtask'].get('title', 'Complex implementation'),
            provider='openrouter',
            model='anthropic/claude-3.5-sonnet',
        )
        
        # Decompose and run
        orchestrator.decompose_goal(lane, num_turns=3)
        # Note: In real cron, we'd run one turn per cycle
        # For now, just log that we'd orchestrate
        results.append({
            'task_id': ot['task_id'],
            'lane_id': lane.lane_id,
            'status': 'orchestrated'
        })
    
    # 3. Monitor existing lanes
    for lane_info in orchestrator.list_lanes():
        lane_id = lane_info['lane_id']
        status = lane_info['status']
        if status == 'running':
            # Check liveness, monitor progress
            pass
    
    return {
        'orchestration_tasks': len(orchestration_tasks),
        'active_lanes': len(orchestrator.list_lanes()),
        'results': results
    }

if __name__ == '__main__':
    result = run_omp_orchestrator_cycle()
    print(json.dumps(result, indent=2))
