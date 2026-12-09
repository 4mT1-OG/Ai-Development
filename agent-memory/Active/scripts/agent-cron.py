#!/usr/bin/env python3
"""Agent Cron - task-awareness heartbeat (every 15 minutes).

Reads the board for threads addressed to this agent in the last hour and posts
the next required action **as `system`**, so it lands in that agent's inbox.
It never invents work: everything is either a nudge or a transition whose
gate is satisfied. Only three transitions are ever written, and only when
their gate is satisfied.

See agent-memory/References/processes/kanban-process.md §2.4 for the
notification-first model and the three evidence-gated transitions.
"""
import os
import sys
import re
import time
import sqlite3
from pathlib import Path

sys.path.insert(0, '/home/amti/AiResearch/agent-memory/Active/scripts')
import importlib.util

spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

DRY = os.environ.get('DRY_RUN') == '1' or '--dry-run' in sys.argv
# Vector DB sync (task-4): keep the ChromaDB vector store in sync with
# vault changes (new/changed task cards, message threads, reports, archive
# docs) on every cron run.
try:
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location(
        'vector_sync',
        '/home/amti/AiResearch/agent-memory/Active/scripts/vector-sync.py'
    )
    _vs = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_vs)
    _vs.sync(dry_run=DRY)
except Exception as _e:
    print(f'  vector-sync unavailable: {_e}')
TASK_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')
DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
SCRIPTS_DIR = Path('/home/amti/AiResearch/agent-memory/Active/scripts')

agent = module.canonical_agent(sys.argv[1])

print(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron: checking board')
ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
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

def frontmatter(text):
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        return {}
    try:
        import yaml
        return yaml.safe_load(m.group(1)) or {}
    except Exception:
        return {}

cards = {}
for path in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    text = path.read_text()
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        continue
    try:
        import yaml
        fm = yaml.safe_load(m.group(1)) or {}
    except Exception:
        continue
    if fm.get('id'):
        cards[fm['id']] = (path, fm)

def post(to_agent, thread, content, priority='normal'):
    """Automation messages come from `system` so they land in the agent's inbox."""
    if DRY:
        print(f'  [DRY] system->{to_agent} {thread}: {content.splitlines()[0]}')
        return
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'agent_message_board',
        '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.send_message(
        from_agent='system', to_agent=to_agent, thread=thread,
        content=content, priority=priority,
    )

def state_sig(status, next_agent):
    return f'{status}|{ts}|{next_agent}'

def set_fields(task_id, status, assignees, next_agent):
    """Write only status/assignees/next_agent/dateModified; body untouched."""
    path, fm = cards[task_id]
    text = path.read_text()
    m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)(.*)$', text, re.DOTALL)
    if not m:
        return
    fm_text = m.group(2)
    body = m.group(4)
    block = 'assignees:\n' + ''.join(f'  - {a}\n' for a in assignees)
    fm_text = re.sub(r'(?m)^status:.*$', f'status: {status}', fm_text, count=1)
    fm_text = re.sub(r'(?m)^assignees:[^\n]*\n(?:  - [^\n]*\n)*', block, fm_text, count=1)
    fm_text = re.sub(r'(?m)^next_agent:.*$', f'next_agent: {next_agent}', fm_text, count=1)
    fm_text = re.sub(r'(?m)^dateModified:.*$', f'dateModified: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}', fm_text, count=1)
    if not DRY:
        path.write_text(f'---\n{fm_text}\n---\n{m.group(4)}')
    return fm_text

def post(to_agent, thread, content, priority='normal'):
    if DRY:
        print(f'  [DRY] system->{to_agent} {thread}: {content.splitlines()[0]}')
        return
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'agent_message_board',
        '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.send_message(
        from_agent='system', to_agent=to_agent, thread=thread,
        content=content, priority=priority,
    )

def state_sig(status, next_agent):
    return f'{status}|{ts}|{next_agent}'

def set_fields(task_id, status, assignees, next_agent):
    path, fm = cards[task_id]
    text = path.read_text()
    m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)(.*)$', text, re.DOTALL)
    if not m:
        return
    fm_text = m.group(2)
    block = 'assignees:\n' + ''.join(f'  - {a}\n' for a in assignees)
    fm_text = re.sub(r'(?m)^status:.*$', f'status: {status}', fm_text, count=1)
    fm_text = re.sub(r'(?m)^assignees:[^\n]*\n(?:  - [^\n]*\n)*', 'assignees:\n' + ''.join(f'  - {a}\n' for a in assignees), fm_text, count=1)
    fm_text = re.sub(r'(?m)^next_agent:.*$', f'next_agent: {next_agent}', fm_text, count=1)
    fm_text = re.sub(r'(?m)^dateModified:.*$', f'dateModified: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}', fm_text, count=1)
    if not DRY:
        path.write_text(f'---\n{fm_text}\n---\n{m.group(4)}')
    return fm_text

def frontmatter(text):
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        return {}
    try:
        import yaml
        return yaml.safe_load(m.group(1)) or {}
    except Exception:
        return {}

cards = {}
for path in sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob('*.md')):
    text = path.read_text()
    fm = frontmatter(text)
    if fm.get('id'):
        cards[fm['id']] = (path, fm)

PLAN_FIELDS = ('id', 'title', 'assignees', 'next_agent', 'depends_on', 'criteria', 'status')

def plan_problems(subtasks):
    if not subtasks:
        return ['no subtasks defined']
    problems, seen = [], set()
    for i, s in enumerate(subtasks):
        sid = s.get('id') or f'#{i+1}'
        if sid in seen:
            problems.append(f'{sid}: duplicate id')
        seen.add(sid)
        for key in ('id', 'title', 'assignees', 'next_agent', 'depends_on', 'criteria', 'status'):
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

def has_done_evidence(thread):
    row = cursor.execute(
        "SELECT 1 FROM messages WHERE thread=? AND created_at > ? "
        "AND (content LIKE '%/done%' OR content LIKE '%EVIDENCE:%' OR content LIKE '%Evidence:%') "
        "LIMIT 1",
        (thread, time.time() - 7 * 86400),
    ).fetchone()
    return row is not None

# ---------- main loop ----------
DRY = os.environ.get('DRY_RUN') == '1' or '--dry-run' in sys.argv

for (raw_thread,) in threads:
    task_id = raw_thread[5:] if raw_thread.startswith('task-') else raw_thread
    if task_id not in cards:
        continue
    path, fm = cards[task_id]
    status = (fm.get('status') or '').lower()
    assignees = [module.canonical_agent(a) for a in (fm.get('assignees') or [])]
    next_agent = module.canonical_agent(fm.get('next_agent') or '')
    if agent not in assignees and agent != next_agent:
        continue

    thread = task_id  # DB stores threads without 'task-' prefix (canonical_thread strips it)
    title = fm.get('title') or task_id
    subtasks = fm.get('subtasks') or []
    sig = f'{status}|{fm.get("dateModified", "?")}|{next_agent}'
    print(f'  {task_id} | {status} | assignees={assignees} | next={next_agent}')

    # GATE 1: proposition -> planning (Pi-Bolt intake)
    if status == 'proposition' and agent == 'Pi-Bolt':
        set_fields(task_id, 'planning', ['Pi'], 'omp')
        post('Pi', 'task-' + task_id,
             f'TASK READY FOR PLANNING: {title}\n\nTask ID: {task_id}\n'
             f'Use the goal skill (/goal) to define the objective, then write the card '
             f'`subtasks` with every field: id, title, assignees, next_agent, depends_on, '
             f'criteria, status.\nPost the plan to omp and set assignees: [omp], next_agent: Pi.\n'
             f'STATE: [{status}|{ts}|omp]', 'high')

    # GATE 2: planning -> in-progress (OMP approval)
    elif status == 'planning' and agent == 'omp':
        problems = []
        subtasks = fm.get('subtasks') or []
        if not subtasks:
            problems.append('no subtasks defined')
        else:
            seen = set()
            for i, s in enumerate(subtasks):
                sid = s.get('id') or f'#{i+1}'
                if sid in seen:
                    problems.append(f'{sid}: duplicate id')
                for key in ('id', 'title', 'assignees', 'next_agent', 'criteria', 'status'):
                    val = s.get(key)
                    if val in (None, '', []):
                        problems.append(f'{sid}: missing {key}')
                # depends_on can be empty list (no deps) - only error if missing entirely
                if 'depends_on' not in s or s.get('depends_on') is None:
                    problems.append(f'{sid}: missing depends_on')
                ass = [module.canonical_agent(a) for a in (s.get('assignees') or [])]
                nxt = module.canonical_agent(s.get('next_agent') or '')
                if nxt and nxt in ass:
                    problems.append(f'{sid}: next_agent equals an assignee')
        if problems:
            post('Pi', 'task-' + task_id,
                 f'PLAN REJECTED: {title}\n\n' + '\n'.join(f'- {p}' for p in problems[:12]) +
                 f'\n\nRevise with /goal and re-post to omp. Task stays in planning.\n'
                 f'STATE: [planning|{ts}|Pi]', 'high')
        else:
            ready = next((s for s in subtasks if s.get('status') in ('pending', 'in-progress')), subtasks[0])
            impl = [module.canonical_agent(a) for a in (ready.get('assignees') or ['Pi-Bolt'])]
            # write transition
            task_path = sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob(f'{task_id}.md'))[0]
            text = task_path.read_text()
            m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)(.*)$', text, re.DOTALL)
            if m:
                fm_text = m.group(2)
                fm_text = re.sub(r'(?m)^status:.*$', 'status: in-progress', fm_text, count=1)
                fm_text = re.sub(r'(?m)^assignees:[^\n]*\n(?:  - [^\n]*\n)*', 'assignees:\n' + ''.join(f'  - {a}\n' for a in impl), fm_text, count=1)
                fm_text = re.sub(r'(?m)^next_agent:.*$', 'next_agent: omp', fm_text, count=1)
                fm_text = re.sub(r'(?m)^dateModified:.*$', f'dateModified: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}', fm_text, count=1)
                task_path = sorted(Path('/home/amti/AiResearch/TaskNotes/Tasks').glob(f'{task_id}.md'))[0]
                task_path.write_text(f'---\n{fm_text}\n---\n{m.group(4)}')
            post(impl[0], 'task-' + task_id,
                 f'PLAN APPROVED: {title}\n\nAll required plan fields present. '
                 f'Task is in-progress; execute the first ready subtask and post /done with evidence.\n'
                 f'STATE: [in-progress|{ts}|omp]', 'high')

    elif status == 'planning' and agent == 'Pi':
        post('Pi', 'task-' + task_id,
             f'PLANNING REQUIRED: {title} ({task_id})\n\n'
             f'Use the goal skill (/goal) and define all subtask fields: '
             f'id, title, assignees, next_agent, depends_on, criteria, status.\n'
             f'Assignees and next_agent must differ. Do not advance until OMP approves.\n'
             f'STATE: [planning|{ts}|omp]', 'high')

    elif status == 'in-progress':
        subtasks = fm.get('subtasks') or []
        ready = next((s for s in subtasks if s.get('status') in ('pending', 'in-progress')), None)
        target = module.canonical_agent((ready.get('assignees') or ['Pi-Bolt'])[0]) if ready else (assignees[0] if assignees else 'Pi-Bolt')
        post(target, 'task-' + task_id,
             f'ACTION REQUIRED: {title} ({task_id}) is in-progress.\n'
             f'Execute the next ready subtask, record evidence, then post /done <evidence> '
             f'and set status: verification, assignees: [omp].\n'
             f'STATE: [{status}|{ts}|{next_agent}]', 'normal')

    elif status == 'verification' and agent == 'omp':
        subtasks = fm.get('subtasks') or []
        incomplete = [s for s in fm.get('subtasks') or [] if s.get('status') != 'done']
        evidence = False
        row = cursor.execute(
            "SELECT 1 FROM messages WHERE thread=? AND created_at > ? "
            "AND (content LIKE '%/done%' OR content LIKE '%EVIDENCE:%' OR content LIKE '%Evidence:%') "
            "LIMIT 1",
            (task_id, time.time() - 7 * 86400),
        ).fetchone()
        if row:
            evidence = True
        if fm.get('subtasks') and not incomplete and evidence:
            text = path.read_text()
            m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)(.*)$', text, re.DOTALL)
            if m:
                fm_text = m.group(2)
                fm_text = re.sub(r'(?m)^status:.*$', 'status: final-confirmation', fm_text, count=1)
                fm_text = re.sub(r'(?m)^assignees:[^\n]*\n(?:  - [^\n]*\n)*', 'assignees:\n  - omp\n', fm_text, count=1)
                fm_text = re.sub(r'(?m)^next_agent:.*$', 'next_agent: Operator', fm_text, count=1)
                fm_text = re.sub(r'(?m)^dateModified:.*$', f'dateModified: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}', fm_text, count=1)
                path.write_text(f'---\n{fm_text}\n---\n{m.group(4)}')
            post('Operator', 'task-' + task_id,
                 f'VERIFICATION PASSED: {title}\n\nAll subtasks done and /done evidence recorded. '
                 f'Operator approval required.\nSTATE: [final-confirmation|{ts}|Operator]', 'high')
        else:
            gaps = []
            if not fm.get('subtasks'):
                gaps.append('no subtasks')
            incomplete = [s for s in fm.get('subtasks') or [] if s.get('status') != 'done']
            if incomplete:
                gaps.append('subtasks not done: ' + ', '.join(s.get('id', '?') for s in incomplete))
            row = cursor.execute(
                "SELECT 1 FROM messages WHERE thread=? AND created_at > ? "
                "AND (content LIKE '%/done%' OR content LIKE '%EVIDENCE:%' OR content LIKE '%Evidence:%') "
                "LIMIT 1",
                (f'task-{task_id}', time.time() - 7 * 86400),
            ).fetchone()
            if not row:
                gaps.append('no /done evidence in thread')
            target = 'omp'
            if incomplete:
                target = module.canonical_agent((incomplete[0].get('assignees') or ['Pi-Bolt'])[0])
            post(target, 'task-' + task_id,
                 f'VERIFICATION PENDING: {title}\n\n' + '\n'.join(f'- {g}' for g in gaps) +
                 f'\n\nOMP must not advance until every criterion has /done evidence.\n'
                 f'STATE: [verification|{ts}|omp]', 'high')

    elif status == 'final-confirmation' and agent == 'Operator':
        # Check for /done evidence from Operator
        row = cursor.execute(
            "SELECT 1 FROM messages WHERE thread=? AND from_agent='Operator' AND created_at > ? "
            "AND (content LIKE '%/done%' OR content LIKE '%EVIDENCE:%' OR content LIKE '%Evidence:%') "
            "LIMIT 1",
            (task_id, time.time() - 7 * 86400),
        ).fetchone()
        if row:
            # write transition to done
            text = path.read_text()
            m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)(.*)$', text, re.DOTALL)
            if m:
                fm_text = m.group(2)
                fm_text = re.sub(r'(?m)^status:.*$', 'status: done', fm_text, count=1)
                fm_text = re.sub(r'(?m)^dateModified:.*$', f'dateModified: {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}', fm_text, count=1)
                path.write_text(f'---\n{fm_text}\n---\n{m.group(4)}')
            post('omp', 'task-' + task_id,
                 f'TASK COMPLETED: {title}\n\nOperator approved. Task moved to done.\n'
                 f'STATE: [done|{ts}|omp]', 'high')
        else:
            post('Operator', 'task-' + task_id,
                 f'OPERATOR APPROVAL REQUIRED: {title}\n\nOMP verification is recorded. '
                 f'Set status: done only after accepting the result.\n'
                 f'STATE: [final-confirmation|{ts}|Operator]', 'high')
    print(f'  processed {task_id}')

print(f'\n[{time.strftime("%Y-%m-%d %H:%M:%S")}] {agent} Cron completed')
conn.close()