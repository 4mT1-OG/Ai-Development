#!/usr/bin/env bash
# Agent Cron All - Runs task awareness for all agents
# Consolidates 4 separate cron services into one

set -euo pipefail

cd /home/amti/AiResearch

# Run all agents sequentially to avoid DB contention
for agent in "omp" "Pi" "Pi-Bolt" "Operator"; do
    python3 agent-memory/Active/scripts/agent-cron.py "$agent"
done