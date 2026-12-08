---
id: cron-vault-watch
unit: vault-watch.service
state: active
cadence: every 30s (poll)
owner: opencode
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "systemctl --user is-active vault-watch && systemctl --user status vault-watch --no-pager"
what: Logs every vault file change to ~/.local/state/vault-watch.log, splitting NOTABLE (notes) from churn (.obsidian, .git, DBs). Detects silent writes by plugins/agents.
health: active, enabled; PID 1905; startup 2026-12-05T20:41:10Z
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified active and logging; canonical recurring job, not a task."
---

## Note
Long-running (`Type=simple`), not a timer. Restart: `systemctl --user restart vault-watch`.
Log location `~/.local/state/vault-watch.log` is **outside** the vault, so it is not backed up by the hourly git commit — only by the obsidian-close tar snapshot.

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab from live systemd state | next: none
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
