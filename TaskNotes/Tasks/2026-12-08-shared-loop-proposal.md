---
id: 2026-12-08-shared-loop-proposal
title: 2026-12-08-shared-loop-proposal
status: done
priority: high
projects:
  - - - Agent-Skill-Workflow-Program
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T21:13:13Z
dateModified: 2026-12-08T23:09:09.418+00:00
subtasks:
  - id: sub-001
    title: Research and design
    assignees:
      - Pi
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees:
      - Pi-Bolt
    next_agent: omp
    depends_on:
      - sub-001
    status: in-progress
  - id: sub-003
    title: Testing and verification
    assignees:
      - omp
    next_agent: Operator
    depends_on:
      - sub-002
    status: pending
completedDate: 2026-12-08
---

# Shared Loop — Implementation Proposal

- **Date:** 2026-12-08 (snapshot ~20:34Z)
- **Author:** Pi-Bolt (check + proposal; request from operator: implement the Shared loop for any agent completing a task)
- **Context:** `agent-memory/References/processes/kanban-process.md` §7 (Message Board Protocol) + the task-completion protocol (read card/thread; confirm aim, acceptance criteria, dependencies, current status, assignee; produce deliverable; self-check vs acceptance criteria, fix & repeat up to revision limit; if unmet, post blocker and keep work with current owner until OMP decides; if ready, post evidence + concise handoff summary; update card and assignees/next_agent for the next owner, `next_agent` ≠ current assignees).

---

## 1. Check results (current violations of "1 taskid = 1 thread = 1 message board")

1. **5 legacy `task-*` threads** (duplicates of clean threads): `task-20261205-pibolt-queue-watch`, `task-20261208-fix-message-board`, `task-20261208-pi-loop-test`, `task-20261208-setup-cron-services`, `task-20261208-setup-message-commands`.
2. **2 orphan threads** without a task card: `20261208-omp-handover-omp-reintegration` (task archived), `20261208-pi-loop-test` (no task card).
3. Task card `status:` fields lag behind message statuses (e.g., "Fix Message Board Visibility" card still `status: in-progress` while its thread shows progression to `verification`).
4. `scripts/on-task-status-change.sh` is broken (calls nonexistent `am-send-hook.sh`) and is not wired to anything.
5. `send_message` template in `scripts/agent-message-board.py` lacks a `projects:` field and has a duplicate `status:` key in the frontmatter.

## 2. Requirements

- **R1:** exactly 1 thread per task id (thread_id = task_id).
- **R2:** all agents see ALL messages on each thread (tags: `task`, `agent-comm`).
- **R3:** commands `/done [evidence]`, `/blocked [reason]`, `/assign @agent`.
- **R4:** on completion/delegation: agent posts update, notifies `next_agent`.
- **R5:** completion protocol as given (self-check loop, blocker posting, evidence + handoff summary, card update with `next_agent` ≠ current assignees).

## 3. Proposal

### 3.1 Component A — Invariance enforcer (data hygiene)
New `scripts/pibolt-kanban-sync.py` (runs with the existing 30-min timer):
- archive/remove legacy `task-*` thread md files + DB rows (dedupe to the clean thread);
- move orphan thread md files to an archive location;
- assert every task id has exactly one thread.

### 3.2 Component B — Card sync on message status change
- fix/replace `scripts/on-task-status-change.sh` (missing `am-send-hook.sh`) with a Python sync that, on each message status transition, updates the task card `status:` and appends a `## Progress` entry.
- update `send_message` template in `scripts/agent-message-board.py`: add `projects:` (matching task cards: `projects:\n  - "[[Agent-Skill-Workflow-Program]]"`) and remove the duplicate `status:` key.

### 3.3 Component C — Shared completion loop
Triggered when a task's thread reaches `verification` with evidence, or via `/done [evidence]`:
1. Run the completion protocol (self-check vs acceptance criteria; fix & repeat up to revision limit).
2. Post an evidence message to the thread.
3. Update the card: `status: done`, add evidence, set `assignees` and `next_agent` (next_agent ≠ assignees).
4. Notify `next_agent`.

## 4. Files/scripts affected

- `TaskNotes/Messages/msg-*.md` (dedupe/archive orphan + legacy threads)
- `TaskNotes/Tasks/*.md` (status/assignees/next_agent sync)
- `scripts/agent-message-board.py` (template)
- `scripts/on-task-status-change.sh` (fix/replace)
- new `scripts/pibolt-kanban-sync.py`

## 5. Open questions

- Archive location for legacy/orphan message notes (new `TaskNotes/Messages/Archive/` vs `TaskNotes/Archive/`).
- Whether `messages.db` rows may be deleted for archived/legacy threads (DB rewrite — needs explicit go-ahead).

---
*Check evidence: task ids vs thread ids; legacy `task-*` threads; orphan threads; card status drift (see prior consolidated report).*
