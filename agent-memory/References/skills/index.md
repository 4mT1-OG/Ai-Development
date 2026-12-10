---
title: Skill Registry - Single Source of Truth
date: 2026-12-09
status: active
owner: omp
---

# Skill Registry

**Rule**: Every skill has exactly ONE owner. Skills live in References/skills/ ONLY.

## Skill Ownership Map

| Skill | Owner | Location |
|-------|-------|----------|
| team-utilisation | OMP | References/skills/OMP/team-utilisation/ |
| vault-review-extraction | OMP | References/skills/OMP/vault-review-extraction/ |
| work-handoff | OMP | References/skills/OMP/work-handoff/ |
| execution-router | OMP | References/skills/OMP/execution-router/ |
| defuddle | Pi-Bolt | References/skills/pi-bolt/defuddle/ |
| json-canvas | Pi-Bolt | References/skills/pi-bolt/json-canvas/ |
| knap | Pi-Bolt | References/skills/pi-bolt/knap/ |
| obsidian-bases | Pi-Bolt | References/skills/pi-bolt/obsidian-bases/ |
| obsidian-cli | Pi-Bolt | References/skills/pi-bolt/obsidian-cli/ |
| obsidian-headless | Pi-Bolt | References/skills/pi-bolt/obsidian-headless/ |
| obsidian-markdown | Pi-Bolt | References/skills/pi-bolt/obsidian-markdown/ |
| obsidian-vault | Pi-Bolt | References/skills/pi-bolt/obsidian-vault/ |
| ponytail | Pi-Bolt | References/skills/pi-bolt/ponytail/ |
| workflow-guide | Pi-Bolt | References/skills/pi-bolt/workflow-guide/ |

## Loading

`References/skills/` is the source of truth; agents load copies from their own config dirs:
- **OMP**: `~/.omp/agent/skills/` (from `References/skills/OMP/`)
- **OpenCode**: `~/.config/opencode/skills/` (from `References/skills/OMP/`)
- **Freebuff**: `~/.config/manicode/skills/` (from `References/skills/OMP/`) — when `--acp` available
- **Pi-Bolt**: `~/.pi-bolt/agent/settings.json` `skills[]` -> `References/skills/pi-bolt/`
- Exception: `execution-router` is OMP-only — do not copy it to OpenCode (`~/.config/opencode/skills/`) or Freebuff (`~/.config/manicode/skills/`) dirs.

## Skill Gap Proposal

Use when a task failed, was manual, unsafe, or slow and needs a new capability. One skill has one owner; add it to the map above before use.

### Skill Gap: <name>

- date:
- status: draft
- owner:

#### Trigger / problem
(What task failed, was manual, unsafe, or slow?)

#### Needed capability
- Input:
- Output:
- Constraints/guardrails:
- Owner agent:

#### Existing alternatives
-

#### Proposal
- Skill/tool/workflow to add or change:
- Source of truth path:
- Risk/rollback:

#### Acceptance / proof test
- [ ] Test case:
- [ ] Evidence:
- [ ] Validated by:
