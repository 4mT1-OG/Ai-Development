#!/usr/bin/env bash
# Team Status Dashboard - Agent health monitoring for OMP team
# Shows per-agent queue depth, idle time, blocked tasks, last activity
# Part of Agent Teamwork Project SC-03

set -euo pipefail

VAULT="/home/amti/AiResearch"
DB_PATH="$VAULT/TaskNotes/Messages/messages.db"
TASKS_DIR="$VAULT/TaskNotes/Tasks"
SCRIPTS_DIR="$VAULT/agent-memory/Active/scripts"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
# Markdown is source of truth; rebuild SQLite cache from markdown before querying
python3 "$SCRIPTS_DIR/agent-message-board.py" export >/dev/null 2>&1 || true

echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}           OMP AGENT TEAM - HEALTH DASHBOARD${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo "Generated: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo ""

# Check running processes
echo -e "${BLUE}▶ RUNNING AGENT PROCESSES${NC}"
echo "──────────────────────────────────────────────────────────────"

# Check OMP
if pgrep -f "omp.*worker" >/dev/null 2>&1; then
    echo -e "  ${GREEN}●${NC} OMP Orchestrator: ${GREEN}RUNNING${NC} (daemon)"
elif pgrep -f "omp " >/dev/null 2>&1; then
    echo -e "  ${GREEN}●${NC} OMP Orchestrator: ${GREEN}RUNNING${NC}"
else
    echo -e "  ${RED}●${NC} OMP Orchestrator: ${RED}NOT RUNNING${NC}"
fi

# Check Pi
PI_COUNT=$(pgrep -c "^\s*[0-9]+\s+pi$" /proc/*/comm 2>/dev/null || ps aux | grep -c "^\s*amti.*\s+pi$" || echo 0)
if ps aux | grep -E "^\s*amti.*\s+pi($|\s)" | grep -v grep | grep -v "pi-bolt" >/dev/null 2>&1; then
    echo -e "  ${GREEN}●${NC} Pi Agent: ${GREEN}RUNNING${NC}"
else
    echo -e "  ${RED}●${NC} Pi Agent: ${RED}NOT RUNNING${NC}"
fi

# Check Pi-Bolt
if ps aux | grep -E "pi-bolt.*pi($|\s)" | grep -v grep >/dev/null 2>&1; then
    echo -e "  ${GREEN}●${NC} Pi-Bolt Agent: ${GREEN}RUNNING${NC}"
else
    echo -e "  ${RED}●${NC} Pi-Bolt Agent: ${RED}NOT RUNNING${NC}"
fi

# Check cron services
echo ""
echo -e "${BLUE}▶ CRON SERVICES (systemd timers)${NC}"
echo "──────────────────────────────────────────────────────────────"
for timer in omp-agent-cron pi-agent-cron pibolt-agent-cron operator-agent-cron pibolt-kanban-scanner task-handover-daemon; do
    if systemctl --user is-active "${timer}.timer" >/dev/null 2>&1; then
        STATUS="${GREEN}ACTIVE${NC}"
    elif systemctl --user is-enabled "${timer}.timer" >/dev/null 2>&1; then
        STATUS="${YELLOW}ENABLED${NC}"
    else
        STATUS="${RED}INACTIVE${NC}"
    fi
    echo -e "  ${timer}.timer: ${STATUS}"
done

# Agent task assignments from task cards
echo ""
echo -e "${BLUE}▶ CURRENT TASK ASSIGNMENTS${NC}"
echo "──────────────────────────────────────────────────────────────"

python3 << 'PYEOF'
import sqlite3
import re
from pathlib import Path
import sys
import time

TASKS_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')
DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')

# Parse task cards for assignments
assignments = {'Pi': [], 'Pi-Bolt': [], 'omp': [], 'OMP': [], 'Operator': []}

for path in sorted(TASKS_DIR.glob('*.md')):
    text = path.read_text()
    # Extract frontmatter
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        continue
    fm = m.group(1)
    
    # Get task ID
    id_match = re.search(r'(?m)^id:\s*(.*)$', fm)
    task_id = id_match.group(1).strip() if id_match else path.stem
    
    # Get status
    status_match = re.search(r'(?m)^status:\s*(.*)$', fm)
    status = status_match.group(1).strip() if status_match else 'unknown'
    
    # Get assignees
    assignees = []
    for line in fm.split('\n'):
        if re.match(r'^\s*-\s*(Pi|Pi-Bolt|omp|OMP|Operator)\s*$', line):
            assignees.append(line.strip().lstrip('- '))
    
    # Also check inline assignees
    assignees_match = re.search(r'(?m)^assignees:\s*\[(.*?)\]', fm)
    if assignees_match:
        for a in assignees_match.group(1).split(','):
            a = a.strip().strip('"\'')
            if a and a not in assignees:
                assignees.append(a)
    
    for agent in assignees:
        if agent in assignments:
            assignments[agent].append({'id': task_id, 'status': status, 'path': path.name})

# Print assignments
for agent in ['OMP', 'omp', 'Pi', 'Pi-Bolt', 'Operator']:
    tasks = assignments.get(agent, [])
    if tasks:
        print(f"  {agent}: {len(tasks)} task(s)")
        for t in tasks:
            status_color = '\033[0;32m' if t['status'] in ('in-progress', 'done') else '\033[1;33m' if t['status'] in ('planning', 'verification') else '\033[0;34m'
            print(f"    - {t['id']} [{status_color}{t['status']}\033[0m]")
    else:
        print(f"  {agent}: No active assignments")

# Get recent message board activity
print()
print("▶ RECENT MESSAGE BOARD ACTIVITY (last 30 min)")
print("──────────────────────────────────────────────────────────────")

conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
cursor = conn.cursor()
cutoff = time.time() - 1800  # 30 minutes

cursor.execute("""
    SELECT from_agent, to_agent, thread, substr(content, 1, 80), created_at
    FROM messages 
    WHERE created_at > ?
    AND (from_agent IN ('omp', 'OMP', 'Pi', 'Pi-Bolt', 'Operator', 'system') 
         OR to_agent IN ('omp', 'OMP', 'Pi', 'Pi-Bolt', 'Operator'))
    ORDER BY created_at DESC LIMIT 20
""", (cutoff,))

for row in cursor.fetchall():
    from_a, to_a, thread, content, ts = row
    ts_str = time.strftime('%H:%M:%S', time.gmtime(ts))
    print(f"  [{ts_str}] {from_a} → {to_a} | {thread}")
    print(f"      {content}...")

conn.close()
PYEOF

# Agent heartbeat / idle time
echo ""
echo -e "${BLUE}▶ AGENT HEARTBEAT / IDLE TIME${NC}"
echo "──────────────────────────────────────────────────────────────"

python3 << 'PYEOF'
import sqlite3
import time
from pathlib import Path

DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
cursor = conn.cursor()

agents = ['omp', 'OMP', 'Pi', 'Pi-Bolt', 'Operator']
now = time.time()

for agent in agents:
    # Last message sent BY agent
    cursor.execute("""
        SELECT MAX(created_at) FROM messages WHERE from_agent = ?
    """, (agent,))
    last_sent = cursor.fetchone()[0]
    
    # Last message TO agent
    cursor.execute("""
        SELECT MAX(created_at) FROM messages WHERE to_agent = ?
    """, (agent,))
    last_received = cursor.fetchone()[0]
    
    last_activity = max(filter(None, [last_sent, last_received])) if (last_sent or last_received) else None
    
    if last_activity:
        idle_seconds = now - last_activity
        if idle_seconds < 60:
            status = f"\033[0;32m{idle_seconds:.0f}s ago\033[0m"
        elif idle_seconds < 300:
            status = f"\033[1;33m{idle_seconds/60:.1f}m ago\033[0m"
        else:
            status = f"\033[0;31m{idle_seconds/60:.1f}m ago\033[0m"
        print(f"  {agent}: Last activity {status}")
    else:
        print(f"  {agent}: \033[0;31mNo activity recorded\033[0m")

conn.close()
PYEOF

# Blocked tasks
echo ""
echo -e "${BLUE}▶ BLOCKED TASKS${NC}"
echo "──────────────────────────────────────────────────────────────"

python3 << 'PYEOF'
import sqlite3
import time
from pathlib import Path
DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
cursor = conn.cursor()

# Find tasks with BLOCKED or escalation messages
cursor.execute("""
    SELECT thread, from_agent, content, created_at
    FROM messages 
    WHERE (content LIKE '%BLOCKED%' OR content LIKE '%ESCALAT%' OR content LIKE '%blocked%')
    AND created_at > (SELECT MAX(created_at) FROM messages) - 86400
    ORDER BY created_at DESC LIMIT 10
""")

blocked = cursor.fetchall()
if blocked:
    for row in blocked:
        thread, from_a, content, ts = row
        ts_str = time.strftime('%Y-%m-%d %H:%M', time.gmtime(ts))
        print(f"  [{ts_str}] {from_a} | {thread}")
        print(f"      {content[:120]}...")
else:
    print(f"  \033[0;32mNo blocked tasks in last 24h\033[0m")

conn.close()
PYEOF

# Queue depth (pending messages per agent)
echo ""
echo -e "${BLUE}▶ MESSAGE QUEUE DEPTH${NC}"
echo "──────────────────────────────────────────────────────────────"

python3 << 'PYEOF'
import sqlite3
from pathlib import Path

DB_PATH = Path('/home/amti/AiResearch/TaskNotes/Messages/messages.db')
conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)
cursor = conn.cursor()

agents = ['omp', 'OMP', 'Pi', 'Pi-Bolt', 'Operator']

for agent in agents:
    cursor.execute("""
        SELECT COUNT(*) FROM messages 
        WHERE to_agent = ? AND status = 'pending'
    """, (agent,))
    count = cursor.fetchone()[0]
    if count > 10:
        status = f"\033[0;31m{count} pending\033[0m"
    elif count > 0:
        status = f"\033[1;33m{count} pending\033[0m"
    else:
        status = f"\033[0;32mclear\033[0m"
    print(f"  {agent}: {status}")

conn.close()
PYEOF

# Kanban board health
echo ""
echo -e "${BLUE}▶ KANBAN BOARD HEALTH${NC}"
echo "──────────────────────────────────────────────────────────────"

python3 << 'PYEOF'
import re
from pathlib import Path

TASKS_DIR = Path('/home/amti/AiResearch/TaskNotes/Tasks')
status_counts = {}

for path in sorted(TASKS_DIR.glob('*.md')):
    text = path.read_text()
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        continue
    fm = m.group(1)
    status_match = re.search(r'(?m)^status:\s*(.*)$', fm)
    if status_match:
        status = status_match.group(1).strip()
        status_counts[status] = status_counts.get(status, 0) + 1

# Print in kanban order
for status in ['proposition', 'planning', 'in-progress', 'verification', 'final-confirmation', 'done']:
    count = status_counts.get(status, 0)
    print(f"  {status}: {count}")

# Assignee distribution
print()
print("  Open tasks by assignee:")
assign_counts = {'Pi': 0, 'Pi-Bolt': 0, 'OMP': 0, 'omp': 0, 'Operator': 0}
for path in sorted(TASKS_DIR.glob('*.md')):
    text = path.read_text()
    m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not m:
        continue
    fm = m.group(1)
    status_match = re.search(r'(?m)^status:\s*(.*)$', fm)
    status = status_match.group(1).strip() if status_match else ''
    if status in ('proposition', 'planning', 'in-progress', 'verification', 'final-confirmation'):
        for line in fm.split('\n'):
            if re.match(r'^\s*-\s*(Pi|Pi-Bolt|omp|OMP|Operator)\s*$', line):
                agent = line.strip().lstrip('- ')
                if agent in assign_counts:
                    assign_counts[agent] += 1

for agent, count in assign_counts.items():
    if count > 0:
        print(f"    {agent}: {count}")

PYEOF

echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}  AGENT STATUS SUMMARY${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

# Final summary
python3 << 'PYEOF'
import subprocess

# Check if agents are assisting OMP
pi_running = subprocess.run(['pgrep', '-f', '^pi$'], capture_output=True).returncode == 0 or \
             subprocess.run(['ps', 'aux'], capture_output=True, text=True).stdout.count(' pi ') > 0

pibolt_running = subprocess.run(['pgrep', '-f', 'pi-bolt'], capture_output=True).returncode == 0 or \
                 'pi-bolt' in subprocess.run(['ps', 'aux'], capture_output=True, text=True).stdout

omp_running = subprocess.run(['pgrep', '-f', 'omp'], capture_output=True).returncode == 0

print("  Pi:         " + ("Assisting OMP with task execution and verification" if pi_running else "NOT ASSISTING"))
print("  Pi-Bolt:    " + ("Assisting OMP with task execution and verification" if pibolt_running else "NOT ASSISTING"))
print("  OMP:        " + ("Orchestrating" if omp_running else "NOT RUNNING"))
PYEOF

echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"