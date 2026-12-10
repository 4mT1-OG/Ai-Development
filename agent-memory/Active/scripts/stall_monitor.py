#!/usr/bin/env python3
"""Stall Monitor - Single source of truth for stall detection.
Runs every 5 min via systemd. Uses persistent JSON state for dedupe.
Emits ONE notification per task per state change. Posts via agent-message-board.py."""
import os
import sys
import json
import time
import sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta

STATE_FILE = Path('/home/amti/AiResearch/TaskNotes/Messages/stall_state.json')
DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
SCRIPTS_DIR = Path('/home/amti/AiResearch/agent-memory/Active/scripts')

# Priority matrix from team-utilisation skill (lower = higher priority)
# 1. unblock (in-progress + blocked_reason)
# 2. verification
# 3. ready-to-dispatch (planning with approved plan)
# 4. planning
# 5. proposition
PRIORITY_MATRIX = {
    'unblock': 1,              # in-progress + blocked_reason
    'verification': 2,         # verification status
    'ready-to-dispatch': 3,    # planning with approved plan
    'planning': 4,             # planning status
    'proposition': 5,          # proposition status
}

def get_task_priority(fm, status, hours_idle):
    """Calculate priority score based on team-utilisation matrix.
    Returns (priority_level, priority_name, sort_key) where lower sort_key = higher priority.
    """
    # Check for blocked (in-progress with blocked_reason) - highest priority regardless of age
    if status == 'in-progress' and fm.get('blocked_reason'):
        return (1, 'unblock', (1, hours_idle))
    
    # Verification - second priority
    if status == 'verification':
        return (2, 'verification', (2, hours_idle))
    
    # Ready-to-dispatch: planning with approved plan (check for plan_approved or similar)
    if status == 'planning' and fm.get('plan_approved'):
        return (3, 'ready-to-dispatch', (3, hours_idle))
    
    # Planning - fourth priority
    if status == 'planning':
        return (4, 'planning', (4, hours_idle))
    
    # Proposition - lowest priority
    if status == 'proposition':
        return (5, 'proposition', (5, hours_idle))
    
    # Default for other statuses
    return (6, 'unknown', (6, hours_idle))
# Stall thresholds (hours)
STALL_THRESHOLDS = {
    'proposition': 2,      # 2 hours - Pi-Bolt should pick up
    'planning': 24,        # 24 hours - Pi should plan
    'in-progress': 48,     # 48 hours - assignee should act
    'verification': 24,    # 24 hours - OMP should verify
    'final-confirmation': 48,  # 48 hours - Operator should approve
}

# State keys for tracking
STATE_KEYS = {
    'proposition': 'stalled_proposition',
    'planning': 'stalled_planning',
    'in-progress': 'stalled_in_progress',
    'verification': 'stalled_verification',
    'final-confirmation': 'stalled_final_confirmation',
}


def load_state():
    """Load persistent stall state from JSON."""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {}


def save_state(state):
    """Save persistent stall state to JSON."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2))


def send_message(from_agent, to_agent, thread, content, priority='normal'):
    """Send message via agent-message-board.py"""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'agent_message_board',
        SCRIPTS_DIR / 'agent-message-board.py'
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.send_message(
        from_agent=from_agent, to_agent=to_agent, thread=thread,
        content=content, priority=priority,
    )


def get_task_status_changes():
    """Query DB for task status and last activity."""
    conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
    cursor = conn.cursor()
    
    # Get all task threads with their last message time and status
    # We need to cross-reference with task cards for current status
    cursor.execute("""
        SELECT DISTINCT thread, MAX(created_at) as last_activity
        FROM messages
        WHERE thread LIKE 'task-%'
        GROUP BY thread
    """)
    threads = cursor.fetchall()
    conn.close()
    
    return threads


def check_stalls(once=False):
    """Check for stalled tasks and notify. Returns list of notifications sent.
    Processes tasks in priority order per team-utilisation matrix.
    """
    state = load_state()
    notifications = []
    now = time.time()
    
    # Scan task cards for current status
    import task_registry
    tasks = task_registry._scan_tasks()
    
    # Collect all stalled tasks with their priority
    stalled_tasks = []
    
    for task_id, (path, fm) in tasks.items():
        status = (fm.get('status') or '').lower()
        if status == 'done':
            continue
            
        threshold_hours = STALL_THRESHOLDS.get(status)
        if not threshold_hours:
            continue
            
        # DB stores threads canonically (no 'task-' prefix); canonical_thread() strips it
        thread = task_id
        
        # Get last activity from DB
        conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
        cursor = conn.cursor()
        row = cursor.execute(
            "SELECT MAX(created_at) FROM messages WHERE thread = ?",
            (thread,)
        ).fetchone()
        conn.close()
        
        last_activity = row[0] if row and row[0] else 0
        hours_idle = (now - last_activity) / 3600 if last_activity else 999
        
        state_key = STATE_KEYS.get(status)
        if not state_key:
            continue
            
        was_stalled = state.get(state_key, {}).get(task_id, False)
        is_stalled = hours_idle >= threshold_hours
        
        if is_stalled and not was_stalled:
            # Calculate priority
            priority_level, priority_name, sort_key = get_task_priority(fm, status, hours_idle)
            
            stalled_tasks.append({
                'task_id': task_id,
                'path': path,
                'fm': fm,
                'status': status,
                'hours_idle': hours_idle,
                'threshold_hours': threshold_hours,
                'state_key': state_key,
                'priority_level': priority_level,
                'priority_name': priority_name,
                'sort_key': sort_key,
                'thread': thread,
            })
        
        elif not is_stalled and was_stalled:
            # Recovered from stall
            if state_key in state and task_id in state[state_key]:
                del state[state_key][task_id]
    
    # Sort by priority (lower sort_key = higher priority)
    stalled_tasks.sort(key=lambda x: x['sort_key'])
    
    # Process in priority order
    for task in stalled_tasks:
        task_id = task['task_id']
        fm = task['fm']
        status = task['status']
        hours_idle = task['hours_idle']
        threshold_hours = task['threshold_hours']
        state_key = task['state_key']
        priority_level = task['priority_level']
        priority_name = task['priority_name']
        thread = task['thread']
        
        assignees = fm.get('assignees') or []
        next_agent = fm.get('next_agent') or ''
        title = fm.get('title') or task_id
        
        target = next_agent if next_agent else (assignees[0] if assignees else 'Pi-Bolt')
        
        content = (
            f'STALL DETECTED: {title} ({task_id})\n\n'
            f'Status: {status}\n'
            f'Priority: {priority_name} (level {priority_level})\n'
            f'Idle: {hours_idle:.1f} hours (threshold: {threshold_hours}h)\n'
            f'Assignees: {assignees}\n'
            f'Next agent: {next_agent}\n\n'
            f'Please take action or post /done with evidence.\n'
            f'STATE: [{status}|{datetime.now(timezone.utc).isoformat()}|{target}]'
        )
        
        send_message('system', target, thread, content, 'high')
        notifications.append(f'{task_id}: {status} -> {target} [priority: {priority_name}]')
        
        # Log priority decision to conflict_ledger.md
        log_priority_decision(task_id, title, status, priority_name, priority_level, hours_idle, target)
        
        # Update state
        if state_key not in state:
            state[state_key] = {}
        state[state_key][task_id] = True
    
    save_state(state)
    return notifications
def escalate_blocked(task_id, reason):
    """Escalate a blocked task to OMP when it exceeds stall threshold with 3+ rework passes."""
    state = load_state()
    esc_state = state.setdefault("escalation", {})
    entry = esc_state.get(task_id, {"passes": 0, "notified": False})
    entry["passes"] += 1
    esc_state[task_id] = entry
    save_state(state)

    if entry["passes"] >= 3 and not entry.get("notified"):
        # Scan task cards to find thread and current assignee
        import task_registry
        tasks = task_registry._scan_tasks()
        if task_id in tasks:
            path, fm = tasks[task_id]
            thread = task_id
            assignees = fm.get("assignees") or []
            next_agent = fm.get("next_agent") or ""
            title = fm.get("title") or task_id
            status = fm.get("status") or "unknown"
        else:
            thread = task_id
            assignees = []
            next_agent = ""
            title = task_id
            status = "unknown"

        content = (
            f'ESCALATION: {title} ({task_id})\n\n'
            f'Reason: {reason}\n'
            f'Status: {status}\n'
            f'Assignees: {assignees}\n'
            f'Next agent: {next_agent}\n'
            f'Stall passes: {entry["passes"]} (threshold: 3)\n\n'
            f'OMP final-judge decision required.\n'
            f'STATE: [{status}|{datetime.now(timezone.utc).isoformat()}|omp]'
        )
        send_message("system", "omp", thread, content, "high")
        entry["notified"] = True
        esc_state[task_id] = entry
        save_state(state)
        return True
    return False


def log_priority_decision(task_id, title, status, priority_name, priority_level, hours_idle, target):
    """Log priority decision to conflict_ledger.md for audit trail."""
    CONFLICT_LEDGER = Path('/home/amti/AiResearch/TaskNotes/Messages/conflict_ledger.md')
    CONFLICT_LEDGER.parent.mkdir(parents=True, exist_ok=True)
    
    entry = f"""
## stall-priority-{task_id}-{int(time.time())} | {datetime.now(timezone.utc).isoformat()} | stall-priority | logged
**Task:** {task_id} ({title}) | **Status:** {status} | **Priority:** {priority_name} (level {priority_level})
**Idle:** {hours_idle:.1f}h | **Target:** {target}
**Decision:** Stall notification sent with priority {priority_name} per team-utilisation matrix
**Mechanism:** priority-queue | **Decider:** stall_monitor
**Appeal:** none
---
"""
    try:
        with CONFLICT_LEDGER.open('a') as f:
            f.write(entry)
    except Exception:
        pass  # Best effort logging


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', action='store_true', help='Run once and exit')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon (default)')
    args = parser.parse_args()
    
    if args.once:
        notifications = check_stalls(once=True)
        if notifications:
            print("Notifications sent:")
            for n in notifications:
                print(f"  {n}")
        else:
            print("No stalls detected")
    else:
        # Daemon mode - run every 5 minutes
        print(f"[{datetime.now().isoformat()}] Stall monitor started (5 min interval)")
        while True:
            try:
                notifications = check_stalls()
                if notifications:
                    print(f"[{datetime.now().isoformat()}] Stall notifications: {notifications}")
            except Exception as e:
                print(f"[{datetime.now().isoformat()}] Error: {e}")
            time.sleep(300)  # 5 minutes


if __name__ == '__main__':
    main()