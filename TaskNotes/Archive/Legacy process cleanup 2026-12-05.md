---
id: 20261205-legacy-process-cleanup
title: Legacy process + catalog cleanup
status: done
priority: normal
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
owner: opencode
next_agent: none
progress: "Done: stale spawn paths repaired, orphaned opencode service removed, live agents and cron services untouched."
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:45:00Z
dateModified: 2026-12-05T22:45:00Z
---

Operator instruction 2026-12-05: "REMOVE LEGACY PROCESSES", then "a + B" approving both the Obsidian-side opencode stack (A) and the stale pinned-binaries (B).

## What was removed / repaired

| Item | Before | After |
|---|---|---|
| `agent-manager` catalog `pi.json` `binary` | `/home/amti/.local/bin/pi@1795648245369114050` — **file did not exist**; every `spawn --tool pi` resolved a dead path | `/home/amti/.local/bin/pi` → `~/.pi/agent/bin/pi` |
| catalog `hermes.json` `binary` | `hermes@1795639312717871814` — nonexistent | `/home/amti/.local/bin/hermes` |
| catalog `opencode.json` `binary` | `/home/amti/.opencode/bin/opencode@499162500000000000` — nonexistent | `/home/amti/.opencode/bin/opencode` |
| `opencode serve --service` (pid 22719) + pty daemon (22789) | running, port 127.0.0.1:49374 held, no client connected | killed; port released (0 listeners) |

Backups: `~/backups/am-catalogs-20261205-223942/` (all three catalogs, pre-change).

## Deliberately NOT removed

**Obsidian Copilot backend (pids 20650 `opencode acp --print-logs`, 20660 `opencode serve --stdio`)** — not legacy weight. Evidence: `copilot` is the **first entry** in the vault's active `community-plugins.json`; 20650 is a direct child of Obsidian (20486); ports 44663 ↔ 54934 are an established loopback pair between them, i.e. the plugin is actively using it. Removing it would break Obsidian's Copilot pane until reload. Correct path if it's unwanted: disable the plugin in Obsidian settings (operator action), not SIGKILL of its child — the plugin respawns it.

Also left running (all load-bearing): llama router/embeddings/Ornith (pids 1818, 1816, 8658), `obsidian-state-save.sh` (1904), `vault-watch.sh` (1905), Obsidian itself (20486 + children), pi-bolt (6106), pi-agent (7208), omp session (4257/4385).

## Verification

- All three catalog `binary` paths now resolve (`os.path.exists` → true ×3).
- AM `spawn --tool pi` succeeded: session `859527b8` went `starting → running → dead → deleted`; then killed and deleted, leaving `rescheck entries remaining: 0`.
- Live sessions intact after cleanup: `797ec5cf` (pi-bolt), `2be7e1bc` (pi-agent), `726aae52` (this omp session).
- `omp --resume` process (4257) untouched throughout.

## Rollback
Restore catalogs from `~/backups/am-catalogs-20261205-223942/`; restart `opencode serve --service` from whatever launched pid 22675 (konsole shell — operator action, origin not identified).

## Progress
- 2026-12-05T22:45:00Z | OpenCode | done | stale catalog paths repaired (backed up), orphaned opencode service killed, AM spawn resolution proven then test session deleted; Copilot plugin backend left running with evidence | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
