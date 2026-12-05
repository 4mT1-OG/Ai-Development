#!/usr/bin/env bash
# One-line-per-task status bar: stage position, current agent, handoff target.
set -euo pipefail
cd /home/amti/AiResearch

python3 - "${1:-all}" <<'PY'
import re, sys
from pathlib import Path

STAGES = ["proposition","planning","ready-to-dispatch","in-progress","verification","final-confirmation","done"]
rank = {s: i for i, s in enumerate(STAGES)}
limit = None if sys.argv[1] in ("all", "0") else int(sys.argv[1])

def get(s, k):
    m = re.search(r'(?m)^' + re.escape(k) + r':\s*(.*)$', s)
    return m.group(1).strip().strip('"\'') if m else ''

rows = []
for f in sorted(Path('TaskNotes/Tasks').glob('*.md')):
    s = f.read_text()
    status = get(s, 'status')
    if status not in rank or status == 'done':
        continue
    rows.append((rank[status], status, get(s, 'owner') or '-', get(s, 'next_agent') or '-',
                 f.stem, get(s, 'progress') or '-'))

rows.sort()
if limit:
    rows = rows[:limit]

width = max((len(r[4]) for r in rows), default=10)
for i, status, owner, nxt, title, progress in rows:
    bar = ''.join('■' if j < i else '▶' if j == i else '·' for j in range(len(STAGES)))
    print(f"[{bar}] {status:<18} {owner:<10} {title:<{width}}  next:{nxt:<10}  {progress}")
PY
