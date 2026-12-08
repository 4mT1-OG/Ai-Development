---
title: Skill Source-of-Truth Policy (proposal)
date: 2026-12-05
status: superseded
owner: opencode
---

# Skill Source-of-Truth Policy

## Problem
Skills drift across runtime dirs, vault copies, and agent configs.

## Proposed solutions
### Option A (recommended): Registry + vault library + explicit runtime pointers
- Registry is index; vault library holds reviewed copies; runtime paths are explicit.
- Any change: propose -> copy to vault -> update registry -> test -> promote.

### Option B: Runtime-only skills (no vault copy)
- Simpler, but no review/audit trail and easy drift.

**Recommendation:** Option A.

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

## Superseded 2026-12-06 (Phase 3, data-management plan)
Option A is implemented: registry maintained in this file + `skill-registry.md`, vault library holds reviewed copies for **all** OpenCode skills (3/3 backed up, cmp-verified), runtime paths explicit in each agent's `settings.json`. No further action; kept for the audit trail. Operator decision still open on the duplicate skills and the `Skills/pi-agent/` mislabel.
