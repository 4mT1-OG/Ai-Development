#!/usr/bin/env bash
# Dispatch a task to Pi via the message board (mirror of dispatch-to-pibolt.sh).
#
# Difference from dispatch-to-pibolt.sh: from_agent is REQUIRED (env FROM_AGENT
# or 4th arg) - no silent default, because the board records agent identity
# honestly. Pi's remit per kanban-process (References/processes/kanban-process.md)
# is research/planning: clarify goal, research + evidence, draft plan with
# atomic subtasks, emit plan.ready + evidence pack.
#
# Usage:
#   FROM_AGENT=omp scripts/dispatch-to-pi.sh <task_id> <task_title> <description> [priority] [from_agent]
#   DRY_RUN=1 ...   # print the message payload without sending
#
# Note: this sends the board message only. Creating/moving the task CARD is
# OMP's lane (RACI) - pair this with a card whose next_agent=Pi.
set -euo pipefail

TASK_ID="${1:-}"
TASK_TITLE="${2:-}"
TASK_DESCRIPTION="${3:-}"
PRIORITY="${4:-normal}"
FROM_AGENT="${FROM_AGENT:-${5:-}}"

if [[ -z "$TASK_ID" || -z "$TASK_TITLE" || -z "$TASK_DESCRIPTION" ]]; then
    echo "Usage: FROM_AGENT=<agent> $0 <task_id> <task_title> <description> [priority] [from_agent]" >&2
    exit 1
fi
if [[ -z "$FROM_AGENT" ]]; then
    echo "ERROR: FROM_AGENT is required (no default - board records identity honestly)." >&2
    echo "Example: FROM_AGENT=omp $0 $TASK_ID '$TASK_TITLE' '<description>'" >&2
    exit 1
fi

cd /home/amti/AiResearch/agent-memory/Active/scripts

if [[ "${DRY_RUN:-0}" == "1" ]]; then
    echo "[DRY RUN] would send:"
    echo "  thread=$TASK_ID  from=$FROM_AGENT  to=Pi  priority=$PRIORITY"
    echo "  content: TASK ASSIGNMENT: $TASK_TITLE (id=$TASK_ID) [Pi remit: research/plan -> plan.ready + evidence]"
    exit 0
fi

python3 - "$TASK_ID" "$TASK_TITLE" "$TASK_DESCRIPTION" "$PRIORITY" "$FROM_AGENT" <<'PYEOF'
import sys
import importlib.util

task_id, task_title, task_desc, priority, from_agent = sys.argv[1:6]

spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

msg_id = module.send_message(
    from_agent=from_agent,
    to_agent='Pi',
    content=f'TASK ASSIGNMENT: {task_title}\n\nDescription: {task_desc}\n\nTask ID: {task_id}\nPriority: {priority}\n\n'
            f'Pi remit (kanban-process v4.2): clarify goal -> research + evidence -> draft plan with atomic subtasks '
            f'(each with assignees/next_agent) -> post plan.ready + evidence pack in this thread. '
            f'If blocked, post the blocker (what/why/who/how/when) here instead of going silent.\n\n'
            f'Task thread: thread-{task_id}',
    thread=task_id,
    priority='high' if priority == 'high' else 'normal'
)
print(f'Dispatched task {task_id} to Pi: {msg_id}')
PYEOF