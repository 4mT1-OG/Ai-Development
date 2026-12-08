---
title: OpenCode -> OMP orchestrator handover (and reintegration prep)
date: 2026-12-08
status: draft
owner: opencode
scope: handover relevant systems to OMP; prepare OpenCode reintegration into current workflow
---

# OpenCode -> OMP handover (prep)

## Why
OpenCode is being removed as orchestrator and superseded by OMP. OpenCode must remain reintegrable (not deleted/forgotten).

## Current validated state (2026-12-08)

| System | State | Evidence |
|---|---|---|
| OMP installed | ready | `omp 19.4.9` (`~/.local/bin/omp`); `omp -p "Reply with exactly: OMP_OK"` => `OMP_OK` |
| OpenCode installed | ready | `opencode v2.4.6`; config `~/.config/opencode/opencode.json` (plugins: oc-ponytail-widget, ponytail) |
| Pi / Pi-Bolt | **not healthy** | `pi -p "Reply with exactly: PI_OK"` => `Request was aborted`; `pi-bolt -p "Reply with exactly: PIBOLT_OK"` => `Request was aborted` (2026-12-08) |
| OMP config | present, different profile | `~/.omp/agent/config.yml`: skills disabled (`enabled:false`), `skillful:true`, modelRoles default `nvidia/stepfun-ai/step-5-preview:high`, fallback `openrouter/tencent/hy4-preview`; memory local; autolearn enabled |
| OpenCode skills (source of truth for its role) | present | `~/.config/opencode/skills/{work-handoff,team-utilisation,vault-review-extraction}` |
| Task board | active | `AiResearch/TaskNotes/Tasks/*.md` + `TaskNotes/Views/kanban-default.base`; statuses 6 only |
| Status/validation | active | `AiResearch/AgentMemory/Reports/agent-status.sh` (`--check` passes on active cards) |
| Queue watch | active | `AgentMemory/Reports/pibolt-queue-watch.sh`; automation `aut_246c9e51e001qz7T3uamdF8Io6` every 30 min (active) |
| Vault auto-backup | active | automation `aut_244912e6c0016vdNzjASkQ4s7n` hourly git push (active) |
| Memory pointers | present | `~/.config/opencode/AGENTS.md` + `ACTIVE-TASKS.md` + `AiResearch/AgentMemory/.pi-memory/{MEMORY.md,USER.md}` |

## Handover to OMP (minimum to operate)

1. **Read before acting:** `ACTIVE-TASKS.md`, `Projects/Agent-Skill-Workflow-Program.md` (Essentials section), `AgentMemory/Reports/agent-status.sh`.
2. **Task system:** TaskNotes cards are source of truth; keep 6 statuses; never mark done without evidence; update `progress` + append `## Progress` on start/change/end.
3. **Ownership/routing:** one owner per task; Pi-Bolt runs queue watch; Operator only plans + final confirmation.
4. **Skills to port/adapt for OMP (review before enabling):** `work-handoff`, `team-utilisation`, `vault-review-extraction` (currently in OpenCode skill dir). OMP currently has skills disabled — decide mapping deliberately (do not blind-copy).
5. **Automations stay as-is:** queue watch + hourly git push are shell automations (not OpenCode-only).
6. **Known blocker to clear:** Pi/Pi-Bolt CLI abort on trivial prompt; re-verify task carries evidence.

## OpenCode reintegration (keep ready)

- Keep `~/.config/opencode/{AGENTS.md,opencode.json,skills/}` intact; do not delete.
- Re-entry role: execution/review sub-agent (not orchestrator) unless explicitly restored.
- To reintegrate: confirm `opencode` binary works, point it at same AGENTS.md + skills, re-run `agent-status.sh --check`, then assign one bounded verification task.
- No secrets stored; no sudo.

## Validation / acceptance

- [x] OMP responds to a trivial prompt.
- [x] OpenCode version/config present.
- [x] Core systems located and evidenced (board, status script, automations, skills, memory pointers).
- [x] Pi/Pi-Bolt failure evidenced (blocks their "healthy" claim).
- [ ] Operator confirms OMP skill mapping (which of the 3 skills to enable/port) — required before OMP takes orchestration.

## Rollback
This file is additive. Delete it to roll back; no system config changed.
