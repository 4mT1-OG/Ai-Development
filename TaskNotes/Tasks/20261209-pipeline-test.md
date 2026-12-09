---
id: 20261209-pipeline-test
title: Pipeline Integration Test Task
status: planning
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - test
  - pipeline
dateCreated: 2026-12-09T06:28:30Z
dateModified: 2026-12-09T06:31:03Z
subtasks:
subtasks:
  - id: sub-001
    title: Research & Design
    assignees:
      - Pi
    next_agent: omp
    depends_on: []
    criteria: Design doc with command specs, integration points, test plan
    status: done
  - id: sub-002
    title: Implementation
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on:
      - sub-001
    criteria: message-commands.py implements /done, /blocked, /assign, /status with guards; 24/24 tests pass; live dogfood on test card
    status: pending
  - id: sub-003
    title: Testing and Verification
    assignees:
      - omp
    next_agent: Operator
    depends_on:
      - sub-002
    criteria: All subtasks verified; evidence gates work; idempotency verified; pipeline test passes
    status: pending

---
# Pipeline Integration Test Task

## Objective
Test the full v5.0 pipeline: proposition → planning → in-progress → verification → final-confirmation → done

## Plan
3 atomic subtasks with dependencies:
- sub-001 (Pi): Research and design
- sub-002 (Pi-Bolt): Implementation  
- sub-003 (OMP): Testing and verification

## Acceptance Criteria
- [ ] All subtasks completed with evidence
- [ ] Dependencies satisfied
- [ ] Evidence posted to thread
- [ ] Card auto-archived on done
