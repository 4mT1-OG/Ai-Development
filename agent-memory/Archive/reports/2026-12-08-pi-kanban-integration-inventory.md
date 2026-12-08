# Pi Kanban Integration — Inventory & Gap Report

- **Date:** 2026-12-08T18:05:00Z (snapshot; vault is being actively edited by omp — state observed at 18:00Z, 18:02Z, 18:03Z)
- **Author:** Pi
- **Related goal:** Fully integrate Pi agent into AiResearch Kanban board (obtained + completed)
- **Authoritative process:** `agent-memory/Processes/kanban-process.md` v3.0 (owner: omp)

---

## 1. Snapshot: Pi-routed items (as of 2026-12-08T18:03:28Z)

### 1.1 Cards with `next_agent: Pi` (routed to Pi, awaiting pickup)

| Card ID | Title | Status | assignees | next_agent | Board thread state |
|---|---|---|---|---|---|
| `20261208-setup-pi-agent` | Setup Pi Agent for Research Tasks | proposition | omp | **Pi** | omp→Pi "Task Assigned to Pi" (17:48, planning). **No reply from Pi on record.** |
| `20261208-obsidian` | Obsidian Relevance Ownership | proposition | omp | **Pi** | omp→Pi "Research Assigned" → **Pi→omp "Research Complete"** → omp→Operator "Ownership Defined" (all 17:48). Pi's work done on board; **card never moved off proposition.** |
| `20261208-skill` | Skill Vault Audit Integration Plan | proposition | omp | **Pi** | omp→Pi "Plan Assigned" → **Pi→omp "Plan Drafted"** → omp→Operator "Plan Ready" (all 17:48). **Card never moved off proposition.** |

### 1.2 Card dropped from Pi during live migration

| Card ID | Title | State at 18:00Z | State at 18:02Z (after schema rewrite) |
|---|---|---|---|
| `20261208-setup-message-commands` | Implement Message Board Commands | planning, owner=**Pi**, next=Pi | planning, assignees=**Pi-Bolt**, next=omp |

- All 10 task cards were rewritten at `2026-12-08T18:02:05Z` (schema `owner:` → `assignees:`/`next_agent:` per kanban-process v3.0). This card's ownership moved Pi → Pi-Bolt mid-flight.
- Board thread: omp→Pi-Bolt "Planning: Message Commands" (17:48) → omp→Pi-Bolt "Plan Approved" (in-progress, 17:48).

### 1.3 Messages addressed to `Pi` in `messages.db`

- 3 total, all created 2026-12-08 17:48:26, all still awaiting a mechanical pickup:
  1. thread `20261208-setup-pi-agent` — "Task Assigned to Pi" (planning) — **no Pi reply ever**
  2. thread `20261208-obsidian` — "Research Assigned" (planning) — Pi replied 17:48
  3. thread `20261208-skill` — "Plan Assigned" (planning) — Pi replied 17:48

---

## 2. Diagnosis: why delegated tasks are not "obtained and completed" by Pi

1. **No Pi pickup loop.** Only `scripts/pibolt-kanban-scanner.sh` exists, and it: (a) scans only cards with `owner == 'Pi-Bolt'`, (b) knows nothing about `messages.db` threads addressed to Pi, (c) was already broken by the 18:02Z schema migration (no card has an `owner` field anymore — it now scans on a dead field). Nothing on the system polls for Pi-routed work; messages to `Pi` sit pending until a human/session happens to look.
2. **Dual-tracking drift (process v3.0 §12 weak spot #3, observed live).** For `20261208-obsidian` and `20261208-skill`, the board thread reached verification but the card stayed at `proposition`/`next_agent: Pi`. Card state and message-board state disagree; the board is where Pi already completed research.
3. **Silent reassignment.** `20261208-setup-message-commands` moved from Pi to Pi-Bolt with no Progress entry, no `/assign` command, no message to Pi.
4. **No Pi-side write-back path.** The completion protocol (`/done [evidence]` → verification) and `process-message-commands.sh` exist, but nothing routes a Pi completion back onto the card's `## Progress` / status; Pi's role per v3.0 RACI (research/plans/subtasks) has no scripted loop behind it.
5. **Stale docs.** `ACTIVE-TASKS.md` and BOARD.md reference `AgentMemory/...`; the live dir is `agent-memory/...`. Not blocking, but reconciliation must use live paths.

## 3. What "integrated" means (from kanban-process v3.0 RACI)

- **Pi = Research/Planning**: receive task.ready → clarify goal (pi-goal-x) → research + evidence → draft plan with atomic subtasks → emit plan.ready + evidence pack (v3.0 §2.2).
- Integration therefore needs: (a) a Pi pickup mechanism over cards (`next_agent`/`assignees` = Pi, actionable statuses) AND message-board threads to Pi; (b) a Pi completion write-back that updates card `## Progress`, thread, and status per the frozen status set (no new statuses/fields).

---
*Evidence basis: `TaskNotes/Tasks/*.md` frontmatter scanned 2026-12-08T18:03:28Z; `TaskNotes/Messages/messages.db` queried same timestamp; `agent-memory/Processes/kanban-process.md` v3.0.*