---
title: Setup Audit Report (post-migration)
date: 2026-12-05
status: draft
owner: opencode
related:
  - "[[2026-12-05-skill-vault-audit-integration-plan]]"
  - "[[migration-hesa-to-airesearch-plan]]"
---

# Setup Audit Report — 2026-12-05

## Scope
Read-only audit after Hesa→AiResearch migration (Phase A–C) + live smoke tests. Covers OpenCode, Pi, Pi-Bolt, Agent Manager, llama.cpp/n8n, skills, and vault state. Hermes inventoried but **excluded** from active orchestration (decision: leave Hermes skills as-is).

## Evidence (observed)
- Date: 2026-12-05 04:28 GMT
- Active vault: `/home/amti/AiResearch` (Hesa marked legacy, untouched)
- Services: `vault-watch active` (watching AiResearch), `llama-router active` (`:9931`), `embeddings-server active` (`:9933`), `n8n active` (`127.0.0.1:5678` loopback)
- Versions: `pi 1.6.1`, `pi-bolt 1.6.0 (Pi-Bolt 1.3.1)`, `opencode v2.4.2`
- AiResearch git: not initialized

## Agent inventory

| Agent | Role (current) | Runtime/model | Config | Status |
|---|---|---|---|---|
| OpenCode | orchestrator/critique; verifies evidence | opencode provider (upstream unknown) | `~/.config/opencode/AGENTS.md` → AiResearch pointers | PASS (config switched) |
| Pi (main) | read/research | local Ornith-1.5-9B-Q4_K_M via llama-server `:9931` | `~/.pi/agent/hermes-memory-config.json` memoryDir → AiResearch | PASS (live smoke: listed AiResearch `.pi-memory`) |
| Pi-Bolt | vault executor/writer; reports to OpenCode | local Ornith-1.5-9B-Q4_K_M via llama-server `:9931` | `~/.pi-bolt/agent/settings.json` skill paths → AiResearch | PASS (live smoke: listed AiResearch `AgentMemory/*`) |
| Agent Manager | session control plane (send/wait/read/task/reserve) | hooks `~/.config/agent-manager/hooks.toml` | AM tools available | PASS (session list/read used) |
| Hermes | isolated/excluded for now | `~/.hermes/config.yaml` (own model/config) | `~/.hermes/skills` (74 skills) | NOT TESTED / EXCLUDED |

## Skills inventory

| Location | Count | Items / notes |
|---|---:|---|
| `~/.config/opencode/skills/` | 1 | `work-handoff` (v2 operational + `references/protocol.md`) |
| `~/.agents/skills/` | 2 | `archify`, `archify-pr` (global; doctor OK previously) |
| Pi-Bolt configured skill paths | 9 | obsidian-vault, defuddle, json-canvas, knap, obsidian-bases, obsidian-cli, obsidian-headless, obsidian-markdown, ponytail |
| Pi agent skills | 0 | no SKILL.md under `~/.pi/agent` |
| AiResearch `AgentMemory` skill files | 0 found | **gap vs Pi-Bolt configured paths** |
| Hesa `copilot/skills` | 3 | json-canvas, obsidian-bases, obsidian-markdown (overlap) |
| Hermes skills | 74 | left as-is, excluded (not migrated) |

## Extensions/packages
- Pi main: packages `rpiv-ask-user-question, pi-open-tui, pi-tool-repair, pi-web-access, pi-goal-x, pi-hermes-memory(git)`; loaded extension `llama-server.ts`. `obsidian-vault` extension present but not loaded.
- Pi-Bolt: `llama-server.ts`, `obsidian-vault/index.ts`.

## Migration/test results

| Phase/Test | Result | Evidence |
|---|---|---|
| Phase A backup | PASS | `/home/amti/backups/migration-airesearch-20261205-041116/` (Hesa.tar.gz, AiResearch.tar.gz, manifests, ROLLBACK.md) |
| Phase B copy | PASS | AgentMemory+docs copied to AiResearch; no overwrite/delete; after-copy manifest 60 files |
| Phase C config switch | PASS | pi memoryDir, pi-bolt 9 skill paths, opencode AGENTS, watcher service → AiResearch; config backups saved |
| Watcher on AiResearch | PASS | active; log shows AiResearch events |
| Pi-Bolt live smoke | PASS | `pi-bolt -p --no-session` listed `/home/amti/AiResearch/AgentMemory/*` |
| Pi live smoke | PASS | `pi -p --no-session` listed `/home/amti/AiResearch/AgentMemory/.pi-memory` contents |
| llama.cpp health | PASS | `:9931/health` ok |
| n8n bind | PASS | `127.0.0.1:5678` only |
| Obsidian/Claudian UI smoke | PENDING | operator action needed |

## Shortcomings (prioritized)

| ID | Issue | Severity | Fix direction |
|---|---|---|---|
| S1 | Pi-Bolt skill paths point into AiResearch `.pi-memory/skills/*` but SKILL.md files missing there | High | restore/copy skill files into vault skill library; update paths |
| S2 | MEMORY.md/USER.md absent in active `.pi-memory` | High | locate canonical source; copy by proposal/approval |
| S3 | No vault skill registry/source-of-truth | High | create registry + `AgentMemory/Skills/` library |
| S4 | Skill duplication/drift (copilot vs pi-bolt vs global) | Med | registry + owner per skill |
| S5 | Pi/Pi-Bolt need fresh sessions after config change | Med | restart sessions before real work |
| S6 | AiResearch not a git repo | Med | init after decision (audit trail) |
| S7 | Obsidian/Claudian UI not smoke-tested | Med | operator checklist |
| S8 | Runtime DB/wal files present in vault copy | Med | keep gitignore; don’t commit |
| S9 | Root clutter from legacy copy (odt/Untitled) | Low | archive by proposal |

## Recommended next actions (approval-gated)
1. Create skill registry + restore missing Pi-Bolt skill files into `AgentMemory/Skills/` (copy only).
2. Locate/copy canonical MEMORY.md/USER.md into active `.pi-memory` (proposal first).
3. Run TST-001..005 integration proof (Pi-Bolt write proposal, OpenCode verify, AM roundtrip).
4. Operator: Obsidian open AiResearch + Claudian read-only smoke.
5. Init git in AiResearch with same ignore rules (decision).

## Rollback
- Config backups: `/home/amti/backups/migration-airesearch-config-20261205-041429/`
- Data backups: `/home/amti/backups/migration-airesearch-20261205-041116/`
- Hesa intact: `/home/amti/Hesa` (legacy marker added).