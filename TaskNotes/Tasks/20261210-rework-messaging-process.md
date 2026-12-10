---
id: 20261210-rework-messaging-process
title: Rework the Messaging Process (Kanban + Message Board)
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
dateCreated: 2026-12-10T06:47:10Z
dateModified: 2026-12-10T07:03:37Z
depends_on: []
blocks: []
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
