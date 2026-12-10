---
id: 20261210-rework-messaging-process
title: Rework the Messaging Process (Kanban + Message Board)
status: in-progress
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
dateCreated: 2026-12-10T06:47:10Z
dateModified: 2026-12-10T10:00:00Z
depends_on: []
blocks: []
subtasks:
  - id: sub-001
    title: Fix timestamp parsing (UTC not local) in agent-message-board.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: _parse_ts uses calendar.timegm not time.mktime; verified
    status: done
  - id: sub-002
    title: Fix dedupe rebroadcast in message-channel-server.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: [sub-001]
    criteria: Deduplicated messages not re-broadcast as fresh; verified end-to-end
    status: done
  - id: sub-003
    title: Harden bash allowlist in agent-cron.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: python3 removed from ALLOWED_COMMANDS; compile verified
    status: done
  - id: sub-004
    title: Unify REGISTRY_PATH between config.py and task_registry.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: task_registry imports REGISTRY_PATH from config; no duplicate constant
    status: done
  - id: sub-005
    title: Validate process docs agree with writer rules
    assignees:
      - Pi-Bolt
      - Pi
    next_agent: omp
    depends_on: [sub-001, sub-002, sub-003, sub-004]
    criteria: kanban-process.md, message-board.md, agent-message-board.py agree
    status: pending
  - id: sub-006
    title: Run normalize/export and verify health check
    assignees:
      - Pi-Bolt
      - Pi
    next_agent: omp
    depends_on: [sub-005]
    criteria: Health check passes with no assignment/schema errors
    status: pending
---
# Rework the Messaging Process (Kanban + Message Board)

## Objective
Rework the Kanban + message board process (`agent-memory/References/processes/kanban-process.md`, `agent-memory/References/processes/message-board.md`, `agent-memory/Active/scripts/agent-message-board.py`, `message-commands.py`) based on issues found while running the pipeline (e.g., the pi-workflow vault push task card/thread flow).

## Background
- Current rules: one task = one thread (thread_id = task id), all agents see all messages on a thread, to_agent is the recipient, notifications must end with a STATE: signature, dedupe window 30 min.
- Observed friction: card format drift, message templates not matching rules, thread creation tied to task ids, markdown view lagging the DB.

## Required Work

### 1. Review
- Re-read kanban-process.md, message-board.md, and the writer/CLI scripts
- Catalog concrete mismatches between docs, rules, and actual writes

### 2. Revise
- Update the process docs and/or writer to match the rules (single source of truth, correct thread ids, STATE signatures, canonical agents)

### 3. Validate
- Run normalize/export; check health check numbers; no direct DB inserts

## Acceptance Criteria
- [ ] Process docs and writer agree on thread_id = task id, STATE: signature requirement, and to_agent semantics
- [ ] Card schema and message templates are consistent
- [ ] Health check passes with no assignment/schema errors

## Evidence Location
All coordination in thread `20261210-rework-messaging-process`

## Note
Files which have been processed for vector should be archived (moved to `agent-memory/Archive`) so they are indexed under the `archive_docs` collections.
