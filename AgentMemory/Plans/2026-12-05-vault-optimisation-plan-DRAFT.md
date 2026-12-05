---
title: Vault optimisation — compression, consolidation, skills
status: DRAFT (Pi planning/research; OpenCode to validate & split into tasks)
owner: Pi (planning); OpenCode (frame + confirm)
taskref: "TaskNotes/Tasks/Vault optimisation - compression consolidation skills.md"
program: "[[../Projects/Agent-Skill-Workflow-Program]]"
related:
  - "[[../AgentMemory/Inbox/Agent-Proposals/2026-12-05-skill-source-of-truth-policy]]" (acknowledged)
  - "[[../AgentMemory/Inbox/Agent-Proposals/2026-12-05-obsidian-relevance-ownership]]" (acknowledged, Solution A)
date: 2026-12-05
---

> **Stage:** Pi planning/research → OpenCode validate → dispatch to owners.
> **Operator** is involved here only in the planning-stage validation/ack (per Program: agents own all non-planning/final-confirmation stages).
> **Status:** DRAFT. Do not treat as canonical. No vault changes made.

## 1. Problem

The AiResearch vault is drifting toward the two failure modes the Program warns about:

- **Bloat / duplication.** `TaskNotes/Tasks/` already shows ~13 small (≈4 KB) cards plus a DRAFT/decision pair; notes are appended rather than merged. Without a rule, every task spawns new reports → flood, and "current information" is not the only copy of truth.
- **No durable reference layer.** Durable knowledge (decisions, patterns, gotchas) stays buried inside finished work. There is no indexed Reference tier, so retrieval is by memory, not by link.
- **Skills are not ownership-isolated.** Runtime skill dirs are `~/.config/opencode/skills/` (OpenCode: `work-handoff`, `archify`, `archify-pr`) and `AgentMemory/.pi-memory/skills/` (Pi-Bolt: 9 Obsidian skills). But the vault library dir `AgentMemory/Skills/pi-agent/` **also** holds `archify`/`archify-pr` — a label mismatch that invites OpenCode loading Pi's copy (or vice-versa). No machine-readable "who owns this skill" record exists yet.
- **No tiering / archiving.** Active/Reference/Archive are not defined or enforced, so completed tasks and stale items stay in the active set.

**Success looks like:** one note per concept; small per-area `INDEX.md`; tiered storage; ≤5-bullet "what matters" extraction per task; skills that repeat ≥2 times promoted to per-agent skills; each agent loads only skills it owns; completed tasks archived with a compact trail. Measurable **before/after** file counts.

## 2. Two solutions

### Solution A — Controlled, index-first, tiered vault + per-agent skill isolation (recommended)

- **Index-first:** a small `INDEX.md` per area; details live in linked notes. No note is "root"; you find by index, not by grep.
- **One note per concept:** merge duplicates into a canonical note; append becomes a merge. New notes only when they replace/merge.
- **Storage tiers:** `Active` (working, in active use), `Reference` (durable knowledge, indexed), `Archive` (historical / completed tasks). A note belongs to exactly one tier.
- **Compression pass:** for each completed task, extract **≤ 5 bullets "what matters"** into the owning project/reference note.
- **Skill development from experience:** when a fix/lesson repeats **≥ 2 times**, promote it to a **per-agent** skill (owner-only).
- **Skill isolation (hard rule):** each agent's settings point **only** to its own skill dir. OpenCode → own dir; Pi-Bolt → `.pi-memory/skills/`; Pi → packages/extensions only. The vault library dir per agent is reconciled to the registry so `pi-agent/` is either renamed to match the owning agent or removed. **Shared skills require an explicit policy exception** (a named entry in the registry).
- **Automated hygiene:** keep the existing queue-watch; add a **weekly** read-only "consolidation candidate" report (batch **≤ 10**, evidence format, no cleaning unless ack'd).
- **Archive rule:** completed tasks → `TaskNotes/Archive/` + one summary line; **no deletion without approval**.
- **Longevity:** structure is explicit Markdown (tiers + index), no plugin/config magic, no hidden deps → survives agent/model/plugin changes.

### Solution B — Real-time automated consolidation + shared skill bus

- **Pi-Bolt auto-consolidates after every task:** merge/dedupe/rewrite immediately; no separate compression pass.
- **Shared skill bus:** a single shared skill pool filtered by ownership tags at load time, so any agent "sees" all skills but only loads those it owns.
- **Continuous archiving:** auto-move done cards/notes on completion.

## 3. Evaluation (A vs B)

| Dimension | Solution A | Solution B |
|---|---|---|
| **Compression** | High — explicit pass, ≤5 bullets, merges, index-first | Medium — automatic but can over-consolidate, no human gate |
| **Context extraction** | High — deliberate Reference notes + per-area index | Medium — implicit, risk of losing nuance in auto-summary |
| **Consolidation / tiers** | High — enforced tiers, ≤10 batch, approval for deletes | Medium — fast but churn; needs same approval gate to be safe |
| **Skill development** | High — registry-driven, ≥2-repeat rule, owner-only | High — shared bus, but weaker ownership isolation |
| **Skill ownership enforcement** | High — explicit per-agent dirs + registry audit | **Lower** — shared bus raises cross-agent-load risk unless the tag filter is robust |
| **Simplicity** | High — fewer, indexed, merged files | Low — constant churn, noisy git, more moving parts |
| **Longevity** | High — explicit Markdown structure, no hidden deps | Medium — runtime automation drifts with agents/plugins |
| **Security / safety** | High — approval gate for destructive moves | Medium — autonomous moves need the same guardrails |
| **Efficiency** | High — batched, scheduled | Low — per-task overhead + churn |

**Recommendation: Solution A.** It wins on longevity, ownership-enforcement, simplicity, and security — the Program's stated priorities. B is faster in the short term but trades churn/flood and cross-agent skill risk for that speed, which directly contradicts the "no auto-flood" and "one owner per task" rules. B is kept as a possible later option only if a robust, auditable ownership-tag filter is proven.

## 4. Skills / ownership reconciliation (cross-cutting)

| Agent | Runtime skills (current) | Vault library | Target (post-change) |
|---|---|---|---|
| **OpenCode** | `work-handoff`, `archify`, `archify-pr` | — | Own dir only; reconcile `pi-agent/` archify/archify-pr to OpenCode's source-of-truth |
| **Pi-Bolt** | 9 Obsidian skills in `.pi-memory/skills/` | `AgentMemory/Skills/pi-bolt/` | Own dir only; registry entry confirms ownership |
| **Pi (main)** | none configured (packages/extensions separate) | `AgentMemory/Skills/pi-agent/` (archify, archify-pr) | Keep as library only; **not** loaded into Pi runtime unless Pi adopts them with approval |
| **Hermes** | excluded/isolated | excluded | Not mirrored into active vault |

**Rule:** every active runtime skill maps to exactly one registry owner; no agent loads a skill whose registry owner ≠ that agent, unless an explicit shared-skill exception is recorded.

## 5. Phased execution plan (owners + acceptance evidence)

| Phase | Objective | Owner | Key steps | Acceptance evidence |
|---|---|---|---|---|
| **0 — Frame** | Confirm plan, split tasks | Pi (this draft) → **OpenCode** validates/frames | OpenCode tests claim (A wins on the 4 priority dims), confirms, splits into atomic tasks, one owner each | OpenCode confirmation + task tree with owners |
| **1 — Inventory & freeze** | Baseline + ownership map | **OpenCode** (Pi assists) | Baseline file counts per area; map every note/task → tier candidate; skill registry audit (runtime→owner); flag the `pi-agent/` mismatch | Baseline counts (before); audit table showing each runtime→own owner; **0** unowned runtime entries |
| **2 — Compression + consolidation** | Reduce bloat, one note per concept | **Pi-Bolt** (OpenCode verify, Operator approve deletes) | Merge duplicates into canonical notes; apply Active/Reference/Archive tiers | Before/after file counts; diff of merged notes; ACTIVE-TASKS links still resolve; no active-task broken |
| **3 — Context extraction** | Durable knowledge into Reference | **Pi-Bolt** | Per document-review rule: identify creating agent, confirm key takeaways, then extract ≤5-bullet "what matters" per completed task into Reference notes; build per-area `INDEX.md` | Index links resolve; creator + takeaways recorded per reviewed doc; ≥N Reference notes created; search/findable; ≤5 bullets each |
| **4 — Archive completed tasks** | Move done work out of active set | **Pi-Bolt** (OpenCode verify) | Move completed cards/notes → `TaskNotes/Archive/` + one summary line; no silent deletion | Archive trail present; zero orphaned active items; summary lines complete |
| **5 — Skill development from experience** | Promote repeated lessons to per-agent skills | **OpenCode** (Pi-Bolt implement) | Identify fixes/lessons repeated ≥2 times; draft per-agent skills; registry entry; proof-test smoke test | Registry entries with owner; smoke-test evidence per new skill |
| **6 — Skill ownership enforcement** | No agent loads skills it doesn't own | **OpenCode** (Pi-Bolt config) | Point each agent settings to own dir only; reconcile `pi-agent/`; record shared-skill exceptions explicitly; run audit | Config diff (each runtime → own dir); audit: **every** loaded skill's owner = loading agent or explicit exception |
| **7 — Simplicity + longevity review** | Remove overlaps/gaps; ensure no hidden deps | **OpenCode** (Operator final confirm) | Remove unused areas; confirm tiers/index explicit (survives agent/model/plugin changes); update skill registry | Dependency map (no hidden deps); final confirmation; registry updated |

**Suggested task decomposition (OpenCode to finalise):** one task per phase above, each with a single owner, bounded scope, rollback note, and the acceptance-evidence column as its verification contract.

## 6. Risks & rollback

| Risk | Likelihood | Impact | Mitigation | Rollback |
|---|---|---|---|---|
| Merge breaks an active task's info | Med | High | Phase-2/3 do not touch ACTIVE-TASKS-referenced notes; verify links resolve | Keep pre-merge copy of merged note; revert |
| Data loss on moves/deletes | Low | High | Approval gate for destructive ops; backup-first; no delete w/o Operator | Restore from git / backup (hourly auto-push enabled) |
| Over-consolidation / loss of nuance | Med | Med | ≤5-bullet cap; review gate; batch ≤10 | Restore archived/merged copy |
| Cross-agent skill load after enforcement | Low | High | Registry audit + config diff; explicit exceptions only | Restore prior runtime path; skills stay in per-agent dirs |
| Churn / noisy git from automation | Med | Med | Batched, scheduled, not per-task; read-only scans | Undo the last commit; no per-task auto-writes |
| Scope creep / flooding | Med | Med | One owner/task; completion gate (correct folder, no duplicate, one-line log) | Reject; route to one proposal in `AgentMemory/Inbox/Agent-Proposals/` |

## 7. Open questions

1. **`pi-agent/` ownership:** Is `AgentMemory/Skills/pi-agent/` meant for **Pi**, or a leftover that should map to OpenCode's archify/archify-pr? Resolve the label before Phase 6.
2. **Tier boundaries:** What's the concrete trigger for Active→Reference vs Reference→Archive (age? last-edit? active-task reference?) — define to avoid fuzzy calls.
3. **Archive location:** Confirm `TaskNotes/Archive/` vs `AgentMemory/Archive/` as the completed-task home.
4. **Shared skills policy:** Is any skill genuinely shared (e.g., Obsidian CLI)? If so, record an explicit registry exception rather than a shared dir.
5. **Local vs cloud models:** Does consolidation change with model context size? (Remit unchanged; noted for completeness.)
6. **Automation scope:** Keep consolidation manual (Phase 2–4) until the ≤10 batched weekly scan is proven — avoid premature real-time automation (that's Solution B's risk).

## Reasoning loop (draft polish, Program-required)

1. **OpenCode (frame):** define objective/acceptance/risks; delegate.
2. **Pi-Bolt (big things):** build draft (done above).
3. **OpenCode (test/review):** test claims, find gaps, give concrete fixes (≤5).
4. **Pi-Bolt (completion + polish):** fill gaps, make acceptance pass-ready (no new scope).
5. **OpenCode (confirm):** verify evidence; confirm plan completion; else one blocker + return to step 4.

## References
- Program: `/home/amti/AiResearch/Projects/Agent-Skill-Workflow-Program.md`
- Skill source-of-truth policy (ack): `AgentMemory/Inbox/Agent-Proposals/2026-12-05-skill-source-of-truth-policy.md`
- Obsidian relevance ownership (ack, Solution A): `AgentMemory/Inbox/Agent-Proposals/2026-12-05-obsidian-relevance-ownership.md`
- Task card: `TaskNotes/Tasks/Vault optimisation - compression consolidation skills.md`
- Current task board: `TaskNotes/Views/kanban-default.base`



## OpenCode validation + atomic split (2026-12-05)
Validated against the live vault: 13 task cards, statuses valid, 7/7 progress check pass, skill dirs as stated (OpenCode 3, Pi-Bolt 9 vault skills, pi-agent archify/archify-pr duplicate). Claim "A beats B on longevity, ownership, simplicity, safety" holds.

Atomic tasks (one owner each):
1. Inventory + tier map - OpenCode - baseline counts + runtime-to-owner skill audit.
2. Skill registry + ownership enforcement - OpenCode config, Pi-Bolt evidence - every runtime skill owner = loading agent.
3. Reconcile pi-agent archify/archify-pr - OpenCode - one source of truth, no cross-load.
4. Compression pass on finished cards - Pi-Bolt, OpenCode verify - max 5 bullets into canonical notes.
5. Archive completed tasks - Pi-Bolt, OpenCode verify - TaskNotes/Archive + summary line.
6. Per-area INDEX + Reference tier - Pi-Bolt - links resolve.
7. Weekly read-only consolidation scan - Pi-Bolt - batch max 10, evidence, no cleaning without ack.

Rule: no new Kanban cards for these until the Operator reopens the board; the split lives here to avoid flood.