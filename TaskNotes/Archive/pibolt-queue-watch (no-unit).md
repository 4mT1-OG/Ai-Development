---
id: cron-pibolt-queue-watch
unit: no-unit
state: active
cadence: 30 min, or up to 120 min when idle (backoff)
owner: Pi-Bolt
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "tail -1 AgentMemory/Reports/pibolt-queue-watch.log && cat AgentMemory/Reports/pibolt-queue-watch.state.json"
what: Scans TaskNotes cards + proposal inbox for actionable/unowned work, logs a line, and enforces a backoff (30m when work exists, up to 120m when none).
health: last run 2026-12-05T22:19:26Z, actionable=0, backoff 30m->30m; runs land at :26/:56 past the hour
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified running on schedule. Invocation source is UNIDENTIFIED — no systemd unit, no crontab, no live process."
---

## Unknown: what invokes this script?

Evidence gathered 2026-12-05T22:30Z:
- `systemctl --user list-unit-files` → no `pibolt-queue-watch` unit
- `crontab -l` for amti → **empty**; `/etc/cron.d/` has only `anacron` and `e2scrub_all`
- `pgrep -af 'queue-watch'` → **no process** (it is a short-lived script, not a daemon)
- log cadence is fixed at `:26` and `:56` past the hour, consistent with an external scheduler
- `agent-manager` automations could not be listed: `agent-manager automation` fails with `could not open a new TTY: open /dev/tty: no such device or address` in this non-interactive shell

**Implication:** one of the six recurring jobs cannot be inspected with the tools available here, so it is also the one most likely to stop silently. This is the concrete reason a vault-side cron tab is needed — the service manager only sees five of six.

**To resolve:** run `agent-manager` interactively and check its automations view, or have the operator confirm what schedules the script.

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab; invocation source recorded as unknown rather than guessed | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
