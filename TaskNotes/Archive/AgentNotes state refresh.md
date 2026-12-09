---
id: 20261205-agentnotes-state-refresh
title: AgentNotes state refresh (stale flags, prompts, blocked reasons)
status: done
priority: normal
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - OpenCode
tags:
  - task
  - agent-loop
  - observability
dateCreated: 2026-12-05T19:59:00Z
dateModified: 2026-12-05T22:17:41.174+00:00
owner: opencode
next_action: Refresh AgentNotes from live state; correction runs through the vault-review-extraction skill
next_agent: none
progress: "Proposition: AgentNotes and card flags are reporting last-known state, not current state."
completedDate: 2026-12-05
---

Closes weak spot #7 of `AgentMemory/Reports/2026-12-05-kanban-process-diagram.md` (dual tracking drift between TaskNotes cards, ACTIVE-TASKS and AgentNotes) and #10 (ownership/evidence not mechanical).

## Problem
`AgentMemory/AgentNotes/*.md` all say `updated: 2026-12-05T17:40:00Z` and record Pi and Pi-Bolt as stuck on "Context size exceeded on multi-file reads". Since then the local context story moved (router restored to 32k after a 64k experiment), and omp was installed with the ponytail plugin. The dashboard therefore tells the operator the team is stuck on a condition that may no longer hold.

Same class of drift on the board itself: `obsidian-relevance-ownership-decision` is `final-confirmation` but still carries `blocked_reason: "Operator rejected prior draft..."` — its Progress log shows Solution A was validated and the draft rewritten. Stale flag on a card that is not blocked.

Also: OpenCode's `current_prompt` still names the agent-notes dashboard as in-flight work, but that card is `final-confirmation` (done).

## Scope
- Refresh `agent`, `state`, `current_prompt`, `stuck_at`, `needs_help`, `completing`, and `updated` in `AgentMemory/AgentNotes/{opencode,pi,pi-bolt}.md` from **observable** state (running processes, last card activity, last queue-watch log line) — not from memory.
- Clear the stale `blocked_reason` on `obsidian-relevance-ownership-decision`, with a Progress log line recording the correction and the evidence.
- Correct OpenCode's `current_prompt` to reflect actual in-flight work.
- Every correction follows the `vault-review-extraction` skill: reconstruct task/owner/outcome → review against evidence → then edit. Corrections are append-only amendments where history matters.

## Out of scope
- Changing the AgentNotes schema (frozen per working preferences: no new fields without operator approval).
- Restarting agents or dispatching work (that is the `team-utilisation` loop's job).

## Acceptance
- Each AgentNotes file's `state` matches reality (`pgrep`/`team-status.sh` "RUNNING" + last card activity) and `updated` is current.
- No AgentNotes `needs_help` names a blocker that evidence contradicts.
- No active card carries a `blocked_reason` that its own Progress log contradicts; `agent-status.sh --check` still 4/4 (or better).
- Corrections carry a dated Progress line naming the evidence used.

## Risks / rollback
| Risk | Impact | Mitigation | Rollback |
|---|---|---|---|
| Marking an agent unblocked when it is actually still stuck | Med | "unverified" is the default; only clear a blocker with positive evidence in the log | Dated amendment supersedes the earlier line; originals kept (append-only) |

## Progress
- 2026-12-05T19:59:00Z | OpenCode | proposition | card created from operator request; drift items enumerated with evidence | next: opencode
- 2026-12-05T21:25:00Z | OpenCode | final-confirmation | all three AgentNotes refreshed from observable state (agent-manager sessions, team-status.sh, settings.json, smoke-run artifacts, card Progress logs); stale blocked_reason on obsidian-ownership cleared with dated log line; superseded 17:40 claims retained in a `Superseded` section; team-status.sh now reports needs: none for all three | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
