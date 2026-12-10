---
id: 20261210-pi-workflow-vault-push
title: Push pi-workflow Materials into Kanban/Vault
status: planning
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
dateModified: 2026-12-10T07:03:31Z
depends_on: []
blocks: []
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
- [ ] workflow-guide skill copied (44 files) under `agent-memory/References/skills/pi-bolt/workflow-guide/`
- [ ] `agent-memory/References/pi-workflow.md` created
- [ ] skill registry index updated with workflow-guide
- [ ] Pi-Bolt settings `skills[]` includes the workflow-guide SKILL.md path

## Evidence Location
All coordination in thread `20261210-pi-workflow-vault-push`
