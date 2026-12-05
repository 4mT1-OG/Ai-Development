---
title: Drift Audit
date: 2026-12-05
status: completed
owner: opencode
---

# Drift Audit — 2026-12-05

## Result: PASS (no drift detected)

| Check | Result | Evidence |
|---|---|---|
| Pi memoryDir points to AiResearch | PASS | `~/.pi/agent/hermes-memory-config.json` -> `/home/amti/AiResearch/AgentMemory/.pi-memory` |
| Pi-Bolt skill paths exist | PASS | 9 configured, 0 missing |
| OpenCode AGENTS points to AiResearch | PASS | contains AiResearch memory/proposals paths; Hesa marked legacy |
| vault-watch targets AiResearch | PASS | `ExecStart=/home/amti/scripts/vault-watch.sh /home/amti/AiResearch` |
| vault-watch active | PASS | `active` |
| llama-router health | PASS | `127.0.0.1:9931` -> `{"status":"ok"}` |
| n8n state matches decision | PASS | `inactive` (disabled, superseded) |
| MEMORY.md / USER.md present | PASS | 44404 B / 14329 B in active `.pi-memory` |
| OpenCode skills present | PASS | `work-handoff`, `archify`, `archify-pr` |

## Notes
- Hermes excluded by decision (not audited for integration).
- Obsidian/Claudian UI smoke remains operator-pending.
- AM delivery to idle Pi TUI session was queued in earlier test (TST-005 partial); direct CLI smoke passed.
