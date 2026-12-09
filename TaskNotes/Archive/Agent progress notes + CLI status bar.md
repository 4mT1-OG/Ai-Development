---
id: 20261205-agent-progress-visibility
title: Agent progress notes + CLI status bar
status: done
priority: high
due: 2026-12-06
scheduled: 2026-12-05
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
owner: opencode
next_agent: none
tags:
  - task
  - agent-loop
dateCreated: 2026-12-05T17:05:00+00:00
dateModified: 2026-12-05T21:23:11.053+00:00
progress: "Done: workflow rule + --check + dispatch rule validated (7/7 pass)."
contexts:
  - Status
tasknotes_manual_order: tnririririri
completedDate: 2026-12-05
---

Upgrade the Kanban process so every active task says **where progress currently is**, who is on it, and who it goes to next. Add the same state as a one-line CLI indicator.

## Problem
Cards show `owner` and `next_agent`, but not the current progress. Agents update status only at stage boundaries, so a card can look stuck when work is moving.

## Chosen design (A)
- `progress:` frontmatter = one line, latest state, shown on the Kanban card.
- `## Progress` in the card body = append-only log: `- <ISO> | <agent> | <status> | <what> | next: <agent/action>`.
- Rule: update `progress` at start, each stage change, and end. No new notes.
- CLI: `AgentMemory/Reports/agent-status.sh` prints one line per active task (agent, status, task, next).

## Alternative (B)
CLI process bar only, no note in the card. Rejected: state lives outside the Kanban and is lost when the terminal closes.

## Process integration (delivered)
- **Workflow rule** in `Agent-Skill-Workflow-Program.md` → "Progress tracking (required)": update at start, every status change, end; last log status must equal card status; no new notes.
- **Enforcement** `AgentMemory/Reports/agent-status.sh --check`: flags active cards missing `progress`, missing `## Progress`, or with a stale last log status. Exit 1 on failure.
- **Dispatch rule** in the `team-utilisation` skill: every dispatch updates `progress` and appends a log line on start and completion.

## Acceptance
- `progress` appears on active cards and in the Kanban.
- Every active card has a `## Progress` log.
- `agent-status.sh` prints current agent + status for active tasks.
- `agent-status.sh --check` reports all active cards passing.
- No extra per-task notes created.

## Rollback
Remove the `progress` field and `## Progress` sections; delete the check block. No data loss.

## Progress
- 2026-12-05T17:05:02+00:00 | OpenCode | in-progress | fields + CLI implemented; script merge pending | next: OpenCode integrate
- 2026-12-05T17:20:25Z | OpenCode | done | marked complete (premature) | next: review
- 2026-12-05T17:27:54Z | OpenCode | in-progress | reopened: process integration missing | next: OpenCode integrate + check
- 2026-12-05T17:28:44Z | OpenCode | in-progress | workflow rule + --check + dispatch rule added | next: OpenCode verify check

- 2026-12-05T17:29:09Z | OpenCode | verification | process integrated; agent-status.sh --check 7/7 pass | next: Operator
- 2026-12-05T17:46:36Z | OpenCode | done | 7/7 progress check pass; config validated | next: none
- 2026-12-05T18:59:00Z | OpenCode | final-confirmation | evidence verified: workflow rule + --check + dispatch rule in place; handed to Operator | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
