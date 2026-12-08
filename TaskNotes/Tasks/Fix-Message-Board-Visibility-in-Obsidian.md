---
id: 20261208-fix-message-board
title: Fix Message Board Visibility in Obsidian
status: done
priority: high
projects:
  - - - Agent-Skill-Workflow-Program
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.207494Z
dateModified: 2026-12-08T18:05:25.207494Z
subtasks: []
---

## Objective
Make agent messages visible in Obsidian TaskNotes Kanban so all agents can see and interact with the message board in real-time.

## Plan
1. Verify TaskNotes plugin settings (taskTag=task, taskIdentificationMethod=tag)
2. Fix message-board.base filter from file.hasTag("message") to file.hasTag("task")
3. Ensure all message files have "task" and "agent-comm" tags
4. Force Obsidian re-index (Ctrl+R or reload app without plugins)
5. Verify 3 Kanban views show messages: Message Board (by status), By Thread, By Agent
---
## Progress
- 2026-12-08T22:10:45Z | system | done | Updated via message command from task-20261208-fix-message-board | next: omp
