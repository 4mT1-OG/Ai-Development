---
title: Common Variables for Process Documents
date: 2026-12-09
status: active
owner: omp
version: 1.0
---

# Common Variables for Process Documents

This file defines canonical paths and variables used across all process documents in `agent-memory/References/processes/`. 

**Usage:** Include at the top of each process document:

```bash
source agent-memory/References/processes/common-variables.md
```

Or in bash scripts:

```bash
VAULT="/home/amti/AiResearch"
source "$VAULT/agent-memory/References/processes/common-variables.sh"
```

---

## Core Vault Paths

```bash
# Root vault directory (git work tree)
VAULT="/home/amti/AiResearch"

# Legacy vault (retired; read-only reference)
LEGACY_VAULT="/home/amti/Hesa"
```

## Agent Memory Structure

```bash
# Agent memory root
AGENT_MEMORY="$VAULT/agent-memory"

# Active work
ACTIVE_PROPOSALS="$AGENT_MEMORY/Active/proposals"
ACTIVE_SESSIONS="$AGENT_MEMORY/Active/sessions"
ACTIVE_TASKS="$AGENT_MEMORY/Active/tasks"

# Archive
ARCHIVE_PROPOSALS="$AGENT_MEMORY/Archive/proposals"
ARCHIVE_REPORTS="$AGENT_MEMORY/Archive/reports"
ARCHIVE_TASKS="$AGENT_MEMORY/Archive/tasks"
ARCHIVE_SKILLS="$AGENT_MEMORY/Archive/skill-vendor-backups"

# References (canonical specs)
REFERENCES="$AGENT_MEMORY/References"
REFERENCES_PROCESSES="$REFERENCES/processes"
REFERENCES_SKILLS="$REFERENCES/skills"
REFERENCES_SKILLS_INDEX="$REFERENCES_SKILLS/index.md"

# Task board (TaskNotes Kanban)
TASK_BOARD="$VAULT/TaskNotes/Tasks"

# Message board (SQLite + Markdown)
MESSAGE_DB="$VAULT/TaskNotes/Messages/messages.db"
MESSAGE_DIR="$VAULT/TaskNotes/Messages"
```

## Agent Configurations

```bash
# Antigravity CLI
ANTIGRAVITY_CLI_CONFIG="$HOME/.gemini/antigravity-cli"
ANTIGRAVITY_SETTINGS="$ANTIGRAVITY_CLI_CONFIG/settings.json"
ANTIGRAVITY_CONFIG="$HOME/.gemini/config"
ANTIGRAVITY_AGENTS="$ANTIGRAVITY_CONFIG/AGENTS.md"
ANTIGRAVITY_SKILLS_JSON="$ANTIGRAVITY_CONFIG/skills.json"

# OMP
OMP_CONFIG="$HOME/.omp"
OMP_AGENTS="$OMP_CONFIG/AGENTS.md"
OMP_SKILLS="$OMP_CONFIG/agent/skills"

# Pi
PI_CONFIG="$HOME/.pi/agent"
PI_SETTINGS="$PI_CONFIG/settings.json"

# Pi-Bolt
PI_BOLT_CONFIG="$HOME/.pi-bolt/agent"
PI_BOLT_SETTINGS="$PI_BOLT_CONFIG/settings.json"
PI_BOLT_EXTENSIONS="$PI_BOLT_CONFIG/extensions"

# llama.cpp router
LLAMA_ROUTER_URL="http://127.0.0.1:9931"
LLAMA_ROUTER_HEALTH="$LLAMA_ROUTER_URL/health"
```

## Systemd Services & Timers

```bash
# Core services
SERVICE_VAULT_WATCH="vault-watch.service"
SERVICE_LLAMA_ROUTER="llama-router.service"
SERVICE_N8N="n8n.service"

# Agent cron timers (15 min)
TIMER_PI_CRON="pi-cron.timer"
TIMER_PI_BOLT_CRON="pi_bolt-cron.timer"
TIMER_OMP_CRON="omp-cron.timer"
TIMER_OPERATOR_CRON="operator-cron.timer"

# Handover daemon (5 min)
TIMER_TASK_HANDOVER="task-handover-daemon.timer"

# Pi-Bolt scanner (30 min)
TIMER_PIBOLT_SCANNER="pibolt-kanban-scanner.timer"
```

## Common Functions (for bash scripts)

```bash
# Normalize task ID: YYYY-MM-DD-name -> YYYYMMDD-name
normalize_id() {
    local task_id="$1"
    if [[ "$task_id" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}- ]]; then
        # Convert YYYY-MM-DD-name to YYYYMMDD-name
        IFS='-' read -r y m d rest <<< "$task_id"
        echo "${y}${m}${d}-${rest}"
    else
        echo "$task_id"
    fi
}

# Canonical thread ID: task-<id>
canonical_thread() {
    local thread="$1"
    thread="${thread#task-}"
    echo "task-${thread}"
}

# Canonical agent name
canonical_agent() {
    local name="${1,,}"  # lowercase
    case "$name" in
        operator) echo "Operator" ;;
        omp-bolt|pi-bolt) echo "Pi-Bolt" ;;
        antigravity|agy) echo "Antigravity" ;;
        *) echo "${name^}" ;;  # capitalize first letter
    esac
}

# Check if systemd unit is active
is_active() {
    systemctl --user is-active "$1" >/dev/null 2>&1
}

# Check if systemd unit is enabled
is_enabled() {
    systemctl --user is-enabled "$1" >/dev/null 2>&1
}
```

## Message Board Constants

```bash
# Message board paths
MESSAGE_DB="$VAULT/TaskNotes/Messages/messages.db"
MESSAGE_DIR="$VAULT/TaskNotes/Messages"

# Deduplication window (seconds)
DEDUPE_WINDOW=1800  # 30 minutes

# Message statuses
MSG_STATUS_PENDING="pending"
MSG_STATUS_READ="read"
MSG_STATUS_DUPLICATE="duplicate"

# Agent aliases for canonicalization
declare -A AGENT_ALIASES=(
    ["operator"]="Operator"
    ["omp-bolt"]="Pi-Bolt"
    ["pi-bolt"]="Pi-Bolt"
    ["antigravity"]="Antigravity"
    ["agy"]="Antigravity"
)
```

## Git & Backup

```bash
# Vault git repo
VAULT_GIT_DIR="$VAULT/.git"

# Backup location
BACKUP_DIR="/home/amti/backups"

# Obsidian git plugin (hourly while Obsidian open)
OBSIDIAN_GIT_PLUGIN="obsidian-git"
```

## Task Card Required Fields

```bash
# Required frontmatter fields for task cards
TASK_REQUIRED_FIELDS=(
    "id"
    "title"
    "status"
    "priority"
    "projects"
    "assignees"
    "next_agent"
    "tags"
    "dateCreated"
    "dateModified"
)

# Optional fields
TASK_OPTIONAL_FIELDS=(
    "depends_on"
    "blocks"
    "subtasks"
    "startedAt"
    "completedAt"
)

# Valid task statuses
TASK_STATUSES=(
    "proposition"
    "planning"
    "in-progress"
    "verification"
    "final-confirmation"
    "done"
)

# Valid priorities
TASK_PRIORITIES=("high" "normal" "low")
```

## Subtask Required Fields

```bash
SUBTASK_REQUIRED_FIELDS=(
    "id"
    "title"
    "assignees"
    "next_agent"
    "depends_on"
    "criteria"
    "status"
)
```

## Message Board Constants

```bash
# Thread format
THREAD_PREFIX="task-"

# Deduplication window
DEDUPE_WINDOW=1800  # 30 minutes

# Message statuses
MSG_STATUS_PENDING="pending"
MSG_STATUS_READ="read"
MSG_STATUS_DUPLICATE="duplicate"
```

---

## Usage Examples

### In a process document (markdown):

```bash
```bash
source agent-memory/References/processes/common-variables.md
# Now $VAULT, $TASK_BOARD, $MESSAGE_DB, etc. are available
```
```

### In a bash script:

```bash
#!/usr/bin/env bash
VAULT="/home/amti/AiResearch"
source "$VAULT/agent-memory/References/processes/common-variables.sh"
# Now all variables and functions available
```

### In Python:

```python
import os
VAULT = os.environ.get("VAULT", "/home/amti/AiResearch")
TASK_BOARD = os.path.join(VAULT, "TaskNotes", "Tasks")
MESSAGE_DB = os.path.join(VAULT, "TaskNotes", "Messages", "messages.db")
```

---

## Maintenance

- Update this file when paths change
- Keep in sync with `drift-audit.md` canonical topology
- Run drift audit after changes: `bash agent-memory/References/processes/drift-audit.md`---
