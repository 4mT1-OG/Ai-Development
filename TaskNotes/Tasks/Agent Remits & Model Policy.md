---
id: 20261208-agent
title: Agent Remits & Model Policy
status: final-confirmation
priority: high
projects:
- - - Agent-Skill-Workflow-Program
assignees: &id001
- Pi
next_agent: Operator
tags:
- task
- proposition
dateCreated: 2026-12-09 02:39:47+00:00
dateModified: '2026-12-09T23:00:00Z'
depends_on:
- 20261208-pi
blocks: []
subtasks:
- id: sub-001
  title: Research and design
  assignees: *id001
  next_agent: omp
  depends_on:
  - 20261208-pi
  criteria: Research completed and documented
  status: done
- id: sub-002
  title: Implementation
  assignees:
  - Pi-Bolt
  next_agent: omp
  depends_on:
  - 20261208-pi
  criteria: Implementation completed with artifacts
  status: done
- id: sub-003
  title: Testing and verification
  assignees:
  - omp
  next_agent: Operator
  depends_on:
  - 20261208-pi
  criteria: All tests pass, verification complete
  status: done
---





# Agent Remits & Model Policy

## Objective
Agent Remits & Model Policy - automated task processing pipeline

## Plan
3 atomic subtasks with dependencies:
- sub-001 (Pi): Research and design
- sub-002 (Pi-Bolt): Implementation  
- sub-003 (OMP): Testing and verification

## Dependencies
Depends on: 20261208-pi
Blocks: None

## Acceptance Criteria
- [ ] Agent remits documented (agent-memory/References/agent-remits.md)
- [ ] Model policy defined for each agent (omp, Pi, Pi-Bolt, OpenCode)
- [ ] Evidence posted to thread 20261208-agent
