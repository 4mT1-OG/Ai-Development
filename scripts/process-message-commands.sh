#!/usr/bin/env bash
# Process message commands: /done, /blocked, /assign, etc.
# Updates corresponding task cards based on message content

set -euo pipefail

MESSAGE_FILE="${1:-}"

if [[ -z "$MESSAGE_FILE" || ! -f "$MESSAGE_FILE" ]]; then
    echo "Usage: $0 <message-file>"
    exit 1
fi

# Extract message content and thread
MESSAGE_CONTENT=$(grep -A 1000 '^# Message' "$MESSAGE_FILE" | tail -n +2 | head -n 1)
THREAD=$(awk -F': ' '/^thread:/{print $2}' "$MESSAGE_FILE" | tr -d '"')

# Extract task ID from thread (format: task-<id>)
TASK_ID=$(echo "$MESSAGE_FILE" | grep -o 'task-[^ ]*' | head -1 | sed 's/task-//')
if [[ -z "$TASK_ID" ]]; then
    # Try to extract from thread
    THREAD=$(grep '^thread:' "$1" | head -1 | cut -d'"' -f2)
    TASK_ID=$(echo "$THREAD" | sed -n 's/task-//p')
fi

if [[ -z "$TASK_ID" ]]; then
    # Try to extract from message content
    TASK_ID=$(grep -o 'task-[^ ]*' "$1" | head -1 | sed 's/task-//')
fi

if [[ -z "$TASK_ID" ]]; then
    exit 0  # No task ID found, nothing to do
fi

TASK_FILE="TaskNotes/Tasks/$(ls TaskNotes/Tasks/ | grep -i "$TASK_ID" | head -1)"
if [[ ! -f "$TASK_FILE" ]]; then
    # Try exact match
    TASK_FILE="TaskNotes/Tasks/${TASK_ID}.md"
    [[ ! -f "$TASK_FILE" ]] && exit 0
fi

# Read message content
CONTENT=$(grep -A 50 '^## Context' "$1" | tail -n +2 | head -20 | tr '\n' ' ')

# Parse commands
NEW_STATUS=""
if echo "$MESSAGE" | grep -qiE '^(/done|/complete|/finish)'; then
    NEW_STATUS="done"
elif echo "$MESSAGE" | grep -qiE '^(/blocked|/block)'; then
    NEW_STATUS="blocked"
elif echo "$MESSAGE" | grep -qiE '^(/unblock|/unblocked)'; then
    NEW_STATUS="in-progress"
elif echo "$MESSAGE" | grep -qiE '^(/verify|/approve)'; then
    NEW_STATUS="verification"
fi

if [[ -z "$NEW_STATUS" ]]; then
    exit 0  # No command found
fi

# Update task card
TASK_FILE="TaskNotes/Tasks/$(ls TaskNotes/Tasks/ | grep -i "$TASK_ID" | head -1)"
if [[ ! -f "$TASK_FILE" ]]; then
    exit 0
fi

# Update status
sed -i "s/^status: .*/status: $NEW_STATUS/" "$MESSAGE_FILE"  # Update message status
sed -i "s/^status: .*/status: $NEW_STATUS/" "TaskNotes/Tasks/$(ls TaskNotes/Tasks/ | grep -i "$TASK_ID" | head -1)" 2>/dev/null || true

# Add progress log to task card
TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)
LOG_ENTRY="- $(date -u +%Y-%m-%dT%H:%M:%SZ) | system | $NEW_STATUS | Updated via message command from message thread | next: omp"

# Append to task's Progress section
TASK_FILE_PATH="TaskNotes/Tasks/$(ls TaskNotes/Tasks/ | grep -i "$TASK_ID" | head -1)"
if [[ -f "$TASK_FILE_PATH" ]]; then
    sed -i "/^## Progress/a\\- $(date -u +%Y-%m-%dT%H:%M:%SZ) | system | $NEW_STATUS | Updated via message command | next: omp" "$TASK_FILE_PATH"
fi

echo "Updated task $TASK_ID to $NEW_STATUS via message command"
