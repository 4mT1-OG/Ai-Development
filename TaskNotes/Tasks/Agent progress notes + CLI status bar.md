---
id: 20261205-agent-progress-visibility
title: Agent progress notes + CLI status bar
status: proposition
priority: high
due: 2026-12-06
scheduled: 2026-12-05
projects:
  - "[[Agent-Skill-Workflow-Program]]"
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
owner: opencode
next_agent: Operator
tags:
  - task
  - agent-loop
dateCreated: 2026-12-05T17:05:00+00:00
dateModified: 2026-12-05T16:56:25Z
progress: "OpenCode: progress field + card log + CLI script added; awaiting Kanban visual check."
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

## Acceptance
- `progress` appears on active cards and in the Kanban.
- Every active card has a `## Progress` log.
- `agent-status.sh` prints current agent + status for active tasks.
- No extra per-task notes created.

## Rollback
Remove the `progress` field and `## Progress` sections; delete `agent-status.sh`. No data loss.
