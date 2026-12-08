#!/usr/bin/env bash
# Agent-manager send hook: creates a message file in TaskNotes/Messages/
# Args: $1=session_id $2=from $3=to $4=message $5=message_id $6=thread $7=priority $8=task_id

set -euo pipefail

SESSION_ID="${1:-}"
FROM="${2:-}"
TO="${3:-}"
MESSAGE="${4:-}"
MESSAGE_ID="${5:-}"
THREAD="${6:-}"
PRIORITY="${7:-normal}"
TASK_ID="${8:-}"

# Validate required args
if [[ -z "$SESSION_ID" || -z "$FROM" || -z "$TO" || -z "$MESSAGE" ]]; then
    echo "ERROR: Missing required arguments" >&2
    exit 1
fi

VAULT_ROOT="/home/amti/AiResearch"
MESSAGES_DIR="$VAULT_ROOT/TaskNotes/Messages"
mkdir -p "$MESSAGES_DIR"

# Generate message ID if not provided
if [[ -z "$MESSAGE_ID" ]]; then
    MESSAGE_ID="msg-$(date -u +%Y%m%d-%H%M%S)-$$"
fi

# Generate thread ID if not provided
if [[ -z "$THREAD" ]]; then
    THREAD="thread-$(date -u +%Y%m%d-%H%M%S)"
fi

# Sanitize filename
SAFE_THREAD=$(echo "$THREAD" | sed 's/[^a-zA-Z0-9_-]/_/g')
FILENAME="msg-$(date -u +%Y%m%d-%H%M%S)-${MESSAGE_ID}.md"
FILEPATH="$MESSAGES_DIR/$FILENAME"

# Extract sender from session if possible
if [[ "$FROM" == "AgentManager" || -z "$FROM" ]]; then
    FROM="omp"
fi

# Extract recipient agent
if [[ -z "$TO" ]]; then
    TO="all"
fi

# Generate task_id if not provided (derive from thread if task-* pattern)
if [[ -z "$TASK_ID" && "$THREAD" =~ ^task-(.+)$ ]]; then
    TASK_ID="${BASH_REMATCH[1]}"
fi

# Build frontmatter and content
cat > "$FILEPATH" <<EOF
---
id: $MESSAGE_ID
title: "Message from $FROM to $TO"
status: pending
priority: $PRIORITY
thread: "$THREAD"
task_id: "$TASK_ID"
from: "$FROM"
to: "$TO"
tags:
  - message
  - agent-comm
dateCreated: $(date -u +%Y-%m-%dT%H:%M:%SZ)
dateModified: $(date -u +%Y-%m-%dT%H:%M:%SZ)
owner: $FROM
next_agent: $TO
status: pending
---

# Message

## Context
$MESSAGE

## Thread
$THREAD

## Task Link
${TASK_ID:+[[Task: $TASK_ID]]}

## Progress
- $(date -u +%Y-%m-%dT%H:%M:%SZ) | $FROM | pending | Message sent via agent-manager | next: $TO
