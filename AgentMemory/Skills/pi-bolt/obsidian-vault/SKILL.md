---
name: obsidian-vault
description: Work with Obsidian vaults — read, search, write, and list notes inside a vault path (e.g., /home/amti/AiResearch). Use when you need Pi to read or modify notes stored in an Obsidian vault.
---

# Obsidian Vault Tools

This skill exposes tools and slash commands for working with notes that live
inside an **Obsidian vault** — a folder registered in
`~/.config/obsidian/obsidian.json` (e.g. vault `703d513bbfe9687d` →
`/home/amti/AiResearch`; the former vault `a0ec700cb6d169de` → `/home/amti/Hesa`
is retired and no longer used).

## What it does

- **Read** a note from the vault.
- **Search** note titles and bodies for a text query.
- **Write** (create or overwrite) a note in the vault.
- **List** all notes under a vault path.

## When to use

Use this skill when the user asks Pi to look at, search, create, or update
files inside their Obsidian vault. The vault root is configured in the
companion extension, so the user can refer to notes by a vault-relative path
like `AiResearch/MyNote.md` or just `MyNote.md`.

## Vault root

The default vault root is `/home/amti/AiResearch` (vault ID `703d513bbfe9687d`).
Paths passed to the tools/commands may be written as:

- `MyNote.md` — relative to the vault root
- `AiResearch/MyNote.md` — with the vault name prefix (stripped automatically)
- `Vault/AiResearch/MyNote.md` — fully-qualified (also stripped)
- `Hesa/MyNote.md` — retired-vault spelling, still accepted and stripped
  (legacy compatibility only; do not write new notes this way)

Files with extensions `.md`, `.txt`, and `.markdown` are treated as notes;
dot-directories such as `.obsidian` are ignored during listing/search.

## Tools

The companion extension registers four tools:

| Tool | Parameters | Behavior |
|---|---|---|
| `read-file` | `path` | Returns the UTF-8 contents of the note. |
| `search-notes` | `query` | Recursively scans the vault and returns paths whose contents contain the query (case-insensitive). |
| `write-note` | `path`, `content` | Creates parent directories as needed and writes `content` to the note. |
| `list-notes` | `path` | Returns vault-relative paths of every note under `path` (use `.` for the root). |

## Slash commands

The extension also registers matching slash commands so the user can drive the
same operations interactively:

```
/read-file AiResearch/Welcome.md
/search-notes unsloth
/write-note AiResearch/Notes/Ideas.md # My new idea
/list-notes .
```

Each command prints its result (or an error) via a UI notification.

## Notes on implementation

- All file access is done with Node's `fs/promises` against the resolved
  vault root, so it works regardless of whether Obsidian is running.
- `search-notes` reads each candidate file and does a case-insensitive
  substring match; it does not depend on Obsidian's IndexedDB index.
- Errors are surfaced to the model/UI rather than thrown, so a missing note
  or permission problem produces a readable message instead of crashing the
  tool call.