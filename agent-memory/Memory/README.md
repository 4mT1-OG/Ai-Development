---
title: Agent Memory Framework (Vault)
date: 2026-12-05
status: active
owner: operator
---

# Agent Memory Framework (Vault)

Canonical memory lives in the vault (not in agent plugins).

## Files
- `AgentMemory/.pi-memory/MEMORY.md` — durable project/agent memory (facts, decisions, constraints).
- `AgentMemory/.pi-memory/USER.md` — user preferences/profile.
- `AgentMemory/Inbox/Agent-Proposals/` — proposals/skill gaps (review queue).
- `AgentMemory/Reports/` — audits/proofs/hygiene.
- `AgentMemory/Tasks/` — handoffs/board.
- `/home/amti/ACTIVE-TASKS.md` — global task/audit log.

## Rules
- No secrets/credentials.
- Agents propose memory updates; human approves canonical changes when sensitive/structural.
- One owner per task; evidence before “done”.
- Pi uses vault files as read context; Pi-Bolt may draft memory updates as proposals; OpenCode verifies/applies approved changes.
- `pi-hermes-memory` plugin is disabled (2026-12-05) in favor of vault-based memory.
