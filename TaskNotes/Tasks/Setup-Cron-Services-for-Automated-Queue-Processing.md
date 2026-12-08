---
id: 20261208-setup-cron-services
title: Setup Cron Services for Automated Queue Processing
status: in-progress
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.208988Z
dateModified: 2026-12-08T23:20:50Z


subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt, OpenCode]
    next_agent: omp
    depends_on: [sub-001]
    status: in-progress
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending

---

Create systemd timers or cron jobs for: 1) Pi-Bolt queue watch (every 30 min), 2. Hourly git backup, 3. Daily vault hygiene. Ensure they run as systemd services.

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented


## Objective
Establish reliable cron services for automated queue processing so the kanban pipeline runs continuously without manual intervention.

## Plan
1. Create systemd timer pibolt-kanban-scanner.timer (every 30 min) for Pi-Bolt scanner
2. Create systemd timer omp-cron.timer (every 5 min) for OMP board orchestration
3. Create systemd timers for each agent cron (15min) for task awareness
3. Verify all timers enabled and active with systemctl --user
4. Add git auto-backup hourly via obsidian-git plugin
5. Document cron architecture in kanban-process.md
## Progress
- 2026-12-08T16:39:42.688768Z | omp | proposition | Task dispatched to Pi-Bolt via message board | next: Pi-Bolt