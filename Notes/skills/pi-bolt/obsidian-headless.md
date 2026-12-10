# Obsidian Headless

**Vault path:** `AiResearch/Notes/skills/pi-bolt/obsidian-headless.md`
**Source:** `AiResearch/agent-memory/References/skills/pi-bolt/obsidian-headless/SKILL.md`

## Purpose

Sync and publish Obsidian vaults from the command line with Obsidian Headless (`ob`), without the desktop app. Works on servers, in CI, and in sandboxes.

## Before using

Check availability with `ob --help`. Requires Node.js 22 or later. Install with `npm install -g obsidian-headless`.

Sync and Publish each need an active subscription on the user's account.

## Sync commands

```bash
ob sync-list-remote                                  # remote vaults
ob sync-list-local                                   # local vaults
ob sync-setup --vault "Research" --path ~/vaults/research
ob sync --path ~/vaults/research                     # sync once
ob sync --path ~/vaults/research --continuous        # keep syncing
ob sync-status --path ~/vaults/research
ob sync-unlink --path ~/vaults/research              # disconnect
```

## Publish commands

```bash
ob publish-list-sites
ob publish-setup --site my-notes --path ~/vaults/research
ob publish --path ~/vaults/research --dry-run
ob publish --path ~/vaults/research --yes
```

`ob publish` includes only notes with `publish: true` in their properties. `--all` includes every file.

## Important notes

- `ob` only syncs and publishes files. To read or change notes without the app, edit files directly.
- Don't use desktop app's Sync and Headless Sync for the same vault on the same device (causes conflicts)
- Ask the user before first sync; back up the vault folder first

## Related notes

- `skills/pi-bolt/obsidian-vault.md` — read/write notes without desktop app
- `skills/pi-bolt/obsidian-cli.md` — control a running Obsidian desktop app
