---
title: Drift Audit (Antigravity Migration) — 2026-12-09
date: 2026-12-09
process: agent-memory/References/processes/drift-audit.md (v2.1)
auditor: antigravity
result: Config/skills/vault/DB/resources PASS; 6 systemd timers inactive; 50 stress-test cards missing next_agent
---

# Drift Audit (Antigravity Migration) — 2026-12-09

Post-migration audit of `drift-audit.md` v2.1 (read-only checks A–H).

## Results

| Check | Expected | Actual | Result |
|---|---|---|---|
| A1 vault is git work tree | true | true | PASS |
| A2 legacy vault present, not written | present / clean | `/home/amti/Hesa` present, no legacy writes in live configs | PASS |
| A3 no stale `AgentMemory/` paths | clean | clean across scripts, `References/`, and live configs | PASS |
| B1 MEMORY/USER present | present | `agent-memory/MEMORY.md` and `USER.md` present | PASS |
| B2 hermes-memory removed | absent | no `.pi-memory`, no `hermes-memory-config.json`, no npm dep | PASS |
| C1 `AGENTS.md` pointers resolve | all exist | all paths in `~/.gemini/config/AGENTS.md` and `~/.omp/AGENTS.md` exist | PASS |
| C2 Antigravity `skills.json` + Pi-Bolt skills exist | all exist | `References/skills/OMP` exists; 9/9 Pi-Bolt skills exist | PASS |
| D1 every skill folder has `SKILL.md` | all | all | PASS |
| D2 Antigravity `skills.json` points to `References/skills/OMP` | present | `~/.gemini/config/skills.json` resolves to `References/skills/OMP` | PASS |
| D3 Pi-Bolt configured = registry rows | equal | 9 = 9 | PASS |
| D4 loaded/source skills free of stale paths | clean | `References/skills/OMP` and `~/.omp/agent/skills` clean | PASS |
| E1 core services & llama router | active+enabled / `{"status":"ok"}` | `vault-watch.service` active+enabled, `llama-router.service` active+enabled, `n8n.service` inactive, router `{"status":"ok"}` | PASS |
| E2 cron & daemon timers | active | `omp-cron.timer`, `pi-cron.timer`, `pi_bolt-cron.timer`, `operator-cron.timer`, `task-handover-daemon.timer`, `pibolt-kanban-scanner.timer` all `inactive` | **FAIL** (non-blocking for migration; timers not started) |
| F1 message DB integrity | ok | `integrity: ok` (1142 messages, 90 pending) | PASS |
| F2 task cards required fields | 0 bad | 64 total, 50 `handoff-storm-*.md` stress-test cards missing `next_agent` (14 regular cards ok) | **WARN/FAIL** (leftover stress-test artifacts) |
| G1 backup & git hygiene | recent / no runtime DB tracked | latest `Auto-backup: 2026-12-09T03:58:15Z`; no runtime DB tracked; `messages.db-wal` ignored | PASS |
| H disk / VRAM | disk < 85%, VRAM free | disk 63%; VRAM 6765 / 8192 MiB | PASS |

## Verification Tests Run

- `agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s` (from `/home/amti` and `/home/amti/AiResearch`): `SMOKE_OK`
- `agent-manager spawn --tool antigravity --name antigravity-smoke-test --directory /home/amti --prompt "Reply with exactly: SMOKE_OK"`: `SMOKE_OK` (test session cleaned up)
- `DRY_RUN=1 python3 agent-memory/Active/scripts/agent-cron.py Antigravity` and `omp`: exited 0
- `python3 agent-memory/Active/scripts/message-commands.py --self-test`: `self-test: 24 passed, 0 failed`
- `python3 -m py_compile agent-memory/Active/scripts/*.py scripts/*.py`: PASS
