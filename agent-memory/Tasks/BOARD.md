---
title: Agent Task Board
date: 2026-12-05
status: active
kanban-plugin: basic
---

# Agent Task Board

## Inbox / Proposed

- [ ] **proposal: agent-remits-model-policy** | owner: OpenCode | ack: Operator (due 2026-12-06) | decision recorded, needs ack | `Inbox/Agent-Proposals/2026-12-05-agent-remits-model-policy.md`
- [ ] **proposal: obsidian-relevance-ownership** | owner: Pi-Bolt (exec) / OpenCode (verify) | ack: Operator (due 2026-12-06) | assigns vault hygiene owner | `Inbox/Agent-Proposals/2026-12-05-obsidian-relevance-ownership.md`
- [ ] **proposal: skill-source-of-truth-policy** | owner: OpenCode | ack: Operator (due 2026-12-06) | prevent skill drift | `Inbox/Agent-Proposals/2026-12-05-skill-source-of-truth-policy.md`
- [ ] **proposal: pi-agent-skills-audit** | owner: OpenCode | ack: Operator (due 2026-12-06) | Pi role/overlap review | `Inbox/Agent-Proposals/2026-12-05-pi-agent-skills-audit.md`
- [ ] **proposal: skill-vault-audit-integration-plan** | owner: OpenCode | ack: Operator (due 2026-12-06) | remaining phases pending | `Inbox/Agent-Proposals/2026-12-05-skill-vault-audit-integration-plan.md`
- [ ] **proposal: skill-registry (triage)** | owner: OpenCode | ack: Operator | promote to Decisions/keep updated | `Inbox/Agent-Proposals/2026-12-05-skill-registry.md`
- [ ] **proposal: work-handoff-v2 (applied)** | owner: OpenCode | ack: Operator | applied; archive/move after ack | `Inbox/Agent-Proposals/work-handoff-set-v2-proposal.md`
- [ ] **proposal: migration-hesa-to-airesearch (applied)** | owner: OpenCode | ack: Operator | completed; archive/move after ack | `Inbox/Agent-Proposals/migration-hesa-to-airesearch-plan.md`

- [ ] **vault-archive-tiering** | owner: Pi-Bolt (exec) / OpenCode (verify) | create `TaskNotes/Archive/`, move 9 done cards + summary line each, resolve `[[Need to review]]`/`[[Not enough]]`/`[[Be direct and clear]]` links | `TaskNotes/Tasks/Vault archive - TaskNotes Archive + tiering.md`
- [ ] **agentnotes-state-refresh** | owner: OpenCode | refresh AgentNotes from observable state; clear stale `blocked_reason` on ownership card | `TaskNotes/Tasks/AgentNotes state refresh.md`
- [ ] **reverify-pi-pibolt** | owner: OpenCode | one bounded multi-file job per agent (Pi + Pi-Bolt), evidence before any "unblocked" claim | `TaskNotes/Tasks/Re-verify Pi + Pi-Bolt after config changes.md`

## Delegated (Owner active)

- [ ] **30min-agent-integration-loop** | owner: OpenCode | automation `aut_2451378d30014GMb5SZYCMoBMs` every 5m until 07:50:00Z | loop running | 2026-12-05

## In Review (Orchestrator verifying)

- [ ] **30min-loop scorecard** | owner: OpenCode | finalize at T+30 with evidence | pending end of window | 2026-12-05

## Blocked

## Done

- [x] **vault-audit-20261205-pibolt (deepened)** | owner: OpenCode (fallback) | structure/refs/git/secret-pattern scan done; no secrets/DBs tracked; clutter+accidental file archived; issues resolved | 2026-12-05
- [x] **migration-hesa-to-airesearch** | owner: OpenCode | Phases A-C + smoke tests PASS | 2026-12-05
- [x] **work-handoff-v2.1** | owner: OpenCode | skill/templates updated, synced to vault | 2026-12-05
- [x] **smoke-am-proof (f8ba9eba)** | owner: OpenCode/Pi-Bolt session | AM roundtrip PASS | 2026-12-05
- [x] **ui-smoke-obsidian-claudian** | owner: Operator | PASS (RW, approval required for writes) | 2026-12-05tag:#agent-loop

## Notes
- One owner per task. Status moves only with evidence.
- ACTIVE-TASKS.md remains the audit log; this board is the live view.
- Use handoff templates in `AgentMemory/Templates/`.

- 2026-12-06 (Phase 1 archive): cards named in this board's Done section — including `[[Be direct and clear]]`, `[[Need to review]]`, `[[Not enough]]` — moved to `TaskNotes/Archive/`. Wikilinks resolve by basename vault-wide; this note records the move. No lines were deleted.
