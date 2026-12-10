# Obsidian CLI

**Vault path:** `AiResearch/Notes/skills/pi-bolt/obsidian-cli.md`
**Source:** `AiResearch/agent-memory/References/skills/pi-bolt/obsidian-cli/SKILL.md`

## Purpose

Interact with Obsidian vaults using the Obsidian CLI to read, create, search, and manage notes, tasks, properties, and more. Also supports plugin and theme development.

## Requirements

Requires Obsidian to be open. Run `obsidian help` to check availability. The `obsidian` command ships with the Obsidian installer.

## Syntax

Parameters take a value with `=`. Quote values with spaces:

```bash
obsidian create name="My Note" content="Hello world"
```

Flags are boolean switches with no value:

```bash
obsidian create name="My Note" open overwrite
```

## Common patterns

```bash
obsidian read file="My Note"
obsidian create name="New Note" content="# Hello" open
obsidian append file="My Note" content="New line"
obsidian rename path="folder/note.md" name="New name"
obsidian move path="folder/note.md" to="archive/"
obsidian delete path="folder/note.md"
obsidian search query="search term" limit=10
obsidian daily:read
obsidian property:set name="status" value="done" file="My Note"
```

## Important notes

- The CLI exits with status 0 even when a command fails — read output before reporting success
- Use `rename` and `move`, not filesystem `mv`, so Obsidian can update links
- `delete` moves to trash; use `permanent` only when explicitly asked
- Prefer `create` and `append` over `eval` for writing note bodies

## Related notes

- `skills/pi-bolt/obsidian-vault.md` — Obsidian vault tools (works without desktop app)
- `skills/pi-bolt/obsidian-headless.md` — Obsidian Headless sync/publish
