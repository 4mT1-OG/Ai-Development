# Pi Configuration

**Vault path:** `AiResearch/Notes/pi-config/pi-config.md`

## Settings locations

- `~/.pi-bolt/agent/settings.json` — pi-bolt agent settings
- `~/.pi/agent/settings.json` — ~/.pi agent settings

## pi-bolt agent settings

Key settings: defaultProvider=radius, defaultModel=recursive/flint. Packages include pi-workflow, codemode, pi-codemode, pi-advisor. Extensions: llama-server.ts, obsidian-vault/index.ts. Skills: obsidian-vault, json-canvas, knap, ponytail, workflow-guide, etc.

## Fix applied

Removed duplicate `pi-extensible-workflows` entries from `~/.pi/agent/settings.json` that were crashing the `pi` CLI with tool conflicts. Kept `npm:pi-extensible-workflows` only.

## Related notes

- `pi-packages/pi-packages-inventory.md`
- `pi-workflow/pi-workflow-overview.md`
