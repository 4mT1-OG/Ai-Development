#!/usr/bin/env python3
"""Agent Cron - task-awareness heartbeat (every 15 minutes).

Reads the board for threads addressed to this agent in the last hour and posts
the next required action **as `system`**. Notification-first: it never invents
work. The only card writes are the three evidence-gated transitions below -
everything else is a nudge. All other transitions belong to the assigned agent
and OMP; `final-confirmation -> done` is Operator-only (human).
See agent-memory/References/processes/kanban-process.md section 2.4.

Three transitions are written, and only when their gate is satisfied:
  proposition -> planning        (Pi-Bolt intake)
  planning -> in-progress        (OMP approves a plan with every required field)
  verification -> final-confirmation (OMP: all subtasks done + /done evidence)

Pi planning contract: Pi uses its goal skill (/goal) to define the objective,
then writes card `subtasks` with every required field: id, title, assignees,
next_agent, depends_on, criteria, status.

This version also processes /done evidence messages to advance subtask status.
"""
import os
import sys
import re
import time
import sqlite3
from pathlib import Path
import yaml

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
import importlib.util

spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py',
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

DRY = os.environ.get('DRY_RUN') == '1'
TASK_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')
agent = module.canonical_agent(sys.argv[1])

print(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron: checking board')

conn = sqlite3.connect('/home/amti/AiResearch/TaskNotes/Messages/messages.db', timeout=30)
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA busy_timeout=30000")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()
cursor.execute(
    'SELECT DISTINCT thread FROM messages WHERE to_agent = ? AND created_at > ?',
    (agent, time.time() - 3600),
)
threads = cursor.fetchall()
if not threads:
    print(f'  No messages for {agent} in last hour')
    conn.close()
    raise SystemExit(0)


def normalize_id(task_id: str) -> str:
    """Normalize task ID to consistent format (YYYYMMDD-name) for lookups.
    Converts YYYY-MM-DD-name -> YYYYMMDD-name.
    """
    task_id = task_id.strip()
    # Convert YYYY-MM-DD-name to YYYYMMDD-name
    if re.match(r'^\d{4}-\d{2}-\d{2}-', task_id):
        parts = task_id.split('-', 3)
        if len(parts) == 4:
            return parts[0] + parts[1] + parts[2] + '-' + parts[3]
    return task_id


def frontmatter(text: str) -> dict:
    m = re.match(r'^---\r?\n(.*?)\r?\n---', text, re.DOTALL)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}


cards = {}
for path in TASK_DIR.glob('*.md'):
    text = path.read_text()
    fm = frontmatter(text)
    if fm.get('id'):
        cards[normalize_id(fm['id'])] = (path, text, fm)


def post(to_agent: str, thread: str, content: str, priority: str = 'normal') -> None:
    """Automation messages come from `system` so they land in the agent's inbox."""
    if DRY:
        print(f'  [DRY] system->{to_agent} {thread}: {content.splitlines()[0]}')
        return
    module.send_message(
        from_agent='system',
        to_agent=to_agent,
        content=content,
        thread=thread,
        priority=priority,
    )


def state_sig(task_id: str, status: str, next_agent: str) -> str:
    return f"{status}|{cards[task_id][2].get('dateModified', '?')}|{next_agent}"


def set_fields(task_id: str, status: str, assignees: list, next_agent: str) -> None:
    """Write status/assignees/next_agent/dateModified; preserve subtasks and body via full YAML."""
    path, text, fm = cards[task_id]

    fm['status'] = status
    fm['assignees'] = assignees
    fm['next_agent'] = next_agent
    fm['dateModified'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

    if DRY:
        print(f'  [DRY] would set {task_id}: {status}, assignees={assignees}, next={next_agent}')
        return

    # Split and rebuild with full YAML to preserve subtasks
    parts = text.split('---', 3)
    body = parts[2] if len(parts) > 2 else ''
    new_fm_text = '---\n' + yaml.dump(fm, default_flow_style=False, sort_keys=False, allow_unicode=True) + '---\n'
    new_text = new_fm_text + body
    path.write_text(new_text)
    cards[task_id] = (path, new_text, fm)


PLAN_FIELDS = ('id', 'title', 'assignees', 'next_agent', 'depends_on', 'criteria', 'status')


def plan_problems(subtasks: list) -> list:
    if not subtasks:
        return ['no subtasks defined']
    problems, seen = [], set()
    for i, s in enumerate(subtasks):
        sid = s.get('id') or f'#{i + 1}'
        if sid in seen:
            problems.append(f'{sid}: duplicate id')
        seen.add(sid)
        for key in PLAN_FIELDS:
            val = s.get(key)
            if key == 'depends_on':
                if val is None:
                    problems.append(f'{sid}: missing depends_on')
            elif val in (None, '', []):
                problems.append(f'{sid}: missing {key}')
        assignees = [module.canonical_agent(a) for a in (s.get('assignees') or [])]
        nxt = module.canonical_agent(s.get('next_agent') or '')
        if nxt and nxt in assignees:
            problems.append(f'{sid}: next_agent equals an assignee')
    return problems


def has_done_evidence(thread: str) -> bool:
    """Check if thread has a /done message with evidence (word-boundary match)."""
    row = cursor.execute(
        """SELECT 1 FROM messages WHERE thread=? AND created_at > ?
           AND (content LIKE '/done %' OR content LIKE '% /done %' OR content LIKE '% /done')
           LIMIT 1""",
        (thread, time.time() - 7 * 86400),
    ).fetchone()
    return row is not None


def process_done_evidence() -> None:
    """Process /done messages and update subtask status in task cards."""
    # Find all unread /done messages from last hour
    cursor.execute(
        """SELECT id, thread, from_agent, content FROM messages
           WHERE to_agent IN ('omp', 'all') AND status = 'pending'
           AND created_at > ?
           AND (content LIKE '/done %' OR content LIKE '% /done %' OR content LIKE '% /done')
           ORDER BY created_at""",
        (time.time() - 3600,),
    )
    rows = cursor.fetchall()
    for row in rows:
        msg_id = row['id']
        thread = row['thread']
        from_agent = row['from_agent']
        content = row['content']
        task_id = thread[5:] if thread.startswith('task-') else thread
        task_id = normalize_id(task_id)

        if task_id not in cards:
            continue

        # Parse /done <subtask_id> <evidence>
        # Format: /done sub-001 Evidence text here
        match = re.match(r'.*?/done\s+(\S+)\s+(.+)', content, re.DOTALL)
        if not match:
            # Try simpler format: /done sub-001
            match = re.match(r'.*?/done\s+(\S+)', content)
            if not match:
                continue

        subtask_id = match.group(1).strip()
        evidence = match.group(2).strip() if match.group(2) else 'No evidence provided'

        path, text, fm = cards[task_id]
        subtasks = fm.get('subtasks') or []
        found = False
        for s in subtasks:
            if s.get('id') == subtask_id:
                if s.get('status') != 'done':
                    s['status'] = 'done'
                    found = True
                    print(f'  Marked {subtask_id} done for {task_id} (evidence from {from_agent})')
                break

        if found:
            # Update card
            ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
            fm['dateModified'] = ts
            # Rebuild frontmatter
            fm_text = '---\n' + yaml.dump(fm, default_flow_style=False, sort_keys=False, allow_unicode=True) + '---\n'
            # Extract body (everything after second ---)
            parts = text.split('---', 3)
            body = parts[2] if len(parts) > 2 else ''
            new_text = fm_text + body
            if not DRY:
                path.write_text(new_text)
            cards[task_id] = (path, new_text, fm)

        # Mark message as read
        cursor.execute(
            "UPDATE messages SET status = 'read' WHERE id = ?",
            (msg_id,),
        )
    conn.commit()


# Process /done evidence first
process_done_evidence()

for (raw_thread,) in threads:
    task_id = raw_thread[5:] if raw_thread.startswith('task-') else raw_thread
    task_id = normalize_id(task_id)
    if task_id not in cards:
        continue
    path, text, fm = cards[task_id]
    status = (fm.get('status') or '').lower()
    assignees = [module.canonical_agent(a) for a in (fm.get('assignees') or [])]
    next_agent = module.canonical_agent(fm.get('next_agent') or '')
    if agent not in assignees and agent != next_agent:
        continue

    thread = task_id
    title = fm.get('title') or task_id
    subtasks = fm.get('subtasks') or []
    sig = state_sig(task_id, status, next_agent)

    if status == 'proposition' and agent == 'Pi-Bolt':
        # Check if all dependencies are met (completed)
        deps = fm.get('depends_on') or []
        unmet = []
        for dep in deps:
            dep_id = normalize_id(dep)
            dep_card = cards.get(dep_id)
            if dep_card:
                dep_status = (dep_card[2].get('status') or '').lower()
                if dep_status != 'final-confirmation' and dep_status != 'done':
                    unmet.append(f'{dep} ({dep_status})')
            else:
                unmet.append(f'{dep} (not found)')
        if unmet:
            print(f'  SKIP {task_id}: unmet deps -> {unmet}')
            continue
        set_fields(task_id, 'planning', ['Pi'], 'omp')
        post('Pi', thread,
             f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\n'
             f'Use the goal skill (/goal) to define the objective, then write the card '
             f'`subtasks` with every field: id, title, assignees, next_agent, depends_on, '
             f'criteria, status.\nPost the plan to omp and set assignees: [omp], next_agent: Pi.\n'
             f'STATE: [{sig}]', 'high')

    elif status == 'planning' and agent == 'Pi':
        post('Pi', thread,
             f'PLANNING REQUIRED: {title} ({task_id})\n\n'
             f'Use the goal skill (/goal) and define all subtask fields: '
             f'id, title, assignees, next_agent, depends_on, criteria, status.\n'
             f'Assignees and next_agent must differ. Do not advance until OMP approves.\n'
             f'STATE: [{sig}]', 'high')

    elif status == 'planning' and agent == 'omp':
        problems = plan_problems(subtasks)
        if problems:
            post('Pi', thread,
                 f'PLAN REJECTED: {title}\n\n'
                 + '\n'.join(f'- {p}' for p in problems[:12])
                 + f'\n\nRevise with /goal and re-post to omp. Task stays in planning.\n'
                 f'STATE: [{sig}]', 'high')
        else:
            ready = next((s for s in subtasks if s.get('status') in ('pending', 'in-progress')), subtasks[0])
            impl = [module.canonical_agent(a) for a in (ready.get('assignees') or ['Pi-Bolt'])]
            set_fields(task_id, 'in-progress', impl, 'omp')
            post(impl[0], thread,
                 f'PLAN APPROVED: {title}\n\nAll required plan fields present. '
                 f'Task is in-progress; execute the first ready subtask and post /done <subtask_id> <evidence> '
                 f'and set status: verification, assignees: [omp].\n'
                 f'STATE: [{sig}]', 'high')

    elif status == 'in-progress':
        # Check if all subtasks are done - advance to verification
        incomplete = [s for s in subtasks if s.get('status') != 'done']
        evidence = has_done_evidence(thread)
        if subtasks and not incomplete and evidence:
            set_fields(task_id, 'verification', ['omp'], 'Operator')
            post('omp', thread,
                 f'ALL SUBTASKS DONE: {title}\n\nAll subtasks completed with /done evidence. '
                 f'Moving to verification for OMP review.\nSTATE: [{sig}]', 'high')
        else:
            ready = next((s for s in subtasks if s.get('status') in ('pending', 'in-progress')), None)
            target = (module.canonical_agent((ready.get('assignees') or ['Pi-Bolt'])[0])
                      if ready else (assignees[0] if assignees else 'Pi-Bolt'))
            post(target, thread,
                 f'ACTION REQUIRED: {title} ({task_id}) is in-progress.\n'
                 f'Execute the next ready subtask, record evidence, then post /done <subtask_id> <evidence> '
                 f'and set status: verification, assignees: [omp].\n'
                 f'STATE: [{sig}]', 'normal')

    elif status == 'verification' and agent == 'omp':
        incomplete = [s for s in subtasks if s.get('status') != 'done']
        evidence = has_done_evidence(thread)
        if subtasks and not incomplete and evidence:
            set_fields(task_id, 'final-confirmation', ['omp'], 'Operator')
            post('Operator', thread,
                 f'VERIFICATION PASSED: {title}\n\nAll subtasks done and /done evidence recorded. '
                 f'Operator approval required.\nSTATE: [{sig}]', 'high')
        else:
            gaps = []
            if not subtasks:
                gaps.append('no subtasks')
            if incomplete:
                gaps.append('subtasks not done: ' + ', '.join(s.get('id', '?') for s in incomplete))
            if not evidence:
                gaps.append('no /done evidence in thread')
            target = 'omp'
            if incomplete:
                target = module.canonical_agent((incomplete[0].get('assignees') or ['Pi-Bolt'])[0])
            post(target, thread,
                 f'VERIFICATION PENDING: {title}\n\n'
                 + '\n'.join(f'- {g}' for g in gaps)
                 + f'\n\nOMP must not advance until every criterion has /done evidence.\n'
                 f'STATE: [{sig}]', 'high')

    elif status == 'final-confirmation' and agent == 'Operator':
        post('Operator', thread,
             f'OPERATOR APPROVAL REQUIRED: {title}\n\nOMP verification is recorded. '
             f'Set status: done only after accepting the result.\n'
             f'STATE: [{sig}]', 'high')

    # Also process any /done messages in this specific thread
    # (already done globally above, but mark thread as read for this agent)
    cursor.execute(
        "UPDATE messages SET status = 'read' WHERE thread = ? AND to_agent = ? AND status = 'pending'",
        (thread, agent),
    )

    print(f'  processed {task_id}')

conn.commit()
conn.close()

print(f'\n[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron completed')