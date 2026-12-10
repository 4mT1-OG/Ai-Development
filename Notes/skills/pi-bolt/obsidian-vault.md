# Obsidian Vault Tools

**Vault path:** `AiResearch/Notes/skills/pi-bolt/obsidian-vault.md`
**Source:** `AiResearch/agent-memory/References/skills/pi-bolt/obsidian-vault/SKILL.md`

## Purpose

Work with Obsidian vaults — read, search, write, and list notes inside a vault path.

## Vault root

Default vault root is `/home/amti/AiResearch` (vault ID `703d513bbfe9687d`).

## Tools

| Tool | Parameters | Behavior |
|---|---|---|
| `read-file` | `path` | Returns UTF-8 contents of the note |
| `search-notes` | `query` | Recursively scans vault, returns paths containing query (case-insensitive) |
| `write-note` | `path`, `content` | Creates parent directories as needed, writes content to the note |
| `list-notes` | `path` | Returns vault-relative paths of every note under `path` |

## Slash commands

```
/read-file AiResearch/Welcome.md
/search-notes unsloth
/write-note AiResearch/Notes/Ideas.md # My new idea
/list-notes .
```

## Implementation notes

- All file access uses Node's `fs/promises` against resolved vault root — works regardless of whether Obsidian Desktop is running
- `search-notes` reads each candidate file and does case-insensitive substring match; does not depend on Obsidian's IndexedDB index

## Related notes

- `skills/pi-bolt/obsidian-cli.md` — Obsidian CLI (requires desktop app)
- `skills/pi-bolt/obsidian-headless.md` — Obsidian Headless sync/publish
