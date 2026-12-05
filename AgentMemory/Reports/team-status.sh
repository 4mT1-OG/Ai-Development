#!/usr/bin/env bash
# Single task/agent status source: running jobs, per-task progress bar, agent status board.
set -euo pipefail
cd /home/amti/AiResearch

if [ "${1:-}" = "--check" ]; then
python3 - <<'PY'
import re, sys
from pathlib import Path
STAGES = {"proposition","planning","in-progress","verification","final-confirmation","done"}
def get(s,k):
    m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
    return m.group(1).strip().strip('"\'') if m else ''
fails = checked = 0
for f in sorted(Path('TaskNotes/Tasks').glob('*.md')):
    s = f.read_text(); st = get(s,'status')
    if st not in STAGES or st == 'done': continue
    checked += 1
    body = s[s.find('\n---',4):]
    sec = re.search(r'(?ms)^## Progress\s*\n(.*?)(?=\n## |\Z)', body)
    lines = [l.strip() for l in (sec.group(1).splitlines() if sec else []) if l.strip().startswith('-')]
    last_status = ''
    if lines:
        parts = [p.strip() for p in lines[-1].lstrip('- ').split('|')]
        if len(parts) >= 3: last_status = parts[2]
    errs = []
    if not get(s,'progress'): errs.append('missing progress')
    if not lines: errs.append('missing ## Progress')
    elif last_status != st: errs.append(f'last log status "{last_status}" != card "{st}"')
    if errs:
        fails += 1; print(f'FAIL {f.stem}: ' + '; '.join(errs))
    else:
        print(f'ok   {f.stem}')
print(f'\n{checked-fails}/{checked} active cards pass')
sys.exit(1 if fails else 0)
PY
exit $?
fi

echo "== RUNNING =="
pgrep -af '^/home/amti/.pi-bolt/pi-bolt-linux-x64/pi -p|^/home/amti/.pi/agent/bin/pi -p' || echo "none"

echo
echo "== TASKS (ranked) =="
python3 - <<'PY'
import re
from pathlib import Path

STAGES = ["proposition","planning","in-progress","verification","final-confirmation","done"]
rank = {s: i for i, s in enumerate(STAGES)}

def get(s, k):
    m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
    return m.group(1).strip().strip('"\'') if m else ''

rows = []
for f in sorted(Path('TaskNotes/Tasks').glob('*.md')):
    s = f.read_text()
    st = get(s, 'status')
    if st not in rank or st == 'done':
        continue
    rows.append((rank[st], st, get(s, 'owner') or '-', get(s, 'next_agent') or '-',
                 f.stem, get(s, 'progress') or '-', get(s, 'blocked_reason')))

rows.sort()
width = max((len(r[4]) for r in rows), default=10)
for i, st, owner, nxt, title, progress, blocked in rows:
    bar = ''.join('■' if j < i else '▶' if j == i else '·' for j in range(len(STAGES)))
    flag = ' [blocked]' if blocked else ''
    print(f"[{bar}] {st:<18} {owner:<10} {title:<{width}}{flag}  next:{nxt:<10}  {progress}")
PY

echo
echo "== AGENT STATUS (not tasks) =="
python3 - <<'PY'
import re
from pathlib import Path

def get(s, k):
    m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
    return m.group(1).strip().strip('"\'') if m else ''

def cut(v, n=70):
    v = ' '.join(v.split())
    return v if len(v) <= n else v[:n-1] + '…'

for f in sorted(Path('AgentMemory/AgentNotes').glob('*.md')):
    s = f.read_text()
    print(f"{get(s,'agent') or f.stem:<9} {get(s,'state') or '-':<8} "
          f"do: {cut(get(s,'completing') or '-')}")
    if get(s,'current_prompt'): print(f"{'':<18} prompt: {cut(get(s,'current_prompt'),100)}")
    if get(s,'stuck_at') and get(s,'stuck_at') != 'none': print(f"{'':<18} stuck: {cut(get(s,'stuck_at'),100)}")
    if get(s,'needs_help'): print(f"{'':<18} needs: {cut(get(s,'needs_help'),100)}")
PY
