---
id: 20261208-setup-pi-agent
title: Setup Pi Agent for Research Tasks
status: planning
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.209570Z
dateModified: 2026-12-08T22:52:01Z

subtasks:
  - id: sub-001
    title: Verify Pi agent skills (archify, archify-pr) are installed
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: in-progress
  - id: sub-002
    title: Set up research workflow with goal clarification
    assignees: [Pi]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Test with sample research task
    assignees: [Pi]
    next_agent: omp
    depends_on: [sub-002]
    status: pending

---

Configure Pi agent for research tasks: 1) Verify Pi agent skills (archify, archify-pr), 2. Set up research workflow, 3. Test with a sample research task.

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented


## Objective
Configure Pi agent for research tasks so it can perform goal clarification, research, and plan drafting as per kanban process.

## Plan
1. Verify Pi agent skills (archify, archify-pr) are installed and functional
2. Set up Pi research workflow: goal clarification → research → plan drafting
3. Configure Pi to use local model (nemotron-3-ultra) for research tasks
4. Test with sample research task: "Research ownership model for Obsidian vault"
5. Verify Pi can produce plan with atomic subtasks, acceptance criteria, and dependencies
## Progress
- 2026-12-08T16:39:42.688932Z | omp | proposition | Task dispatched to omp via message board | next: omp