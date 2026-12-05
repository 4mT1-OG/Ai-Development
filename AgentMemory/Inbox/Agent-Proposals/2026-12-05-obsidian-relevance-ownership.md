---
title: Obsidian Relevance Ownership (brainstorm)
date: 2026-12-05
status: proposed
owner: opencode
---

# Obsidian Relevance — Responsibility (Brainstorm)

## Goal
Keep the AiResearch Obsidian vault relevant: useful structure, working plugins/config, low clutter, current links/notes, and skills/templates aligned with real workflows.

## Recommendation (one responsible owner per task)

| Area | Responsible owner (default) | Support | Trigger |
|---|---|---|---|
| Vault structure/hygiene (clutter, archive, naming) | **Pi-Bolt** (delegated executor) | OpenCode verifies | weekly / drift audit / after migrations |
| Note/content relevance (stale notes, duplicates, broken links) | **Pi-Bolt** for scan + proposal; **Operator** approves deletions/canonical merges | Claudian for interactive review | weekly review |
| Plugin/config health (Obsidian/Claudian/plugins) | **Operator** (interactive) with **Claudian** assist | OpenCode for config-file audit | on breakage / monthly |
| Skill/template relevance | **OpenCode** (orchestrator) proposes; **Operator** approves | Pi/Pi-Bolt provide evidence | when workflow changes |
| Task-board/ACTIVE-TASKS compression | **OpenCode** | Pi-Bolt can draft archive | when log grows / end of milestone |
| Canonical memory (MEMORY/USER) | **Operator** approves; **OpenCode** applies | Pi proposes deltas | on confirmed learning |

## Operating rule
- **One owner per task.** No shared "everyone maintains it".
- Default maintenance executor: **Pi-Bolt** (vault lane) via T1/T2 handoff.
- Claudian is the **interactive** maintainer when operator is inside Obsidian (not background owner).
- OpenCode owns audit/verification and policy alignment.
- Operator owns final approval for canonical deletions/merges/policy.

## Suggested recurring tasks
- Weekly: vault hygiene scan (T1, Pi-Bolt) -> report in `AgentMemory/Reports/`.
- Weekly: stale/open task compression (OpenCode).
- On change: skill registry + drift audit.
- Monthly: plugin/config smoke check (Operator + Claudian).
