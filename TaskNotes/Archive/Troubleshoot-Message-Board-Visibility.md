---
id: 20261208-message-board-troubleshooting
title: Troubleshoot Message Board Visibility in Obsidian
status: done
priority: high
scheduled: 2026-12-08T16:26:46.226817Z
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - Pi-Bolt
tags:
  - task
  - troubleshooting
  - message-board
  - obsidian
dateCreated: 2026-12-08T16:26:46.226849Z
dateModified: 2026-12-09T01:36:19.347+00:00
owner: Pi-Bolt
next_agent: Pi-Bolt
progress: "Proposed: Investigate and fix message board visibility in Obsidian TaskNotes Kanban"
completedDate: 2026-12-09
---

# Troubleshoot Message Board Visibility in Obsidian

## Problem
Message board infrastructure is complete (SQLite dual-write, markdown files, Kanban views configured), but messages are not visible in Obsidian TaskNotes Kanban view.

## Current State
- ✅ SQLite DB: 4 messages stored
- ✅ Markdown files: 13 files with proper frontmatter
- ✅ Tags: All messages have 'task' and 'agent-comm' tags
- ✅ Kanban views configured: 3 views (status, thread, agent)
- ❌ Messages not visible in Obsidian TaskNotes Kanban

## Root Cause Hypothesis
1. TaskNotes plugin may need re-indexing
2. TaskNotes plugin settings may need verification
4. Message board base file may need validation

## Acceptance Criteria
- [ ] Messages visible in Obsidian TaskNotes Kanban (Message Board view)
- [ ] All 3 Kanban views work: Message Board (by status), By Thread, By Agent
- [ ] All 4 current messages visible in Kanban
- [ ] New messages appear in real-time
- [ ] Three Kanban views functional: Message Board (by status), By Thread, By Agent

## Investigation Steps
1. Verify TaskNotes plugin settings in Obsidian
2. Force re-index of vault
4. Validate message-board.base configuration
5. Test with new message creation
6. Document root cause and fix

## Technical Details
- Messages location: TaskNotes/Messages/
- Kanban views: message-board.base (3 views: status, thread, agent)
- Tags: All messages have 'task' and 'agent-comm' tags
- SQLite DB: 4 messages in TaskNotes/Messages/messages.db
- Kanban views: Message Board (status), By Thread, By Agent

## Expected Outcome
Messages visible in all three Kanban views:
1. Message Board (grouped by status)
2. By Thread (grouped by thread)
3. By Agent (grouped by recipient)

---

## Progress
- 2026-12-08T21:00:00Z | omp | proposition | Task created for Pi-Bolt to troubleshoot message board visibility | next: Pi-Bolt
