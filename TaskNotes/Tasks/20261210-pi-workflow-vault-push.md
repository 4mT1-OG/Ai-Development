---
id: 20261210-pi-workflow-vault-push
title: Push pi-workflow Materials into Kanban/Vault
status: verification
priority: high
projects:
  - kanban-process
assignees:
  - Pi-Bolt
  - Pi
next_agent: omp
tags:
  - task
  - infrastructure
dateCreated: 2026-12-10T06:46:32Z
dateModified: 2026-12-10T09:30:00Z
depends_on: []
blocks: []
subtasks:
  - id: sub-001
    title: Copy workflow-guide skill to vault
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on: []
    criteria: workflow-guide skill copied (44 files) under agent-memory/References/skills/pi-bolt/workflow-guide/
    status: done
  - id: sub-002
    title: Adjust SKILL.md path references
    assignees:
      - Pi
    next_agent: omp
    depends_on: [sub-001]
    criteria: usage.md and workflows docs point at source clone
    status: done
  - id: sub-003
    title: Create pi-workflow summary note
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on: [sub-001]
    criteria: agent-memory/References/pi-workflow.md created
    status: done
  - id: sub-004
    title: Update skill registry and Pi-Bolt settings
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on: [sub-001]
    criteria: skills/index.md updated; skills[] array in Pi-Bolt settings includes SKILL.md path
    status: done
  - id: sub-005
    title: Install @agwab/pi-workflow@0.18.0 for all agents
    assignees:
      - OMP
    next_agent: omp
    depends_on: [sub-001]
    criteria: Pi, Pi-Bolt, OMP all have pi-workflow CLI working; bundled workflows present
    status: done
  - id: sub-006
    title: Configure all agents to use nvidia/nemotron-3.5-super-vl-120b-a12b / high
    assignees:
      - OMP
    next_agent: omp
    depends_on: []
    criteria: Pi, Pi-Bolt, OMP settings.json all set defaultProvider=nvidia, defaultModel=nvidia/nemotron-3.5-super-vl-120b-a12b, defaultEffort=high
    status: done
---
# Push pi-workflow Materials into Kanban/Vault

## Objective
Copy the pi-workflow system materials into the vault (task card source of truth) so all agents can see the pi-workflow system: the workflow-guide skill copy, a pi-workflow summary note, the skill registry update, and the Pi-Bolt settings registration.

## Background
- Files which have been processed for vector should be archived (moved to `agent-memory/Archive`) so they are indexed under the `archive_docs` collections.

## Required Work

### 1. workflow-guide skill copy
- Copy `/home/amti/.pi-bolt/agent/git/github.com/AgwaB/pi-workflow/skills/workflow-guide/` to `agent-memory/References/skills/pi-bolt/workflow-guide/`
- Adjust SKILL.md path references (usage.md, workflows docs) to point at the source clone

### 2. Summary note
- Create `agent-memory/References/pi-workflow.md` (condensed overview: engine, subagent runtime, skills, bundled workflows, agents)

### 3. Registry + settings
- Add `| workflow-guide | Pi-Bolt | References/skills/pi-bolt/workflow-guide/ |` to `agent-memory/References/skills/index.md`
- Add the workflow-guide SKILL.md path to the `skills[]` array in `/home/amti/.pi-bolt/agent/settings.json`

## Acceptance Criteria
- [x] workflow-guide skill copied (44 files) under `agent-memory/References/skills/pi-bolt/workflow-guide/`
- [x] `agent-memory/References/pi-workflow.md` created
- [x] skill registry index updated with workflow-guide
- [x] Pi-Bolt settings `skills[]` includes the workflow-guide SKILL.md path
- [x] @agwab/pi-workflow@0.18.0 installed for Pi, Pi-Bolt, OMP
- [x] All agents configured with nvidia/nemotron-3.5-super-vl-120b-a12b / high

## Evidence Location
All coordination in thread `20261210-pi-workflow-vault-push`

## Progress
- 2026-12-10T09:30:00Z | OMP | in-progress | All subtasks complete: workflow-guide skill copied, summary note created, skill registry and settings updated, @agwab/pi-workflow@0.18.0 installed for all agents, all agents configured with nvidia/nemotron-3.5-super-vl-120b-a12b / high. OMP to verify acceptance criteria. | next: omp
