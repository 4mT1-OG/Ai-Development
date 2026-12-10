# Conflict Resolution Mechanisms for Multi-Agent Teams

**Vault path:** `AiResearch/Notes/skills/omp/conflict-resolution.md`
**Source:** `AiResearch/agent-memory/References/skills/OMP/conflict-resolution/SKILL.md`

## Purpose

Decision procedure for multi-agent team conflicts: detect, classify, pick the right mechanism (hierarchy / voting / market), time-box, record, and move on.

## Four conflict categories

| Category | What it is | Typical remedy |
|---|---|---|
| Goal | Disagree on *what* to build or which outcome counts as done | Hierarchy — plan owner/orchestrator decides |
| State | Disagree on *current* repo/runtime state | Evidence packet + re-sync sources of truth |
| Interpretation | Agree on facts, disagree on meaning/rule | Adjudication by authority that wrote the rule |
| Resource | Compete for finite exclusive resource | Market/queue/scheduler arbitration |

## Core rules

1. Classify first — exactly one category per conflict
2. Match mechanism to category — hierarchy for goals, evidence for state, rule-owner for interpretation, market/queue for resources
3. Name the authority — one named decider at detection time
4. Time-box — default deadline one turn/standup; expired conflicts escalate to hierarchy automatically
5. Write it down — decision, category, mechanism, outcome, deadline in the conflict ledger
6. One appeal — appeal once, to one level up
7. Precedent binds — repeat interpretation conflicts answered by earlier ledger entry
8. Default to proceed — non-blocking conflicts become deferred ledger entries
9. No double-booking — one holder per finite resource at a time
10. Salvage, don't restart — keep what landed, write ledger checkpoint, relaunch missing essentials

## Six-component architecture

1. Conflict detector — watches for conflict signals
2. Classifier — assigns one of four categories
3. Router — sends classified conflict to the right resolver
4. Evidence store — collects packets each resolver needs
5. Ledger — append-only record of every conflict
6. Timeout engine — TTL at detection, auto-escalates on expiry

## Related notes

- `skills/omp/subagent-driven-development.md` — rulings, preflight conflict scan
- `skills/omp/work-handoff.md` — source-of-truth on conflict
- `skills/omp/omp-orchestration.md` — multi-lane orchestration context
