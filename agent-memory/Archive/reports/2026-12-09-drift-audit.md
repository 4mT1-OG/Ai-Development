---
title: Drift Audit — 2026-12-09
date: 2026-12-09
process: agent-memory/References/processes/drift-audit.md (v2.0)
auditor: opencode
result: FOUND 3 blockers / 2 hygiene / stale docs — all remediated 2026-12-09
---

# Drift Audit — 2026-12-09

First run of the reworked `drift-audit.md` v2.0. Read-only.

## Summary

**PASS:** A(identity), D(skills on disk), E(services/timers), F(task board), H(resources)
**FAIL:** A(capital paths), B(memory store), C(config pointers), G(git/runtime hygiene)

3 blockers (agents are pointed at paths that do not exist), 2 hygiene issues.

## Results

| Check | Expected | Actual | Result |
|---|---|---|---|
| A1 vault is git work tree | true | true | PASS |
| A2 legacy vault present, not written | present / clean | Hesa present, no legacy writes in live configs | PASS |
| A4 no capital `AgentMemory/` paths | clean | 3 live configs + 3 skill docs still use it | **FAIL** |
| B1 MEMORY/USER present | present | `agent-memory/.pi-memory/{MEMORY,USER}.md` present | PASS |
| B2 `memoryDir` lowercase | `.../agent-memory/.pi-memory` | `.../AgentMemory/.pi-memory` (missing) | **FAIL** |
| B3 memory `skills` link resolves | `agent-memory/References/skills/pi-bolt` | broken (`../../` -> `AiResearch/References/...`) | **FAIL** |
| C1 AGENTS.md paths exist | all exist | 3 missing (`AgentMemory/...`, `Inbox/Agent-Proposals/`) | **FAIL** |
| C2 Pi-Bolt skill files exist | all exist | 9/9 missing (capital `AgentMemory` paths) | **FAIL** |
| D1 every skill folder has SKILL.md | all | all | PASS |
| D2 loaded OpenCode copy = vault OMP copy | identical | identical | PASS |
| D3 Pi-Bolt configured = registry rows | equal | 9 = 9 | PASS |
| E services/timers | vault-watch+llama active/enabled, n8n inactive, crons active | as expected; router health `{"status":"ok"}` | PASS |
| F message DB integrity / cards | ok / 0 bad | integrity ok; 13 cards, 0 bad; 801 msgs, 26 pending | PASS |
| G1 latest backup recent | < ~2h | 2026-12-09 00:58 Auto-backup | PASS |
| G2 no runtime DB tracked | none | `pi-hermes-locks.sqlite`, `.pi-memory/sessions.db` tracked | **FAIL** |
| G3 sessions.db ignored | ignored | not ignored (`.gitignore` uses capital path) | **FAIL** |
| H disk / VRAM | disk < 85% | 62%; VRAM 488/8192 MiB | PASS |

## Blockers (fix first — agents cannot load skills/memory)

1. **Pi memory store path** — `~/.pi/agent/hermes-memory-config.json` `memoryDir` = `/home/amti/AiResearch/AgentMemory/.pi-memory` (does not exist; real = lowercase `agent-memory`).
2. **Pi-Bolt skills** — `~/.pi-bolt/agent/settings.json` lists 9 skills under capital `AgentMemory/.pi-memory/skills/...`; all 9 missing.
3. **Memory skills symlink** — `agent-memory/.pi-memory/skills -> ../../References/skills/pi-bolt` is one `..` too many; should be `../References/skills/pi-bolt`.

## Hygiene

4. **OpenCode `AGENTS.md`** lines 7–9 point at capital `AgentMemory/.pi-memory/...` and `Inbox/Agent-Proposals/` (real proposal queue = `agent-memory/Active/proposals`).
5. **Tracked runtime data** — `git rm --cached agent-memory/.pi-hermes-locks.sqlite agent-memory/.pi-memory/sessions.db`; correct `.gitignore` (currently capital `AgentMemory/...`, so lowercase paths are not ignored).

## Stale docs (non-blocking)

`References/skills/OMP/{team-utilisation,work-handoff}/SKILL.md`, `work-handoff/references/protocol.md` and the loaded `~/.omp/agent/skills` copies referenced `AgentMemory/Tasks/`, `AgentMemory/Reports/team-status.sh` (fixed); `References/skills/index.md` "Loading" section listed non-existent symlink paths (rewritten to real config dirs).

## Fix status — remediated 2026-12-09

All blockers, hygiene and stale-doc items fixed (backups made as `*.bak-20261209-driftfix`):

- Blockers 1–3: `memoryDir`, 9 Pi-Bolt skill paths and the `.pi-memory/skills` link corrected to lowercase `agent-memory`; Pi-Bolt now points straight at `References/skills/pi-bolt`.
- Hygiene 4–5: `.gitignore` paths lowercased, message-DB WAL/shm ignored, `sessions.db` + locks untracked (files preserved on disk).
- Stale docs: OpenCode `AGENTS.md`, `team-utilisation` and `work-handoff` updated to real paths.
- Extra: Pi-Bolt `obsidian-vault` extension guard constant `AgentMemory` -> `agent-memory`.

## Follow-up — hermes-memory removed

Per operator request ("Obsidian is the only source of truth"), `pi-hermes-memory` was removed the same day:

- `MEMORY.md` / `USER.md` moved to visible vault notes `agent-memory/MEMORY.md` / `agent-memory/USER.md`.
- `.pi-memory/` store, `hermes-memory-config.json`, locks, `projects-memory`, legacy backups and the git clone moved to `/tmp/opencode/hermes-memory-2026-12-09/`.
- `pi-hermes-memory` uninstalled from `~/.pi/agent/npm` (no dependency remains).
- `~/.config/opencode/AGENTS.md` and `~/.omp/AGENTS.md` now point at the vault notes (OMP's mislabeled "AiResearch retired vault" line corrected to `Hesa`).

`drift-audit.md` section B now checks for hermes-memory residue instead of a memory store.
