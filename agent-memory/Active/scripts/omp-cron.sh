#!/usr/bin/env bash
# OMP Cron Service - Continuous Board Orchestration (every 5 minutes)
# Scans all tasks, prevents breakdowns, orchestrates flow
# Now integrates conflict-resolution skill classification

set -euo pipefail
cd /home/amti/AiResearch

python3 << 'PYEOF'
import sys
import sqlite3
import re
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
spec = __import__('importlib.util').util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
module = __import__('importlib.util').util.module_from_spec(spec)
spec.loader.exec_module(module)

# Import task_registry and stall_monitor for dedupe logic
import task_registry
from stall_monitor import load_state as load_stall_state, save_state as save_stall_state, STATE_FILE as STALL_STATE_FILE, STATE_KEYS, STALL_THRESHOLDS

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron Service started")
# ─── Team Utilisation Priority Matrix ───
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

def get_task_priority(fm, status, stalled_seconds):
    """Calculate priority score based on team-utilisation matrix.
    Returns (priority_level, priority_name, sort_key) where lower sort_key = higher priority.
    """
    hours_idle = stalled_seconds / 3600
    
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

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
cursor = conn.cursor()

# ─── Conflict Resolution Integration ───

CONFLICT_LEDGER = Path('/home/amti/AiResearch/TaskNotes/Messages/conflict_ledger.md')
CONFLICT_STATE_FILE = Path('/home/amti/AiResearch/TaskNotes/Messages/conflict_state.json')
CONFLICT_TTL_SECONDS = 3600  # 1 hour = one turn/standup default

def load_conflict_state():
    if CONFLICT_STATE_FILE.exists():
        try:
            return json.loads(CONFLICT_STATE_FILE.read_text())
        except Exception:
            pass
    return {}

def save_conflict_state(state):
    CONFLICT_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFLICT_STATE_FILE.write_text(json.dumps(state, indent=2))

def ensure_conflict_ledger():
    """Create conflict ledger if it doesn't exist."""
    if not CONFLICT_LEDGER.exists():
        CONFLICT_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        CONFLICT_LEDGER.write_text("""# Conflict Ledger

Append-only record of all detected conflicts. Format:
```
## <conflict_id> | <timestamp> | <category> | <status>
**Task:** <task_id> | **Parties:** <agents> | **TTL:** <deadline>
**Evidence:** <summary>
**Decision:** <outcome> | **Mechanism:** <hierarchy|evidence|rule-owner|market> | **Decider:** <agent>
**Appeal:** <none|pending|resolved>
---
```
""")

def write_conflict_ledger(conflict_id: str, category: str, task_id: str, parties: List[str],
                          evidence: str, decision: str, mechanism: str, decider: str,
                          status: str = "open", appeal: str = "none", deadline: str = ""):
    """Append conflict entry to ledger."""
    ensure_conflict_ledger()
    if not deadline:
        deadline = (datetime.now(timezone.utc) + timedelta(seconds=CONFLICT_TTL_SECONDS)).isoformat()
    entry = f"""
## {conflict_id} | {datetime.now(timezone.utc).isoformat()} | {category} | {status}
**Task:** {task_id} | **Parties:** {', '.join(parties)} | **TTL:** {deadline}
**Evidence:** {evidence}
**Decision:** {decision} | **Mechanism:** {mechanism} | **Decider:** {decider}
**Appeal:** {appeal}
---
"""
    with CONFLICT_LEDGER.open('a') as f:
        f.write(entry)

def classify_conflict(task_id: str, status: str, stalled_seconds: float,
                      assignees: List[str], next_agent: str, thread_id: str) -> Tuple[str, str, List[str]]:
    """
    Classify the stall into one of 4 categories per conflict-resolution skill.
    Returns (category, reasoning, parties)
    """
    # Get recent messages to understand context
    cursor.execute('''
        SELECT from_agent, content, created_at FROM messages
        WHERE thread = ? ORDER BY created_at DESC LIMIT 20
    ''', (thread_id,))
    recent_msgs = cursor.fetchall()
    
    # Build context summary
    context = []
    for from_agent, content, created_at in recent_msgs:
        context.append(f"{from_agent}: {content[:200]}")
    context_str = "\n".join(context)
    
    # Classification logic based on conflict-resolution skill
    # Goal: agents disagree on WHAT to build or WHICH outcome counts as done
    # State: agents disagree on CURRENT repo/runtime state
    # Interpretation: agents agree on facts but disagree on MEANING/RULE
    # Resource: agents compete for FINITE EXCLUSIVE resource
    
    # Simple heuristic classification based on task status and context
    if status == 'proposition':
        # Proposition stalls often = Goal conflict (what to build not agreed)
        return ('goal', 
                f'Proposition stalled {stalled_seconds/60:.0f}min - no agreement on task scope/outcome',
                assignees + ['omp'] if assignees else ['omp', 'Pi-Bolt'])
    
    elif status == 'planning':
        # Check for interpretation signals in messages
        interp_signals = ['interpret', 'rule means', 'reads as', 'understand as', 'means that', 'rules.md']
        if any(sig in context_str.lower() for sig in interp_signals):
            return ('interpretation',
                    f'Planning stalled {stalled_seconds/60:.0f}min - disagreement on rule/requirement interpretation',
                    assignees + [next_agent] if next_agent else assignees)
        # Check for goal signals
        goal_signals = ['should we', 'which approach', 'optimize for', 'trade-off', 'priority']
        if any(sig in context_str.lower() for sig in goal_signals):
            return ('goal',
                    f'Planning stalled {stalled_seconds/60:.0f}min - disagreement on approach/priority',
                    assignees + [next_agent] if next_agent else assignees)
        return ('goal',
                f'Planning stalled {stalled_seconds/60:.0f}min - no agreed plan/approach',
                assignees + [next_agent] if next_agent else assignees)
    
    elif status == 'in-progress':
        # Check for resource contention (same file, port, reviewer)
        resource_signals = ['lock', 'port', 'gpu', 'reviewer', 'busy', 'in use', 'conflict', 'same file']
        if any(sig in context_str.lower() for sig in resource_signals):
            return ('resource',
                    f'In-progress stalled {stalled_seconds/60:.0f}min - resource contention detected',
                    assignees + [next_agent] if next_agent else assignees)
        # Check for state divergence
        state_signals = ['deleted', 'missing', 'not found', 'changed', 'different', 'diverged', 'out of sync']
        if any(sig in context_str.lower() for sig in state_signals):
                return ('state',
                        f'In-progress stalled {stalled_seconds/60:.0f}min - state divergence detected',
                        assignees + [next_agent] if next_agent else assignees)
        # Check for interpretation
        interp_signals = ['interpret', 'rule means', 'reads as', 'means that', 'rules.md']
        if any(sig in context_str.lower() for sig in interp_signals):
            return ('interpretation',
                    f'In-progress stalled {stalled_seconds/60:.0f}min - rule interpretation disagreement',
                    assignees + [next_agent] if next_agent else assignees)
        return ('resource',
                f'In-progress stalled {stalled_seconds/60:.0f}min - assumed resource/attention contention',
                assignees + [next_agent] if next_agent else assignees)
    
    elif status == 'verification':
        # Verification stalls often = interpretation (what counts as verified)
        interp_signals = ['verify', 'evidence', 'sufficient', 'counts as', 'acceptance', 'criteria']
        if any(sig in context_str.lower() for sig in interp_signals):
            return ('interpretation',
                    f'Verification stalled {stalled_seconds/60:.0f}min - disagreement on verification criteria',
                    assignees + ['omp'] if assignees else ['omp'])
        return ('goal',
                f'Verification stalled {stalled_seconds/60:.0f}min - unclear acceptance criteria',
                assignees + ['omp'] if assignees else ['omp'])
    
    elif status == 'final-confirmation':
        return ('goal',
                f'Final-confirmation stalled {stalled_seconds/60:.0f}min - approval decision pending',
                assignees + ['Operator'] if assignees else ['Operator'])
    
    return ('resource', f'Unknown status {status} stalled', assignees)

def resolve_conflict(category: str, task_id: str, parties: List[str], evidence: str,
                     thread_id: str, assignees: List[str], next_agent: str, status: str):
    """
    Route conflict to appropriate mechanism per conflict-resolution skill.
    Returns (decision, mechanism, decider, appeal_status)
    """
    deadline = (datetime.now(timezone.utc) + timedelta(seconds=CONFLICT_TTL_SECONDS)).isoformat()
    
    if category == 'goal':
        # Hierarchy: OMP decides (plan owner/orchestrator)
        decision = f"OMP (hierarchy) decides: Task {task_id} in {status} - proceeding with default approach. Assignees align or appeal once."
        mechanism = "hierarchy"
        decider = "omp"
        appeal = "pending"
        
        # Notify OMP to make decision
        module.send_message(
            from_agent='omp', to_agent='omp', thread=thread_id,
            content=f"GOAL CONFLICT - HIERARCHY DECISION REQUIRED\n\n"
                    f"Task: {task_id} ({status})\n"
                    f"Parties: {', '.join(parties)}\n"
                    f"Evidence: {evidence}\n\n"
                    f"OMP must decide the single objective/approach. "
                    f"Decision deadline: {deadline}\n"
                    f"Default-to-proceed: if no decision by deadline, current approach stands.",
            priority='high'
        )
        
    elif category == 'state':
        # Evidence packet + re-sync via task_registry
        decision = f"EVIDENCE RE-SYNC: Task {task_id} - collecting evidence from sources of truth (task_registry, git, message board). All parties re-read and re-align."
        mechanism = "evidence"
        decider = "system"
        appeal = "none"
        
        # Trigger evidence collection
        task_path, fm = task_registry.get_task(task_id)
        evidence_summary = f"Task card: {task_path}\nFrontmatter: {json.dumps(fm, default=str)[:500]}"
        
        module.send_message(
            from_agent='omp', to_agent='omp', thread=thread_id,
            content=f"STATE CONFLICT - EVIDENCE RE-SYNC\n\n"
                    f"Task: {task_id} ({status})\n"
                    f"Parties: {', '.join(parties)}\n"
                    f"Evidence: {evidence}\n\n"
                    f"Re-syncing from sources of truth:\n{evidence_summary}\n\n"
                    f"All parties: re-read task card and message thread, then re-align work.\n"
                    f"Deadline: {deadline}",
            priority='high'
        )
        
        # Also notify assignees to re-sync
        for a in assignees:
            module.send_message(
                from_agent='omp', to_agent=a, thread=thread_id,
                content=f"STATE CONFLICT - RE-SYNC REQUIRED\n\n"
                        f"Task {task_id} has state divergence. Please:\n"
                        f"1. Re-read task card: {task_path}\n"
                        f"2. Re-read message thread: {thread_id}\n"
                        f"3. Re-align your work\n"
                        f"Deadline: {deadline}",
                priority='high'
            )
        
    elif category == 'interpretation':
        # Rule-owner adjudication
        decision = f"RULE-OWNER ADJUDICATION: Task {task_id} - rule owner (author of RULES.md or process doc) decides interpretation. Precedent from ledger binds."
        mechanism = "rule-owner"
        decider = "rule-owner"
        appeal = "pending"
        
        module.send_message(
            from_agent='omp', to_agent='omp', thread=thread_id,
            content=f"INTERPRETATION CONFLICT - RULE-OWNER ADJUDICATION\n\n"
                    f"Task: {task_id} ({status})\n"
                    f"Parties: {', '.join(parties)}\n"
                    f"Evidence: {evidence}\n\n"
                    f"Rule owner must adjudicate. Check conflict_ledger.md for precedent.\n"
                    f"Decision deadline: {deadline}\n"
                    f"Precedent binds - no re-adjudication for same interpretation.",
            priority='high'
        )
        
    elif category == 'resource':
        # Market/queue - use stall_monitor's queue mechanism
        decision = f"MARKET/QUEUE: Task {task_id} - resource contention resolved via stall_monitor queue. Losers queue or re-time work."
        mechanism = "market"
        decider = "stall_monitor"
        appeal = "none"
        
        # Use stall_monitor's existing dedupe/queue logic
        stall_state = load_stall_state()
        state_key = STATE_KEYS.get(status, f'stalled_{status}')
        if state_key not in stall_state:
            stall_state[state_key] = {}
        stall_state[state_key][task_id] = {
            'conflict': True,
            'category': category,
            'parties': parties,
            'deadline': deadline,
            'evidence': evidence
        }
        save_stall_state(stall_state)
        
        module.send_message(
            from_agent='omp', to_agent='omp', thread=thread_id,
            content=f"RESOURCE CONFLICT - MARKET/QUEUE ALLOCATION\n\n"
                    f"Task: {task_id} ({status})\n"
                    f"Parties: {', '.join(parties)}\n"
                    f"Evidence: {evidence}\n\n"
                    f"Resource contention detected. Allocated via stall_monitor queue.\n"
                    f"Losers queue or re-time work. No double-booking.\n"
                    f"Deadline: {deadline}",
            priority='high'
        )
    
    else:
        # Fallback
        decision = f"UNCLASSIFIED - DEFAULT TO PROCEED"
        mechanism = "hierarchy"
        decider = "omp"
        appeal = "none"
    
    return decision, mechanism, decider, appeal, deadline

def check_conflict_ttl():
    """Check for expired conflicts and auto-escalate."""
    state = load_conflict_state()
    now = datetime.now(timezone.utc)
    expired = []
    
    for conflict_id, data in state.items():
        if data.get('status') == 'open':
            deadline = datetime.fromisoformat(data['deadline'].replace('Z', '+00:00'))
            if now > deadline:
                expired.append((conflict_id, data))
    
    for conflict_id, data in expired:
        # Auto-escalate to hierarchy per skill rule
        data['status'] = 'escalated'
        data['escalated_at'] = now.isoformat()
        data['resolution'] = 'auto-escalated to hierarchy (TTL expired)'
        
        # Write to ledger
        write_conflict_ledger(
            conflict_id, data['category'], data['task_id'], data['parties'],
            data['evidence'], data['resolution'], 'hierarchy (auto)', 'omp',
            status='escalated', appeal='none', deadline=data['deadline']
        )
        
        # Notify OMP
        module.send_message(
            from_agent='omp', to_agent='omp', thread=data['thread_id'],
            content=f"CONFLICT TTL EXPIRED - AUTO-ESCALATED TO HIERARCHY\n\n"
                    f"Conflict: {conflict_id}\n"
                    f"Task: {data['task_id']}\n"
                    f"Category: {data['category']}\n"
                    f"Original deadline: {data['deadline']}\n\n"
                    f"Auto-escalated per conflict-resolution skill rule 4: "
                    f"Expired conflicts escalate to hierarchy automatically.",
            priority='high'
        )
    
    save_conflict_state(state)

def default_to_proceed(category: str, task_id: str, status: str, thread_id: str) -> bool:
    """
    Determine if conflict is non-blocking (default-to-proceed).
    Per skill: block only when conflict touches code the current turn ships.
    """
    # Non-blocking: proposition, planning (early stages)
    # Blocking: in-progress, verification, final-confirmation (shipping code)
    if status in {'proposition', 'planning'}:
        return True  # defer to ledger, keep building
    if category in {'resource', 'interpretation'} and status == 'in-progress':
        return False  # blocks shipping
    return status not in {'verification', 'final-confirmation'}
def log_priority_decision(task_id, title, status, priority_name, priority_level, hours_idle, target):
    """Log priority decision to conflict_ledger.md for audit trail."""
    CONFLICT_LEDGER = Path('/home/amti/AiResearch/TaskNotes/Messages/conflict_ledger.md')
    CONFLICT_LEDGER.parent.mkdir(parents=True, exist_ok=True)
    
    entry = (
        f"\n## stall-priority-{task_id}-{int(time.time())} | "
        f"{datetime.now(timezone.utc).isoformat()} | stall-priority | logged\n"
        f"**Task:** {task_id} ({title}) | **Status:** {status} | **Priority:** {priority_name} (level {priority_level})\n"
        f"**Idle:** {hours_idle:.1f}h | **Target:** {target}\n"
        f"**Decision:** Stall notification sent with priority {priority_name} per team-utilisation matrix\n"
        f"**Mechanism:** priority-queue | **Decider:** omp_cron\n"
        f"**Appeal:** none\n"
        f"---\n"
    )
    try:
        with CONFLICT_LEDGER.open('a') as f:
            f.write(entry)
    except Exception:
        pass  # Best effort logging

# ─── Main Scan ───

# Scan all tasks
tasks_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')
all_tasks = []

for f in sorted(tasks_dir.glob('*.md')):
    s = f.read_text()
    def get(k):
        m = re.search(rf'(?m)^{re.escape(k)}:\s*(.*)$', s)
        return m.group(1).strip() if m else ''
    
    status = get('status')
    assignees_raw = get('assignees')
    title = get('title')
    task_id = get('id')
    owner = get('owner') or ''
    next_agent = get('next_agent') or ''
    
    # Parse assignees
    assignees = []
    if assignees_raw:
        for line in assignees_raw.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                assignees.append(line[2:].strip())
    
    # Get last activity from message board - DB uses canonical thread (no 'task-' prefix)
    thread_id = task_id  # canonical_thread strips 'task-' prefix
    cursor.execute('''
        SELECT MAX(created_at) FROM messages WHERE thread = ?
    ''', (thread_id,))
    last_activity = cursor.fetchone()[0] or 0
    
    stalled = time.time() - last_activity if last_activity else float('inf')
    
    all_tasks.append({
        'task_id': task_id,
        'title': title,
        'status': status,
        'assignees': assignees,
        'owner': owner,
        'next_agent': next_agent,
        'stalled': stalled,
        'thread_id': thread_id
    })

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron: Scanned {len(all_tasks)} tasks")

# Check conflict TTL expirations first
check_conflict_ttl()

# Load stall state for dedupe
stall_state = load_stall_state()

# ─── Stall Detection with Conflict Classification ───

# Thresholds aligned with stall_monitor (hours -> seconds)
THRESHOLDS = {
    'proposition': 7200,      # 2 hours
    'planning': 86400,        # 24 hours
    'in-progress': 172800,    # 48 hours
    'verification': 86400,    # 24 hours
    'final-confirmation': 172800,  # 48 hours
}

# Also keep OpenCode fallback thresholds (shorter)
OPENCODE_FALLBACK = {
    'in-progress': 300,   # 5 min
    'planning': 600,      # 10 min
}

# Collect all stalled tasks with priority
stalled_tasks = []

for task in all_tasks:
    status = task['status']
    if status == 'done':
        continue
    
    threshold = THRESHOLDS.get(status)
    if not threshold:
        continue
    
    stalled = task['stalled']
    thread_id = task['thread_id']
    task_id = task['task_id']
    assignees = task['assignees']
    next_agent = task['next_agent']
    title = task['title']
    owner = task.get('owner', '')
    
    is_stalled = stalled >= threshold
    state_key = STATE_KEYS.get(status)
    was_stalled = state_key and stall_state.get(state_key, {}).get(task_id, False)
    
    # Also check OpenCode fallback
    oc_threshold = OPENCODE_FALLBACK.get(status)
    is_oc_stalled = oc_threshold and stalled >= oc_threshold
    
    # Get frontmatter for priority calculation (need to read task file)
    task_path = Path('/home/amti/AiResearch/TaskNotes/Tasks') / f"{task_id}.md"
    fm = {}
    if task_path.exists():
        import yaml
        text = task_path.read_text()
        m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
        if m:
            fm = yaml.safe_load(m.group(1)) or {}
    
    if is_stalled and not was_stalled:
        # Calculate priority
        priority_level, priority_name, sort_key = get_task_priority(fm, status, stalled)
        
        stalled_tasks.append({
            'task': task,
            'fm': fm,
            'priority_level': priority_level,
            'priority_name': priority_name,
            'sort_key': sort_key,
            'state_key': state_key,
            'is_oc_stalled': is_oc_stalled,
        })
    
    elif not is_stalled and was_stalled:
        # RECOVERED from stall
        if state_key and state_key in stall_state and task_id in stall_state[state_key]:
            del stall_state[state_key][task_id]
            
            # Check if there was an open conflict - mark resolved
            conflict_state = load_conflict_state()
            for cid, data in conflict_state.items():
                if data.get('task_id') == task_id and data.get('status') == 'open':
                    data['status'] = 'resolved'
                    data['resolved_at'] = datetime.now(timezone.utc).isoformat()
                    data['resolution'] = 'stall recovered - task active again'
                    write_conflict_ledger(
                        cid, data['category'], task_id, data['parties'],
                        data['evidence'], data['resolution'], data['mechanism'],
                        data['decider'], 'resolved', data.get('appeal', 'none'), data['deadline']
                    )
            save_conflict_state(conflict_state)
            
            print(f"  RECOVERED: {task_id} ({status}) - stall cleared")

# Sort by priority (lower sort_key = higher priority)
stalled_tasks.sort(key=lambda x: x['sort_key'])

# Process in priority order
for item in stalled_tasks:
    task = item['task']
    fm = item['fm']
    priority_level = item['priority_level']
    priority_name = item['priority_name']
    state_key = item['state_key']
    is_oc_stalled = item['is_oc_stalled']
    
    status = task['status']
    stalled = task['stalled']
    thread_id = task['thread_id']
    task_id = task['task_id']
    assignees = task['assignees']
    next_agent = task['next_agent']
    title = task['title']
    
    # NEW STALL: Classify conflict before taking action
    category, reasoning, parties = classify_conflict(
        task_id, status, stalled, assignees, next_agent, thread_id
    )
    
    # Generate conflict ID
    conflict_id = f"conflict-{task_id}-{category}-{int(time.time())}"
    
    # Determine if blocking
    blocking = not default_to_proceed(category, task_id, status, thread_id)
    
    if blocking:
        # Resolve via appropriate mechanism
        decision, mechanism, decider, appeal, deadline = resolve_conflict(
            category, task_id, parties, reasoning, thread_id, assignees, next_agent, status
        )
        
        # Record in conflict state
        conflict_state = load_conflict_state()
        conflict_state[conflict_id] = {
            'task_id': task_id,
            'thread_id': thread_id,
            'category': category,
            'parties': parties,
            'evidence': reasoning,
            'decision': decision,
            'mechanism': mechanism,
            'decider': decider,
            'appeal': appeal,
            'status': 'open',
            'deadline': deadline,
            'created_at': datetime.now(timezone.utc).isoformat()
        }
        save_conflict_state(conflict_state)
        
        # Write to ledger
        write_conflict_ledger(
            conflict_id, category, task_id, parties, reasoning,
            decision, mechanism, decider, 'open', appeal, deadline
        )
        
        # Log priority decision
        log_priority_decision(task_id, title, status, priority_name, priority_level, stalled/3600, next_agent or (assignees[0] if assignees else 'Pi-Bolt'))
        
        print(f"  CONFLICT DETECTED: {conflict_id} [{category}] {task_id} -> {mechanism} [priority: {priority_name}]")
    else:
        # NON-BLOCKING: Default to proceed, deferred ledger entry
        deferred_id = f"deferred-{task_id}-{category}-{int(time.time())}"
        decision = f"DEFERRED (non-blocking): {reasoning}. Default-to-proceed per skill rule 8. Logged for review at standup."
        
        write_conflict_ledger(
            deferred_id, category, task_id, parties, reasoning,
            decision, 'deferred', 'omp', 'deferred', 'none',
            (datetime.now(timezone.utc) + timedelta(seconds=CONFLICT_TTL_SECONDS)).isoformat()
        )
        
        # Log priority decision
        log_priority_decision(task_id, title, status, priority_name, priority_level, stalled/3600, next_agent or (assignees[0] if assignees else 'Pi-Bolt'))
        
        print(f"  DEFERRED CONFLICT: {deferred_id} [{category}] {task_id} (non-blocking) [priority: {priority_name}]")
    
    # Update stall state (dedupe)
    if state_key:
        if state_key not in stall_state:
            stall_state[state_key] = {}
        stall_state[state_key][task_id] = True

# OpenCode fallback (kept for backward compat, but now uses conflict classification)
for item in stalled_tasks:
    task = item['task']
    fm = item['fm']
    is_oc_stalled = item['is_oc_stalled']
    if is_oc_stalled and task['status'] in OPENCODE_FALLBACK:
        # Check if already dispatched OpenCode recently (dedupe)
        oc_key = f'opencode_fallback_{task["status"]}'
        oc_state = stall_state.get(oc_key, {})
        if not oc_state.get(task['task_id']):
            # Classify first
            category, reasoning, parties = classify_conflict(
                task['task_id'], task['status'], task['stalled'], task['assignees'], task['next_agent'], task['thread_id']
            )
            
            # For OpenCode fallback, treat as resource conflict (attention/bandwidth)
            if category != 'resource':
                category = 'resource'
                reasoning = f'{reasoning}; OpenCode fallback triggered as resource allocation'
            
            conflict_id = f"conflict-{task['task_id']}-{category}-opencode-{int(time.time())}"
            decision, mechanism, decider, appeal, deadline = resolve_conflict(
                category, task['task_id'], parties, reasoning, task['thread_id'], task['assignees'], task['next_agent'], task['status']
            )
            
            # Record
            conflict_state = load_conflict_state()
            conflict_state[conflict_id] = {
                'task_id': task['task_id'],
                'thread_id': task['thread_id'],
                'category': category,
                'parties': parties,
                'evidence': reasoning,
                'decision': decision,
                'mechanism': mechanism,
                'decider': decider,
                'appeal': appeal,
                'status': 'open',
                'deadline': deadline,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'opencode_fallback': True
            }
            save_conflict_state(conflict_state)
            
            write_conflict_ledger(
                conflict_id, category, task['task_id'], parties, reasoning,
                decision, mechanism, decider, 'open', appeal, deadline
            )
            
            # Update dedupe state
            if oc_key not in stall_state:
                stall_state[oc_key] = {}
            stall_state[oc_key][task['task_id']] = True
            
            print(f"  OPENCODE FALLBACK (conflict): {conflict_id} [{category}] {task['task_id']}")

# Save updated stall state
save_stall_state(stall_state)

# ─── Other Checks (unchanged) ───

# 6. DETECT UNASSIGNED TASKS
for task in all_tasks:
    if task['status'] in {'proposition', 'planning', 'in-progress', 'verification'} and not task['assignees']:
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='Pi-Bolt',
            content=f'UNASSIGNED TASK: {task["title"]} ({task["task_id"]})\nAuto-assigning by skill + availability.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Auto-assigned unassigned task: {task['task_id']}")

# 7. DETECT BLOCKED TASKS
for task in all_tasks:
    cursor.execute('''
        SELECT content FROM messages WHERE thread = ? AND from_agent = 'system' AND content LIKE '%blocked%'
        ORDER BY created_at DESC LIMIT 1
    ''', (task['task_id'],))
    if cursor.fetchone():
        thread_id = task['task_id']
        module.send_message(
            from_agent='omp',
            to_agent='Operator',
            content=f'BLOCKED TASK: {task["title"]} ({task["task_id"]})\nEscalating to Operator.',
            thread=thread_id,
            priority='high'
        )
        print(f"  Escalated blocked task: {task['task_id']}")

print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] OMP Cron completed")

conn.close()
PYEOF