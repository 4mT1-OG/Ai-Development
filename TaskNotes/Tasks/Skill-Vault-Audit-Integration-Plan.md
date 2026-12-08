---
id: 20261208-skill
title: Skill Vault Audit Integration Plan
status: planning
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T18:05:25.211088Z
dateModified: 2026-12-08T22:52:01Z

subtasks:
  - id: sub-001
    title: Inventory all agent skills in vault
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: in-progress
  - id: sub-002
    title: Map skill ownership and dependencies
    assignees: [Pi]
    next_agent: omp
    depends_on: [sub-001]
    status: pending
  - id: sub-003
    title: Create skill integration and proof-test plan
    assignees: [OpenCode]
    next_agent: omp
    depends_on: [sub-002]
    status: pending

---

# Skill & Setup Audit + Vault Integration Plan

> **Status:** Draft proposal (no canonical changes). Read-only audit performed 2026-12-05.
> **Objective:** Upload/audit all agent skills into the active vault, audit current setup in detail, identify shortcomings, research fixes, brainstorm skill integration, and proof-test integration safely.

## Problem
Agent skills/configs are fragmented; missing registry and proof-tested integration.

## Proposed solutions
### Option A (recommended): Phased audit -> vault library -> proof tests
- Inventory/read-only audit, copy missing skills to vault, define source-of-truth, run TST-001..007.
- Small reversible steps; no Hermes migration.

### Option B: Big-bang consolidation
- Move/rename everything at once. High drift/breakage risk.

**Recommendation:** Option A (phased).

## 1) Scope
- **In scope:** omp, Pi (main), Pi-Bolt, Hermes (inventory only; excluded from active orchestration for now), Agent Manager, local llama.cpp, vault conventions.
- **Out of scope:** enabling Hermes in orchestration now; deleting legacy Hesa; installing new paid services; secret handling.
- **Decision:** Leave Hermes skills as-is (do not copy/migrate into vault). Hermes remains isolated/excluded.

## 2) Current inventory (evidence)

### Agents / control plane
| Agent | Role | Model/runtime | Live config |
|---|---|---|---|
| omp | orchestrator/critique | omp provider (upstream unknown) | `~/.config/omp/` |
| Pi (main) | read/research | local Ornith 1.5 9B Q4 via llama-server `:9931` | `~/.pi/agent/` |
| Pi-Bolt | vault executor/writer (reports to omp) | local Ornith 1.5 9B Q4 via llama-server `:9931` | `~/.pi-bolt/agent/` |
| Hermes | excluded for now (inventory only) | own config `~/.hermes/config.yaml` | `~/.hermes/` |
| Agent Manager | session control plane | hooks `~/.config/agent-manager/hooks.toml` | AM tools |

### Skills (by location)
| Location | Count | Notes |
|---|---:|---|
| `~/.config/omp/skills/` | 1 | `work-handoff` (updated v2) |
| `~/.agents/skills/` | 2 | `archify`, `archify-pr` (global; omp sees) |
| Pi-Bolt settings skill paths | 9 | obsidian-vault/defuddle/json-canvas/knap/obsidian-bases/obsidian-cli/obsidian-headless/obsidian-markdown/ponytail (now pointing to AiResearch `.pi-memory/skills/`) |
| Pi agent skill dirs | 0 found | no SKILL.md under `~/.pi/agent` |
| Hermes skills | 74 | many categories; includes autonomous-ai-agents, computer-use, etc. (overlap/risk) |
| AiResearch `AgentMemory` skills | 0 found | **gap** (skills referenced by Pi-Bolt not present in migrated vault) |
| Hesa `copilot/skills` | 3 | json-canvas, obsidian-bases, obsidian-markdown (overlap with Pi-Bolt set) |

### Extensions / packages
- **Pi main:** packages `rpiv-ask-user-question, pi-open-tui, pi-tool-repair, pi-web-access, pi-goal-x, pi-hermes-memory(git)`; extension loaded: `llama-server.ts`. `obsidian-vault` extension present but not loaded in settings.
- **Pi-Bolt:** extensions `llama-server.ts`, `obsidian-vault/index.ts`.
- **omp:** work-handoff skill; MCP/Code Mode catalogs (agent-manager, automation, omp).

### Memory / state
- Pi memoryDir: `/home/amti/AiResearch/AgentMemory/.pi-memory` (exists; contains sessions.db*, skills dir marker; **MEMORY.md/USER.md not present**).
- Vault watcher: active on `/home/amti/AiResearch`.
- llama.cpp: router `:9931` ok, `--models-max 1`. n8n `127.0.0.1:5678`.

## 3) Shortcomings (identified)

| # | Shortcoming | Impact | Severity |
|---|---|---|---|
| S1 | Pi-Bolt skill paths point to AiResearch `.pi-memory/skills/*` but those SKILL.md files are **missing** in AiResearch | Pi-Bolt may lose intended Obsidian skills | High |
| S2 | MEMORY.md/USER.md absent in active `.pi-memory` (only db files migrated) | durable memory bootstrap missing / inconsistent | High |
| S3 | Pi main has pi-hermes-memory package but no MEMORY.md/USER.md in memoryDir; skills dir empty | memory tool works but store may be empty | Med |
| S4 | Skill duplication/overlap (copilot/skills vs pi-bolt intended; archify in ~/.agents and Hermes) | drift, unclear source of truth | Med |
| S5 | Hermes has 74 skills including autonomous/computer-use; excluded but present | accidental capability sprawl / confusion | Med |
| S6 | No single “skill registry” in vault | can’t audit/review/approve skill set | High |
| S7 | Pi-Bolt reports to me by convention but not enforced by template/AM task contract | handoff drift | Med |
| S8 | Obsidian/Claudian UI smoke not completed by operator | integration unproven in UI | Med |
| S9 | Some legacy docs in vault root (odt/Untitled) | noise; review friction | Low |
| S10 | Runtime DBs present; gitignore must stay correct in AiResearch | accidental commit risk | Med |

## 4) Plan (phased, test-gated)

### Phase 0 — Audit snapshot (read-only, now)
- [ ] Export inventory to vault: `AgentMemory/Reports/2026-12-05-setup-audit.md` (agents, configs, skills, extensions, services, paths).
- [ ] Create `AgentMemory/Inbox/Agent-Proposals/skill-registry.md` listing every skill: name, source path, owner agent, status (active/unused/duplicate/risky), decision.
- [ ] Confirm missing skill files referenced by Pi-Bolt (resolve from Hesa copies / known sources).
- **Acceptance:** one report + one registry; no config changes.

### Phase 1 — Upload/sync skills into vault (reversible)
- [ ] Create vault skill library: `AiResearch/AgentMemory/Skills/<agent-or-shared>/<skill>/SKILL.md` (copies, not moves; originals kept).
- [ ] Copy Pi-Bolt 9 skills from source (Hesa/.pi-memory or backup) into vault library + ensure Pi-Bolt points to vault copies.
- [ ] Copy omp skills (`work-handoff`) and global `archify*` references/index into registry (no duplication required; record source-of-truth).
- [ ] Copy Hermes skill index (not all 74 bodies unless needed) as `AgentMemory/Reports/hermes-skill-index.md`; mark excluded.
- [ ] Add `AgentMemory/Skills/README.md` with rules: source, owner, review status, no secrets, no auto-promote.
- **Acceptance:** every active skill has a vault record; Pi-Bolt skill paths resolve to existing files.

### Phase 2 — Fix identified shortcomings (smallest first)
- [ ] S1: restore/match Pi-Bolt skill files (copy from legacy/backup) → verify path exists.
- [ ] S2/S3: decide canonical MEMORY.md/USER.md source (Documents/hesa-vault copy vs new). **Proposal only** before copy.
- [ ] S6: skill registry becomes review queue input.
- [ ] S7: add handoff template field “executor reports to orchestrator via AM send_session + task row” (done in protocol; add template).
- [ ] S9: move legacy root clutter to `AgentMemory/Archive/Legacy-Hesa-Root/` (proposal list first).
- **Acceptance:** missing-file checks pass; no blind overwrite.

### Phase 3 — Skill integration design (brainstorm, no install)
Produce `AgentMemory/Plans/skill-integration-matrix.md`:
- Map skills to lanes: **Orchestrator (omp)**, **Read/Research (Pi)**, **Vault Executor (Pi-Bolt)**, **Excluded (Hermes)**.
- Rules: one owner skill per capability; no duplicate active copies; shared skills only by explicit decision (ponytail-like rule).
- Candidate integrations:
  - omp: work-handoff + archify + report (keep). Add “vault-audit” checklist skill (new, small).
  - Pi: read/search/memory tools; consider loading obsidian-vault read-only extension (decision).
  - Pi-Bolt: Obsidian skills + ponytail + knap/defuddle only if needed; confirm no shell-heavy overlap.
  - Hermes: keep isolated.
- Security filter: no skills requiring secrets/network unless approved; note injection risk.

### Phase 4 — Proof tests (T1/T2, evidence required)

| Test ID | Agent | Action | Pass evidence |
|---|---|---|---|
| TST-001 | Pi-Bolt | list/read AiResearch AgentMemory paths | output lists expected dirs |
| TST-002 | Pi-Bolt | create proposal file in Inbox/Agent-Proposals | file exists, content correct, watcher log entry |
| TST-003 | omp | verify file + update ACTIVE-TASKS row | git diff/status + tracking row |
| TST-004 | Pi | read memoryDir and run memory_search smoke | tool output / no path error |
| TST-005 | AM | send_session/wait/read_session roundtrip to Pi-Bolt | message_status delivered + read_session shows result |
| TST-006 | Claudian (operator) | open AiResearch, read-only prompt | operator confirmation |
| TST-007 | Rollback | restore one config from backup in dry-run doc | backup file exists + restore command validated |

All tests logged in ACTIVE-TASKS and `AgentMemory/Reports/2026-12-05-integration-proof.md`.

### Phase 5 — Research (solutions for shortcomings)
- S1/S6: “single source of truth for skills” — vault library + registry + per-agent symlink/copy policy.
- S2: memory bootstrap — confirm canonical MEMORY/USER source; copy as proposal with approval.
- S5: capability isolation — keep Hermes out of AM orchestration; no shared write paths.
- S7: enforce reporting via T2 template + AM task claim + acceptance evidence.
- S8: UI checklist for Claudian read-only mode.

## 5) Handoff (T2) — Orchestrator to executor
```md
## Handoff: Skill vault audit + integration proof
- handoff_id: skill-audit-20261205/t2-001
- schema_version: work-handoff/v1
- sender: omp
- receiver: pi-bolt
- orchestrator: omp
- owner: pi-bolt (executor, reports to omp)
- status: pending
- objective: Produce vault skill registry + restore missing Pi-Bolt skill files in AiResearch library; run TST-001/002.
- scope: read-only inventory + copy missing skill files into AiResearch/AgentMemory/Skills + create smoke-test proposal file.
- out_of_scope: no config edits, no deletes, no canonical promotion, no secrets.
- inputs: this plan; /home/amti/AiResearch/AgentMemory; legacy Hesa skill sources.
- constraints: no sudo; no overwrite unknown files; report evidence/paths.
- acceptance: registry/report files created; missing skill paths resolved; TST-002 file exists.
- success_evidence: file paths + ls/read output + watcher log line.
- timeout_ms: 1800000
- next_step: Orchestrator verifies and runs TST-003/004/005.
```

## 6) Approvals needed (before execution)
1. `Action: Create audit report + skill registry files in AiResearch/AgentMemory (proposal) | Why: visibility/audit | Risk/rollback: new files only; delete if unwanted | Approve? yes/no`
2. `Action: Copy missing Pi-Bolt skill files into AiResearch/AgentMemory/Skills (no overwrite) | Why: fix broken skill paths | Risk/rollback: copies only; reversible | Approve? yes/no`
3. `Action: Run live T1/T2 proof tests with Pi/Pi-Bolt via Agent Manager | Why: validate integration | Risk/rollback: local model load + small test files; stop on failure | Approve? yes/no`

## Progress
- 2026-12-08T15:15:31.464436Z | omp | proposition | Proposal moved to Kanban from Inbox; awaiting operator/owner decision | next: omp

## Acceptance Criteria
- [ ] Task completed with evidence
- [ ] Progress logged in message board
- [ ] Results documented