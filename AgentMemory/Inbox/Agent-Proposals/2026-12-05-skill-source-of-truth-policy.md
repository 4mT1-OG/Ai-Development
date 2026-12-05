---
title: Skill Source-of-Truth Policy (proposal)
date: 2026-12-05
status: proposed
owner: opencode
---

# Skill Source-of-Truth Policy

## Goal
Prevent skill drift. Make every active skill reviewable in the vault while keeping runtime paths explicit.

## Policy (proposed)
- **Registry is canonical index:** `AgentMemory/Inbox/Agent-Proposals/2026-12-05-skill-registry.md` (or promoted `AgentMemory/Decisions/skill-registry.md` after approval).
- **Vault library is canonical copy:** `AgentMemory/Skills/<agent-or-shared>/<skill>/` holds reviewed copies.
- **Runtime paths are explicit pointers:**
  - OpenCode: `~/.config/opencode/skills/` (local) and `~/.agents/skills/` (global) — active runtime.
  - Pi-Bolt: `/home/amti/AiResearch/AgentMemory/.pi-memory/skills/` — active runtime (configured in `~/.pi-bolt/agent/settings.json`).
  - Pi (main): no skills configured; packages/extensions tracked separately.
  - Hermes: excluded/isolated; not mirrored into active vault unless decision changes.
- **Change flow:** propose -> copy to vault library -> update registry -> test -> (if needed) update runtime path/config with approval -> record evidence.
- **No silent drift:** do not hand-edit runtime copies without updating vault copy + registry.
- **Duplicates:** mark in registry; one owner/source per skill.

## Current state (2026-12-05)
- Pi-Bolt 9 skills: runtime + vault library synced.
- OpenCode/global 3 skills: runtime active; vault backup copy exists.
- Hermes 74: excluded as-is.
