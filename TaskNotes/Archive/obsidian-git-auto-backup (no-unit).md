---
id: cron-obsidian-git-autobackup
unit: no-unit
state: active
cadence: hourly (commits land at :58:15Z); push on demand
owner: opencode
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "cd /home/amti/AiResearch && git log -1 --format='%ci %s' && git status -sb | head -1"
what: obsidian-git plugin auto-commits the vault hourly with message "Auto-backup: <UTC ts>". Remote origin/4mT1-OG/Ai-Development, 0 unpushed commits.
health: last commit 2026-12-05T21:58:15Z; 1070 tracked files; working tree has only expected M files
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified committing hourly and fully pushed. This is the real vault backup — obsidian-state-save's tar snapshots are of a retired path."
---

## Note
Plugin settings confirmed in `.obsidian/plugins/obsidian-git/main.js`: default `commitMessage` is `"vault backup: {{date}}"` while the live commits say `Auto-backup: ...`, so a **user override** is in effect — the runtime `data.json` was not present under the vault's plugin dir, meaning settings live in Obsidian's app-data profile. `autoSaveInterval`/`autoPushInterval` defaults are 0 (off); the hourly commits therefore come from a different setting or hook, another `no-unit` job whose source is unconfirmed.

Consequence for rollback: any change is recoverable from `git log` back to the first `Auto-backup` commit, and further back manually.

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab from git history + plugin defaults | next: none
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
