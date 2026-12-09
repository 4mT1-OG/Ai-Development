#!/usr/bin/env bash
# Agent Cron Service - Task Awareness (every 15 minutes)
# Each agent runs this to check message board for their tasks and advance them

set -euo pipefail
AGENT="${1:-}"
if [ -z "$AGENT" ]; then
    echo "Usage: $0 <agent-name>"
    exit 1
fi

cd /home/amti/AiResearch

python3 agent-memory/Active/scripts/agent-cron.py "$AGENT"
