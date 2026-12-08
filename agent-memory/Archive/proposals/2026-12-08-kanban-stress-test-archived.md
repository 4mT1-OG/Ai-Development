---
title: Kanban Process Stress Test
date: 2026-12-05
status: active
owner: opencode
---

# Kanban Process Stress Test

## Scope
Static stress test of TaskNotes cards, proposal coverage, automation/watch behavior, and status rules.

## Findings

| # | Failure | Severity | Evidence | Fix applied |
|---|---|---|---|---|
| 1 | Invalid/undefined statuses used (`draft`, `in-progress`) | High | `Need to review.md` had `in-progress`; `obsidian-relevance-ownership-decision-DRAFT.md` had `draft` | Normalized: `Need to review.md` -> `blocked`; draft -> `done` (artifact delivered) |
| 2 | `POF` undefined; no `blocked` status | Medium | Schema had no `blocked`, no POF definition | Added `blocked` to schema; defined statuses in workflow (POF = Proof of Fix, evidence ready for validation) |
| 3 | Missing owner/assignees on actionable cards | Medium | `Ajustment.md` missing assignees; draft missing owner | Added owners/assignees |
| 4 | Backoff rule not enforced | High | `aut_2469ba610001ZZpW00BgIumvAV` fixed every 30 min, no 1h/2h backoff | Created `AgentMemory/Reports/pibolt-queue-watch.sh` (backoff-aware state) + v2 automation `aut_246c9e51e001qz7T3uamdF8Io6` |
| 5 | Duplicate queue watchers | Medium | Old watch automation still active (`aut_2469ba610001ZZpW00BgIumvAV`) plus new v2 | **NOT FIXED** (no automation delete tool). Needs disable/remove of old automation. |
| 6 | Watch detects but does not dispatch | Medium | Script logs actionable/unowned/blocked only | Partially mitigated: script reports UNOWNED; dispatch remains OpenCode responsibility |
| 7 | Proposals not represented in Kanban | Medium | 5 proposals had no TaskNotes card (skill-registry, pi-agent-skills-audit, agent-remits-model-policy, skill-source-of-truth-policy, skill-vault-audit-integration-plan) | Not auto-fixed to avoid flood; needs one batch decision/card |
| 8 | Ambiguous task blocked execution | High | `Need to review.md` has no source document/path | Marked `blocked` with `blocked_reason` |
| 9 | `pi-bolt -p` execution abort risk | High | Prior runs aborted (same signature seen earlier) | Mitigation documented: fallback to OpenCode/manual; no code fix in this pass |
| 10 | AM TUI delivery can queue | Medium | Known issue (queued message observed previously) | Mitigation: use `pi -p`/`pi-bolt -p` or fresh AM sessions |

## Post-fix quick check
- Queue script run: `actionable=1 ... unowned=0 blocked=1 files=Ajustment.md`
- Invalid statuses remaining: none detected.
- Remaining blockers: duplicate automation (old), 5 proposals without cards, Pi-Bolt -p reliability, AM TUI queue.

## Recommended next fixes (safe)
1. Disable/remove old automation `aut_2469ba610001ZZpW00BgIumvAV` (manual/UI).
2. Decide batch card policy for acknowledged proposals (one card per proposal vs one batch tracker).
3. Add required card fields (`owner`, `evidence`, `next_action`) to template.
4. Add "blocked" column handling in Obsidian/TaskNotes UI and require `blocked_reason`.
5. Run a live dispatch test: OpenCode delegates Ajustment.md to Pi-Bolt and verifies evidence.