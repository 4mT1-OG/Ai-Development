#!/usr/bin/env bash
set -euo pipefail
cd /home/amti/AiResearch
STATE="AgentMemory/Reports/pibolt-queue-watch.state.json"
LOG="AgentMemory/Reports/pibolt-queue-watch.log"
TS=$(date -u +%Y-%m-%dT%H:%M:%SZ)
NOW_EPOCH=$(date -u +%s)

python3 - <<'PY'
import json, os, re, time
from pathlib import Path
root=Path('.')
state_path=Path('AgentMemory/Reports/pibolt-queue-watch.state.json')
log_path=Path('AgentMemory/Reports/pibolt-queue-watch.log')
now=int(time.time())
ts=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))
state={'backoff_minutes':30,'last_action_epoch':0,'last_run_epoch':0}
if state_path.exists():
    try: state.update(json.loads(state_path.read_text()))
    except Exception: pass
backoff=int(state.get('backoff_minutes',30))
last_action=int(state.get('last_action_epoch',0))

valid={'proposition','planning-research','POF','tasks','validation','final-confirmation','blocked','done'}
actionable=[]
unowned=[]
blocked=[]
for f in sorted((root/'TaskNotes/Tasks').glob('*.md')):
    s=f.read_text()
    def get(k):
        m=re.search(r'(?m)^'+re.escape(k)+r':\s*(.*)$',s)
        return m.group(1).strip() if m else ''
    status=get('status')
    owner=get('owner')
    name=f.name
    if name == 'Pi-Bolt task queue watch.md':
        continue
    if status in {'proposition','planning-research','POF','tasks','validation'}:
        actionable.append(f"{name}:{status}:{owner or 'UNOWNED'}")
        if not owner:
            unowned.append(name)
    if status=='blocked':
        blocked.append(name)

count=len(actionable)
# backoff decision
should_run=True
reason='ok'
if count==0:
    # no actionable items: enforce backoff window
    mins_since = (now-last_action)/60 if last_action else 9999
    if mins_since < backoff:
        should_run=False
        reason=f'skip_backoff_{backoff}m'
    # escalate backoff
    next_backoff = 60 if backoff<=30 else 120
else:
    next_backoff=30
    reason='actionable_found'

if should_run:
    state['last_run_epoch']=now
    state['last_action_epoch']=now
    state['backoff_minutes']=next_backoff
    line=f"{ts} actionable={count} backoff={backoff}m->next={next_backoff}m unowned={len(unowned)} blocked={len(blocked)} files={','.join([a.split(':')[0] for a in actionable]) or '-'}"
    with log_path.open('a') as fh: fh.write(line+'\n')
    print(line)
    if unowned:
        print('UNOWNED:'+','.join(unowned))
else:
    # do not log every skip to avoid flood; log only state change
    state['last_run_epoch']=now
    state['backoff_minutes']=next_backoff
    print(f"{ts} NO_ACTIONABLE backoff={backoff}m skip (mins_since={int((now-last_action)/60) if last_action else 'inf'}) next={next_backoff}m")

state_path.write_text(json.dumps(state, indent=2))
PY
