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
CONTENT=$(grep -A 50 '^## Context' "$MESSAGE_FILE" | tail -n +2 | head -20 | tr '\n' ' ')
THREAD=$(awk -F': ' '/^thread:/{print $2}' "$MESSAGE_FILE" | tr -d '"')

# Extract task ID from thread (format: task-<id>)
TASK_ID=$(echo "$THREAD" | sed -n 's/task-//p')

if [[ -z "$TASK_ID" ]]; then
    # Try to extract from message file name
    TASK_ID=$(echo "$MESSAGE_FILE" | grep -o 'task-[^ ]*' | head -1 | sed 's/task-//')
fi

if [[ -z "$TASK_ID" ]]; then
    exit 0  # No task ID found, nothing to do
fi

# Find task file by ID in frontmatter
TASK_FILE=$(grep -l "id: $TASK_ID" TaskNotes/Tasks/*.md 2>/dev/null | head -1)

if [[ -z "$TASK_FILE" || ! -f "$TASK_FILE" ]]; then
    echo "Task file not found for ID: $TASK_ID"
    exit 0
fi

# Parse commands from message content
NEW_STATUS=""
if echo "$CONTENT" | grep -qiE '^(/done|/complete|/finish)'; then
    NEW_STATUS="done"
elif echo "$CONTENT" | grep -qiE '^(/blocked|/block)'; then
    NEW_STATUS="blocked"
elif echo "$CONTENT" | grep -qiE '^(/unblock|/unblocked)'; then
    NEW_STATUS="in-progress"
elif echo "$CONTENT" | grep -qiE '^(/verify|/approve)'; then
    NEW_STATUS="verification"
fi

if [[ -z "$NEW_STATUS" ]]; then
    exit 0  # No command found
fi

# Update task card status
sed -i "s/^status: .*/status: $NEW_STATUS/" "$TASK_FILE"

# Add progress log to task card
TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)

# Check if Progress section exists, if not add it
if ! grep -q "^## Progress" "$TASK_FILE"; then
    echo -e "\n## Progress" >> "$TASK_FILE"
fi

# Append to task's Progress section
sed -i "/^## Progress/a\\- ${TIMESTAMP} | system | ${NEW_STATUS} | Updated via message command from ${THREAD} | next: omp" "$TASK_FILE"

echo "Updated task $TASK_ID to $NEW_STATUS via message command"