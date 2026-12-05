---
title: Skill Registry (audit)
date: 2026-12-05
status: draft-proposal
owner: opencode
---

# Skill Registry — 2026-12-05

Read-only audit + restore action recorded. No originals deleted.

## Problem
No single reviewable index of active skills/owners/risks.

## Proposed solutions
### Option A (recommended): Maintain this registry + weekly drift check
- Update registry on every skill change; mark owner/status/duplicates.

### Option B: Ad-hoc memory
- No file; drift repeats.

**Recommendation:** Option A.

## Active / configured

| Skill | Owner agent | Runtime/source path | Vault copy | Status | Notes |
|---|---|---|---|---|---|
| work-handoff | OpenCode | `~/.config/opencode/skills/work-handoff/SKILL.md` | (reference in plan) | active | updated v2; has references/protocol.md |
| archify | OpenCode (global) | `~/.agents/skills/archify/SKILL.md` | no | active | doctor passed on install |
| archify-pr | OpenCode (global) | `~/.agents/skills/archify-pr/SKILL.md` | no | active | companion to archify |
| obsidian-vault | Pi-Bolt | `AiResearch/AgentMemory/.pi-memory/skills/obsidian-vault/SKILL.md` | `AgentMemory/Skills/pi-bolt/obsidian-vault/` | restored | was missing in AiResearch; copied from backup 20261127 |
| defuddle | Pi-Bolt | `.../.pi-memory/skills/defuddle/SKILL.md` | `AgentMemory/Skills/pi-bolt/defuddle/` | restored |  |
| json-canvas | Pi-Bolt | `.../.pi-memory/skills/json-canvas/SKILL.md` | `AgentMemory/Skills/pi-bolt/json-canvas/` | restored | duplicate exists in Hesa/copilot/skills |
| knap | Pi-Bolt | `.../.pi-memory/skills/knap/SKILL.md` | `AgentMemory/Skills/pi-bolt/knap/` | restored |  |
| obsidian-bases | Pi-Bolt | `.../.pi-memory/skills/obsidian-bases/SKILL.md` | `AgentMemory/Skills/pi-bolt/obsidian-bases/` | restored | duplicate in Hesa/copilot/skills |
| obsidian-cli | Pi-Bolt | `.../.pi-memory/skills/obsidian-cli/SKILL.md` | `AgentMemory/Skills/pi-bolt/obsidian-cli/` | restored |  |
| obsidian-headless | Pi-Bolt | `.../.pi-memory/skills/obsidian-headless/SKILL.md` | `AgentMemory/Skills/pi-bolt/obsidian-headless/` | restored |  |
| obsidian-markdown | Pi-Bolt | `.../.pi-memory/skills/obsidian-markdown/SKILL.md` | `AgentMemory/Skills/pi-bolt/obsidian-markdown/` | restored | duplicate in Hesa/copilot/skills |
| ponytail | Pi-Bolt/Hermes overlap rule | `.../.pi-memory/skills/ponytail/SKILL.md` | `AgentMemory/Skills/pi-bolt/ponytail/` | restored | keep as only shared overlap (per prior rule) |
| work-handoff | OpenCode | `~/.config/opencode/skills/work-handoff/SKILL.md` (+references/) | `AgentMemory/Skills/opencode/work-handoff/` | copied (vault backup) | active; canonical runtime remains ~/.config/opencode/skills |
| archify | OpenCode (global) | `~/.agents/skills/archify/SKILL.md` | `AgentMemory/Skills/opencode/archify/` | copied (vault backup) | active global skill |
| archify-pr | OpenCode (global) | `~/.agents/skills/archify-pr/SKILL.md` | `AgentMemory/Skills/opencode/archify-pr/` | copied (vault backup) | active global skill |

## Excluded / isolated
| Skill set | Owner | Status | Notes |
|---|---|---|---|
| Hermes skills (74) | Hermes | excluded/isolated | decision 2026-12-05: leave as-is, do not migrate into vault |

## Duplicates / drift to decide
- json-canvas / obsidian-bases / obsidian-markdown exist in Hesa/copilot/skills and Pi-Bolt skill set. Pick one source of truth.
- archify exists in `~/.agents/skills` and in `~/Desktop/hermes-agent-main/optional-skills/creative/archify` (Hermes source tree). No action.

## Gaps
- Pi main: no dedicated skills loaded; has packages (web-access, goal-x, tool-repair, pi-hermes-memory) but skill files not audited here.
- MEMORY.md/USER.md missing in active `.pi-memory` (only db files present).
- Obsidian/Claudian UI smoke pending (operator).

## Action taken (approved)
- Copied 9 Pi-Bolt skills from backup source `/home/amti/backups/hesa-backup-20261127-173003/Hesa/AgentMemory/.pi-memory/skills/` to:
  - runtime path: `/home/amti/AiResearch/AgentMemory/.pi-memory/skills/` (restores configured paths)
  - vault library: `/home/amti/AiResearch/AgentMemory/Skills/pi-bolt/`
- No originals deleted. No config changed.