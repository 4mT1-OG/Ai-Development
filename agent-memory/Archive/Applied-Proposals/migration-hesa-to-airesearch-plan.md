---
title: Migration Plan — Hesa (legacy) to AiResearch (active vault)
date: 2026-12-05
status: draft-proposal
tags:
  - migration
  - vault
  - work-handoff
  - agent-orchestration
related:
  - "[[work-handoff-set-v2-proposal]]"
  - "[[memory-hygiene-2026-12-04]]"
---

# Migration Plan: Hesa → AiResearch (Hesa kept as legacy)

> **Status:** Draft proposal. No moves/copies/config edits performed. Execute only with explicit approval per phase (T2).
> **Decision (user):** Keep `/home/amti/Hesa` as **legacy vault**. Make `/home/amti/AiResearch` the **active vault/workspace**. Incorporate all agents + testing at the same time.


## Problem
Hesa vault mixed legacy/active state; agent paths fragmented.

## Proposed solutions
### Option A (recommended)
- Phased migration (backup -> copy -> switch paths -> smoke tests) with Hesa kept as legacy.

### Option B
- Big-bang delete/move without backups.

**Recommendation:** Option A (completed; keep as record).

## 0) Current state (verified, read-only)

| Item | Current path / state |
|---|---|
| Legacy vault (canonical today) | `/home/amti/Hesa` (git repo, AgentMemory present, watcher baseline) |
| Target vault (near-empty) | `/home/amti/AiResearch` (Obsidian config + claudian/copilot/obsidian-git/tasknotes plugins; 2 empty `Untitled` dirs; no AgentMemory) |
| Pi memoryDir (config) | `/home/amti/Hesa/AgentMemory/.pi-memory` (`~/.pi/agent/hermes-memory-config.json`) |
| Pi-Bolt skills/memory refs | `/home/amti/Hesa/AgentMemory/.pi-memory/skills/*` in `~/.pi-bolt/agent/settings.json` |
| OpenCode global memory pointers | `~/.config/opencode/AGENTS.md` points to Hesa paths |
| Vault watcher | `vault-watch.service` watches `/home/amti/Hesa` |
| Git audit trail | `/home/amti/Hesa/.git` (local) |
| Pi-Bolt role (proposed) | Vault executor; reports directly to orchestrator (OpenCode) via Agent Manager + task record; no orchestration authority |

**Risk:** path changes touch Pi, Pi-Bolt, OpenCode, Obsidian, watcher, and git. DB files (`sessions.db*`, `.pi-hermes-locks.sqlite*`) are runtime-owned — copying while active can corrupt.

## 1) Migration objective / acceptance

**Objective:** AiResearch becomes the active Obsidian/agent vault; Hesa remains read-only legacy backup; all agents point to the new location; no data loss; each agent passes a smoke test.

**Acceptance (all required):**
- [ ] Full backup exists (tar/rsync snapshot) before any move; rollback path documented.
- [ ] `AgentMemory/` exists in AiResearch with identical content hash/manifest vs Hesa snapshot (excluding runtime db wal/shm handled safely).
- [ ] Pi `memoryDir` resolves to AiResearch path and `memory_search`/session tools load.
- [ ] Pi-Bolt loads extensions + obsidian-vault + skills from AiResearch paths; can read/write a proposal note (T1 test).
- [ ] OpenCode `AGENTS.md` pointers updated to AiResearch (legacy noted).
- [ ] Obsidian opens AiResearch and plugins load (Claudian read-only tools ON).
- [ ] `vault-watch` watches AiResearch; log shows startup.
- [ ] Git audit exists in AiResearch (or explicit decision documented); Hesa git untouched.
- [ ] Smoke tests recorded in ACTIVE-TASKS (`When | Who | What | Outcome / Follow-up`).
- [ ] Hesa left intact, marked legacy (no destructive delete).

## 2) Workstreams (parallel where safe; one agent per workstream)

| WS | Owner | Scope | Depends on |
|---|---|---|---|
| WS0 Freeze/backup | Orchestrator (+ Operator approval) | stop writers, backup, manifest | none |
| WS1 Data migration | Pi-Bolt (executor) / orchestrator | copy AgentMemory + needed vault files to AiResearch | WS0 |
| WS2 Config/path switch | Orchestrator | update Pi/Pi-Bolt/OpenCode/watcher paths | WS1 |
| WS3 Agent tests | Orchestrator + Pi + Pi-Bolt | smoke tests per agent (T1 handoffs) | WS2 |
| WS4 Obsidian/UI test | Operator + Orchestrator | open vault, plugins, Claudian read-only | WS1 |
| WS5 Cleanup/legacy mark | Orchestrator | mark Hesa legacy, update docs/tracking | WS3+WS4 |

## 3) Phase plan (horizon-limited; replan after each phase)

### Phase A — Freeze & backup (T2, approval required)
**Action | Why | Risk/rollback | Approve? yes/no**
- Stop/confirm idle: vault-watch, Pi/Pi-Bolt sessions, Obsidian (optional but safest for DB copy). | Prevent DB/config drift during copy. | Low; restart services. | yes/no
- Backup: `tar -czf /home/amti/backups/hesa-pre-migration-<ts>.tar.gz /home/amti/Hesa` and `cp -a /home/amti/AiResearch /home/amti/backups/airesearch-pre-migration-<ts>`; write manifest (`find ... -printf '%p|%s|%T@\n'`). | Rollback. | Disk space; no data loss. | yes/no
- **No delete, no overwrite of Hesa.**

### Phase B — Copy content into AiResearch (reversible)
- Copy `Hesa/AgentMemory` → `AiResearch/AgentMemory` (preserve perms; exclude live wal/shm or copy after stop; copy main db files).
- Copy selected vault notes/config needed: `AGENTS.md` (if used), `.opencode/skills` links, handoff/proposal docs; **do not copy** `.trash`, regenerable plugin caches, or secrets.
- Keep Hesa untouched. Record manifest diff.

### Phase C — Switch paths (small, reversible config edits)
- `~/.pi/agent/hermes-memory-config.json`: `memoryDir` → `/home/amti/AiResearch/AgentMemory/.pi-memory` (backup file first).
- `~/.pi-bolt/agent/settings.json`: replace `/home/amti/Hesa/AgentMemory/.pi-memory/...` skill paths with AiResearch equivalents (backup).
- `~/.config/opencode/AGENTS.md`: update memory pointers to AiResearch; note “Hesa is legacy”.
- `vault-watch.service`: change watch path to `/home/amti/AiResearch` (backup unit); daemon-reload/restart.
- Optional: init git in AiResearch with same .gitignore rules (no push). Leave Hesa git intact.

### Phase D — Test (all agents, same window)

| Test | Owner | Pass evidence |
|---|---|---|
| Pi memory path | Orchestrator | config shows AiResearch; Pi session can `memory_search` / read MEMORY.md from new path |
| Pi-Bolt vault access | Orchestrator→Pi-Bolt (T1) | Pi-Bolt lists/reads AiResearch notes via obsidian-vault; writes a proposal file in `AgentMemory/Inbox/Agent-Proposals/_migration-smoketest.md` |
| OpenCode pointers | Orchestrator | AGENTS.md points to AiResearch; OpenCode reads new paths |
| Agent Manager comms | Orchestrator | send_session/read_session/wait_for_session works to Pi-Bolt; message_status seen |
| Watcher | Orchestrator | `vault-watch status` shows AiResearch; new file event logged |
| Obsidian/Claudian | Operator | AiResearch opens; Claudian loads; Pi provider points to local llama-server; read-only tools ON; one harmless prompt works |
| llama.cpp | Orchestrator | `:9931/health` ok; no second model loaded; VRAM within limit |

### Phase E — Legacy marking / cleanup
- Add `Hesa/LEGACY-VAULT.md` stating “Legacy as of 2026-12-05; active vault = /home/amti/AiResearch”.
- Do **not** delete Hesa. No sudo. No secret moves.

## 4) Handoffs (work-handoff format)

### Handoff: WS0 Freeze & backup
- handoff_id: `mig-airesearch-20261205/ws0-backup`
- schema_version: work-handoff/v1 / owner: orchestrator (needs Operator approval) / status: pending
- objective: Create verified backup + manifest before migration.
- scope: stop writers; tar/copy backup; manifest. out_of_scope: no data move, no config edit.
- acceptance: backup archive exists + manifest saved + rollback command written.
- approvals_required: Phase A approval.

### Handoff: WS1 Copy AgentMemory to AiResearch
- handoff_id: `mig-airesearch-20261205/ws1-copy`
- owner: pi-bolt (executor) / orchestrator verifies / status: pending
- objective: Copy AgentMemory and required vault docs into AiResearch with no loss.
- inputs: `/home/amti/Hesa/AgentMemory`, selected docs list.
- deliverable: copied tree + manifest diff.
- acceptance: file count/hash manifest matches; no Hesa deletion; runtime DBs handled safely.
- constraints: no secrets; no overwrite of unknown AiResearch content; preserve unfamiliar files.

### Handoff: WS2 Config switch
- handoff_id: `mig-airesearch-20261205/ws2-config`
- owner: orchestrator / status: pending
- objective: Point all agent configs/watcher to AiResearch.
- acceptance: grep shows no active memoryDir/watcher path pointing to Hesa except legacy notes; backups of every edited config exist.

### Handoff: WS3 Smoke tests
- handoff_id: `mig-airesearch-20261205/ws3-tests`
- owner: orchestrator; Pi/Pi-Bolt as delegated executors / status: pending
- objective: Validate each agent end-to-end on AiResearch.
- acceptance: all Phase D tests pass with evidence; failures logged with next owner.

## 5) Role adjustment (proposed, to apply)
- **Pi-Bolt = Vault Executor (reports to orchestrator).** Keeps vault-write ownership; communicates directly to OpenCode via Agent Manager (`send_session`/task updates) with evidence; accepts/rejects handoffs explicitly; no orchestration authority.

## 6) Rollback
- Restore configs from `/home/amti/backups/work-handoff-*` and migration backup.
- `systemctl --user daemon-reload && systemctl --user restart vault-watch`.
- Repoint memoryDir/skill paths back to Hesa (backups kept per-file).
- Hesa remains intact throughout.

## 7) Vault format (DECIDED)

Active root: `/home/amti/AiResearch`. Hesa is legacy (read-only after migration).

```text
AiResearch/
├── Inbox/                  # human capture
├── Notes/                  # human durable notes
├── Projects/               # human project notes (optional)
├── AgentMemory/
│   ├── Inbox/Agent-Proposals/   # DEFAULT agent write target (review queue)
│   ├── Tasks/                   # T2 handoff records
│   ├── Reports/                 # smoke tests/hygiene/audits
│   ├── Decisions/               # human-approved only
│   ├── Plans/
│   ├── Templates/
│   ├── Archive/
│   └── .pi-memory/              # runtime memory (db wal/shm gitignored)
├── .obsidian/  .claudian/  .gitignore
```

Rules: agents write to `AgentMemory/Inbox/Agent-Proposals/` by default; human promotes. Names `YYYY-MM-DD-short-slug.md` / `TASK-YYYYMMDD-<slug>.md`. Minimal frontmatter (`title,date,status,owner,related`). T1=ACTIVE-TASKS row; T2=Tasks/<id>.md + row. No secrets/runtime DBs/caches in git.

## 8) Approvals needed before execution
1. `Action: Run Phase A (stop writers + backup + manifest) | Why: safe rollback before any migration | Risk/rollback: services stop briefly; backups consume disk; no deletes | Approve? yes/no`
2. `Action: Copy AgentMemory/docs to AiResearch (no delete) | Why: make active vault complete | Risk/rollback: disk use; reversible by removing copied dir | Approve? yes/no`
3. `Action: Switch config paths + watcher to AiResearch | Why: agents use new vault | Risk/rollback: config backups restored; restart services | Approve? yes/no`
