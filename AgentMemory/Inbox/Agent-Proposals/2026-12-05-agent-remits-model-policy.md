---
title: Agent Remits & Model Policy (decision note)
date: 2026-12-05
status: proposed
owner: operator
---

# Agent Remits & Model Policy

## Decisions (2026-12-05, operator)
- **Pi-agent:** cloud model allowed (in addition to local option).
- **Pi-Bolt:** cloud model allowed (in addition to local option).
- **Local model:** alternative integration to be explored (not the only path).
- **Ownership:** only **1 responsible party for task completion** per task (one owner). Others support/review.

## Remits (clear)

| Agent | Remit | Owns | Must not do |
|---|---|---|---|
| OpenCode | Orchestrator / verifier / integrator | planning, delegation, acceptance verification, final integration, risk/approval gates | no silent writes without evidence; no claiming done without verification |
| Pi (main) | Read/research/evidence | bounded research, context retrieval, evidence packs, diagnosis summaries | no vault-writing ownership; no task ownership when delegated to another executor; no orchestration drift |
| Pi-Bolt | Vault executor / writer | delegated vault/file changes, Obsidian-skill execution, reporting evidence to OpenCode | no independent task ownership beyond assigned task; no canonical promotion without approval |
| Operator | Final authority | approvals, priorities, canonical decisions | n/a |

## Shared-skill rule
- Pi-Bolt: may use Obsidian skills only for delegated vault/Obsidian tasks.
- Pi (main): does not use shared Obsidian vault skills/extensions by default; read/research only.
- OpenCode: uses its own skills; does not load Obsidian executor skills.

## Enforcement
- Every task/handoff has exactly one `owner`.
- OpenCode verifies before completion.
- Cloud/local model choice is per agent/task, but remit does not change with model.