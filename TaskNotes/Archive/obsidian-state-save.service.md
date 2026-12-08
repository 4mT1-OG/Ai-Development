---
id: cron-obsidian-state-save
unit: obsidian-state-save.service
state: active
cadence: 5s poll (acted on transition only)
owner: opencode
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "systemctl --user is-active obsidian-state-save && systemctl --user status obsidian-state-save --no-pager"
what: Watches the Obsidian process. On close, tars the vault to ~/backups/AgentMemory-<ts>.tar.gz and records open/close to ~/.config/obsidian/state.log.
health: active, enabled; recent close event 2026-12-05T11:51:11Z produced AgentMemory-20261205-115111.tar.gz
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified active; snapshot on close works. Known defect: VAULT is hardcoded to /home/amti/AgentMemory, which no longer exists (retired legacy path), so snapshots capture nothing."
---

## Known defect (carried, not fixed)
`obsidian-state-save.sh` line 10: `VAULT="/home/amti/AgentMemory"` — the retired legacy vault. The active vault is `/home/amti/AiResearch`. So the close-time snapshot is empty/stale, and the "backups" it writes are not of the live vault.

The real backup is the **hourly obsidian-git auto-commit** (see `obsidian-git-auto-backup`), which does cover `AiResearch`.

Fix is a one-line change + restart, but it touches a user script outside the vault — operator approval first.

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab from live systemd state; defect recorded rather than silently patched | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
