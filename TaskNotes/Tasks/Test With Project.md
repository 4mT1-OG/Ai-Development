---
id: test-with-project
title: Test With Project
status: in-progress
priority: high
projects:
  - [[Test-Project]]
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T22:30:25Z
dateModified: 2026-12-08T22:52:23Z
subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending
---

---
id: test-with-project
title: Test With Project
status: in-progress
priority: high
projects:
  - [[Test-Project]]
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T22:35:00Z
dateModified: 2026-12-08T22:52:23Z
subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending
---

This proposal has a projects field and should be ingested.

