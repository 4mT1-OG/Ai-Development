---
id: 20261208-fix-message-board
title: Fix Message Board Visibility in Obsidian
status: final-confirmation
priority: high
projects:
- - - Agent-Skill-Workflow-Program
assignees:
- Pi-Bolt
next_agent: Operator
tags:
- task
- proposition
dateCreated: 2026-12-09 02:39:47+00:00
dateModified: '2026-12-09T23:00:00Z'
depends_on:
- 20261208-setup-message-commands
blocks:
- 20261208-obsidian
- 2026-12-08-shared-loop-proposal
subtasks:
- id: sub-001
  title: Research and design
  assignees:
  - Pi
  next_agent: omp
  depends_on:
  - 20261208-setup-message-commands
  criteria: Research completed and documented
  status: done
- id: sub-002
  title: Implementation
  assignees:
  - Pi-Bolt
  next_agent: omp
  depends_on:
  - 20261208-setup-message-commands
  criteria: Implementation completed with artifacts
  status: done
- id: sub-003
  title: Testing and verification
  assignees:
  - omp
  next_agent: Operator
  depends_on:
  - 20261208-setup-message-commands
  criteria: All tests pass, verification complete
  status: done
---





# Fix Message Board Visibility in Obsidian

## Objective
Fix Message Board Visibility in Obsidian - automated task processing pipeline

## Plan
3 atomic subtasks with dependencies:
- sub-001 (Pi): Research and design
- sub-002 (Pi-Bolt): Implementation  
- sub-003 (OMP): Testing and verification

## Dependencies
Depends on: 20261208-setup-message-commands
Blocks: 20261208-obsidian, 2026-12-08-shared-loop-proposal

## Acceptance Criteria
- [ ] Message board views use task list (sorted by thread, then dateCreated) in TaskNotes/Views/message-board.base
- [ ] Message board filter uses tags task and excludes archived messages
- [ ] Live message exchange visible per task without clicking into individual messages
- [ ] Evidence posted to thread 20261208-fix-message-board
