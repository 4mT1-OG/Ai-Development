# Archived: pi-hermes-memory (2026-12-09)

Removed on operator request so the **Obsidian vault is the only source of truth**.

| Was | Now |
|---|---|
| `agent-memory/.pi-memory/MEMORY.md` | `agent-memory/MEMORY.md` (visible vault note) |
| `agent-memory/.pi-memory/USER.md` | `agent-memory/USER.md` (visible vault note) |
| `agent-memory/.pi-memory/sessions.db` + store | runtime data, `/tmp/opencode/hermes-memory-2026-12-09/` |
| `~/.pi/agent/hermes-memory-config.json` | removed (archived in `/tmp/opencode/hermes-memory-2026-12-09/`) |
| `pi-hermes-memory` npm dependency | uninstalled (`~/.pi/agent/npm`) |
| `.pi-memory/skills` symlink | removed; Pi-Bolt now uses `agent-memory/References/skills/pi-bolt` |

No agent reads `.pi-memory` or `hermes-memory-config.json` any more. Runtime copies are in `/tmp/opencode/` (ephemeral) if recovery is ever needed.
