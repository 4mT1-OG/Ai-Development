#!/usr/bin/env bash
# Dispatch a task to Pi-Bolt via message queue

set -euo pipefail

TASK_ID="${1:-}"
TASK_TITLE="${2:-}"
TASK_DESCRIPTION="${3:-}"
PRIORITY="${4:-normal}"

if [[ -z "$TASK_ID" || -z "$TASK_TITLE" || -z "$TASK_DESCRIPTION" ]]; then
    echo "Usage: $0 <task_id> <task_title> <description> [priority]"
    exit 1
fi

cd /home/amti/AiResearch/agent-memory/Active/scripts
python3 -c "
import sys
import importlib.util
spec = importlib.util.spec_from_file_location('agent_message_board', '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

msg_id = module.send_message(
    from_agent='omp',
    to_agent='Pi-Bolt',
    content=f'TASK ASSIGNMENT: {TASK_TITLE}\n\nDescription: {TASK_DESCRIPTION}\n\nTask ID: {TASK_ID}\nPriority: {PRIORITY}\n\nPlease execute this task and report progress via message board.',
    thread=f'task-{TASK_ID}',
    priority='high'
)
print(f'Dispatched task {TASK_ID}: {msg_id}')
" TASK_ID="$TASK_ID" TASK_TITLE="$TASK_TITLE" TASK_DESCRIPTION="$TASK_DESCRIPTION" PRIORITY="$PRIORITY"
