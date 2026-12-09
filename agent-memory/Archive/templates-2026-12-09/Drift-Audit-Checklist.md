---
title: Drift Audit Checklist
date: 2026-12-05
status: active
owner: opencode
---

# Drift Audit Checklist (skills/paths/services)

Run when configs change, after migration, or weekly.

## Paths/config
- [ ] `~/.pi/agent/hermes-memory-config.json` memoryDir points to active vault (`/home/amti/AiResearch/AgentMemory/.pi-memory`)
- [ ] `~/.pi-bolt/agent/settings.json` skill paths exist
- [ ] `~/.config/opencode/AGENTS.md` points to active vault; Hesa marked legacy
- [ ] `vault-watch.service` watches active vault
- [ ] No unexpected active paths still pointing to Hesa (except legacy marker)

## Skills
- [ ] Pi-Bolt configured skills exist on disk (9)
- [ ] Vault library copies match registry
- [ ] OpenCode/global skills present (`work-handoff`, `archify`, `archify-pr`)
- [ ] No unreviewed new skill added without registry update

## Services/health
- [ ] `vault-watch` active
- [ ] `llama-router` healthy on `127.0.0.1:9931`
- [ ] n8n state matches decision (disabled if superseded)
- [ ] disk/VRAM not constrained for intended model load

## Memory/state
- [ ] MEMORY.md / USER.md present in active `.pi-memory`
- [ ] runtime DB wal/shm files not staged for git
- [ ] ACTIVE-TASKS updated for material actions

## Evidence
- Record command outputs/paths in `AgentMemory/Reports/YYYY-MM-DD-drift-audit.md`.
