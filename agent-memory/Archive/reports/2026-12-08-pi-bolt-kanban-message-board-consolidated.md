# Pi-Bolt + Kanban / Message Board — Consolidated Review

- **Date:** 2026-12-08 (snapshot ~18:07Z)
- **Author:** Pi-Bolt (consolidation of the pi-bolt abilities/integration review + kanban/message-board investigation)
- **Related:** `agent-memory/Processes/kanban-process.md`, `TaskNotes/Views/kanban-default.base`, `TaskNotes/Views/message-board.base`, `TaskNotes/Tasks/*.md`, `TaskNotes/Messages/messages.db`, `scripts/pibolt-kanban-scanner.sh`

---

## 1. Pi-Bolt abilities & integration (summary)

- Pi-Bolt is a standalone build of Pi: version string `1.7.0 (Pi-Bolt 1.4.0, linux-x64, JIT off)`.
- Install: `/home/amti/.pi-bolt/pi-bolt-linux-x64`; symlink `~/.local/bin/pi-bolt` → `~/.pi-bolt/pi-bolt-linux-x64.start`.
- Config dir: `/home/amti/.pi-bolt/agent` (`PI_CODING_AGENT_DIR`). `settings.json`: defaultProvider `radius`, defaultModel `recursive/flint`; extensions: `llama-server.ts` (llama.cpp router at `http://127.0.0.1:9931`), `obsidian-vault` (vault tools: `read-file`, `search-notes`, `write-note`, `list-notes`; blocks `obsidian://` reads); 9 Obsidian skills registered.
- Providers/models: radius (incl. Flint `recursive/flint`), openrouter, llama.cpp, nvidia, mistral.
- CLI: `install`, `remove`/`uninstall`, `update`, `list`, `config`, `auth`, `mcp`, `service`, `remote-control`, `doctor`, `compile`; modes text/json/rpc/acp/mcp; built-in tools: `read`, `bash`, `edit`, `write` (+`grep`/`find`/`ls`, off by default).
- Pi-Bolt-specific features (from its changelog/docs): remote-control service (`pi-bolt service …`, systemd user units), mobile UI kit (`pi-bolt mobile-ui check/preview`), subagent streaming to remote-control clients, RPC `get_providers`, Bun console.log isolation.
- `pi-bolt doctor` reports no problems.
- Legacy Pi is still installed separately at `/home/amti/.pi/agent` (`pi` → `/home/amti/.pi/agent/bin/pi`).

## 2. Kanban board

- View: `TaskNotes/Views/kanban-default.base` — filters: folder `TaskNotes/Tasks`, tag `task`, not `archived`; columns grouped by `status`: `proposition → planning → in-progress → verification → final-confirmation → done`.

## 3. Message board

- View: `TaskNotes/Views/message-board.base` — filters: folder `TaskNotes/Messages`, tag `task`, not `archived`; views: `Message Board` (group by `status`), `By Thread`, `By Agent`, `View`.
- DB: `TaskNotes/Messages/messages.db`. Threads keyed by task id (e.g., `20261208-fix-message-board`).
- Most task threads: **4 messages**, one per status transition: `proposition → planning → in-progress → verification`. (`20261205-pibolt-queue-watch`: 3 messages: `verification → verification → final-confirmation`.)

## 4. Q&A

### 4.1 Why 4 messages per task?

Each message corresponds to one kanban status transition (progress log), e.g. for `20261208-setup-cron-services`:

| # | message status | from → to | title |
|---|---|---|---|
| 1 | `proposition` | omp → Pi-Bolt | "New Proposition: Setup Cron Services for Automated Queue Processing" |
| 2 | `planning` | Pi-Bolt → omp | "Investigation Complete" |
| 3 | `in-progress` | Pi-Bolt → omp | "Cron Services Active" |
| 4 | `verification` | omp → Operator | "Verified" |

### 4.2 Why do proposition cards not advance?

Task cards in `TaskNotes/Tasks/*.md` still show stale `status:` values (e.g., `20261208-fix-message-board`, `20261208-setup-cron-services`, `20261208-obsidian`, `20261208-pi`, `20261208-skill` remain `status: proposition`) even though their message threads show progression to `verification`. Only a few cards advanced: `20261208-setup-message-commands` (`planning`), `20261208-omp-handover-omp-reintegration` (`in-progress`), `20261205-pibolt-queue-watch` (`verification`).

Root cause: the sync hook `scripts/on-task-status-change.sh` is broken — it calls a nonexistent `/home/amti/AiResearch/scripts/am-send-hook.sh` — and nothing wires it to task status changes anyway. So card status fields are never updated from message statuses.

## 5. Automation now in place

- systemd user units: `/home/amti/.config/systemd/user/pibolt-kanban-scanner.{service,timer}` — timer every 30 min (`OnBootSec=5min`, `OnUnitActiveSec=30min`, `Persistent=true`), service runs `/home/amti/AiResearch/scripts/pibolt-kanban-scanner.sh`.
- Scanner script: the earlier infinite loop (re-appending to `actionable` while iterating) is fixed; only the initial scan appends (line 43).

## 6. Open gaps

- Task card `status:` fields are not synced from message-board statuses (cards lag behind).
- `scripts/on-task-status-change.sh` broken (missing `am-send-hook.sh`), not wired.
- Messages addressed to `Pi` (e.g., `20261208-setup-pi-agent`) sit pending with no pickup loop.

---
*Evidence basis: `TaskNotes/Tasks/*.md` frontmatter; `TaskNotes/Messages/messages.db` (thread → status sequences); `TaskNotes/Views/*.base`; systemd user units; `scripts/pibolt-kanban-scanner.sh`.*
