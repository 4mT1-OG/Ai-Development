---
title: Skill Registry - Single Source of Truth
date: 2026-12-08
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
| defuddle | Pi-Bolt | References/skills/pi-bolt/defuddle/ |
| json-canvas | Pi-Bolt | References/skills/pi-bolt/json-canvas/ |
| knap | Pi-Bolt | References/skills/pi-bolt/knap/ |
| obsidian-bases | Pi-Bolt | References/skills/pi-bolt/obsidian-bases/ |
| obsidian-cli | Pi-Bolt | References/skills/pi-bolt/obsidian-cli/ |
| obsidian-headless | Pi-Bolt | References/skills/pi-bolt/obsidian-headless/ |
| obsidian-markdown | Pi-Bolt | References/skills/pi-bolt/obsidian-markdown/ |
| obsidian-vault | Pi-Bolt | References/skills/pi-bolt/obsidian-vault/ |
| ponytail | Pi-Bolt | References/skills/pi-bolt/ponytail/ |
| archify | Pi | References/skills/pi/archify/ |
| archify-pr | Pi | References/skills/pi/archify-pr/ |

## Loading

Agents load skills directly from their config directories (outside vault) which symlink to References/skills/:
- **OMP**: ~/.config/omp/skills/ -> References/skills/OMP/
- **Pi-Bolt**: ~/.pi-memory/skills/ -> References/skills/pi-bolt/
- **Pi**: ~/.config/pi/skills/ -> References/skills/pi/

## Vendor Backups

Original vendor sources preserved in Archive/skill-vendor-backups/:
- archify/ (full vendor source)
- archify-pr/ (full vendor source)
