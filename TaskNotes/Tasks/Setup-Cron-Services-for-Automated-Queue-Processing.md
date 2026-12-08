---
id: 20261208-setup-cron-services
title: Setup Cron Services for Automated Queue Processing
status: proposition
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.208988Z
dateModified: 2026-12-08T18:05:25.208988Z
subtasks: []
---

Create systemd timers or cron jobs for: 1) Pi-Bolt queue watch (every 30 min), 2. Hourly git backup, 3. Daily vault hygiene. Ensure they run as systemd services.

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented

## Progress
- 2026-12-08T16:39:42.688768Z | omp | proposition | Task dispatched to Pi-Bolt via message board | next: Pi-Bolt