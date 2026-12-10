#!/usr/bin/env python3
"""Central configuration for agent-memory scripts.
All paths derived from VAULT_ROOT to avoid hardcoding.
Override VAULT_ROOT via AGENT_MEMORY_VAULT env var."""
import os
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("AGENT_MEMORY_VAULT", "/home/amti/AiResearch"))
AGENT_MEMORY_DIR = VAULT_ROOT / "agent-memory"
ACTIVE_DIR = AGENT_MEMORY_DIR / "Active"
SCRIPTS_DIR = ACTIVE_DIR / "scripts"
MESSAGES_DIR = VAULT_ROOT / "TaskNotes" / "Messages"
TASKS_DIR = VAULT_ROOT / "TaskNotes" / "Tasks"
REFERENCES_DIR = AGENT_MEMORY_DIR / "References"
PROJECT_DIR = ACTIVE_DIR / "project"

# Database paths
MESSAGES_DB = MESSAGES_DIR / "messages.db"

# SDD paths
SDD_SCRIPTS_DIR = REFERENCES_DIR / "skills" / "OMP" / "subagent-driven-development" / "scripts"
PLANS_DIR = VAULT_ROOT / "AgentMemory" / "Plans"

# Paths (canonical sources)
DB_PATH = MESSAGES_DB
TASK_DIR = TASKS_DIR
REGISTRY_PATH = PROJECT_DIR / "REGISTRY_PATH"
LEDGER_PATH = ACTIVE_DIR / "ledger.md"

# Agent aliases
AGENT_ALIASES = {
    "omp": "omp",
    "pi": "Pi",
    "pi-bolt": "Pi-Bolt",
    "operator": "Operator",
}

if __name__ == "__main__":
    print(f"VAULT_ROOT: {VAULT_ROOT}")
    print(f"TASKS_DIR: {TASKS_DIR}")
    print(f"DB_PATH: {DB_PATH}")
    print(f"SCRIPTS_DIR: {SCRIPTS_DIR}")
