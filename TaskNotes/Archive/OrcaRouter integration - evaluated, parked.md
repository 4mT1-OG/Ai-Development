---
id: 20261205-orcarouter-evaluated
title: OrcaRouter integration — evaluated, parked
status: done
priority: low
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - omp
tags:
  - task
  - agents
  - providers
dateCreated: 2026-12-05T22:05:00Z
dateModified: 2026-12-09T01:36:05.209+00:00
owner: omp
next_action: Revisit only if the OrcaRouter console grants this key scope for `orcarouter/auto`; otherwise no action
next_agent: none
progress: "Parked: credential valid, account has free entitlement, but reachable capacity is one contended model at ~66% success."
tasknotes_manual_order: tnnaaaaaaaab
completedDate: 2026-12-09
---

Evaluated OrcaRouter (`api.orcarouter.ai`, OpenAI-compatible) as a provider for omp / Pi / Pi-Bolt. Decision: **not integrated, parked.** Recorded so the next session does not repeat the probe work.

## Evidence (2026-12-05, two credentials tested)

| Key | Valid | `orcarouter/auto` | Free models |
|---|---|---|---|
| SEC1 | yes | `403 model_access_denied`, `scope: key` | `429` "not available to this account yet — link an established GitHub account" |
| SEC2 | yes | `403 model_access_denied`, `scope: key` | `429` "capacity limited right now, retry shortly" — account **has** entitlement |

Free-tier sweep with SEC2 (5 models × 3 attempts):

| Model | Outcome |
|---|---|
| `tencent/hy4-preview-free` | 200, 200, **000** (transport timeout, no HTTP response) — content present when it answers |
| `tencent/hy3-free`, `deepseek/deepseek-v4.1-flash-free`, `z-ai/glm-5.3-flash-free`, `deepseek/deepseek-v4-flash-free` | 429 every attempt |
| `orcarouter/free`, `orcarouter/pod`, `orcarouter/fusion-mini` | 403 key scope |
| `qwen/qwen3.8-flash`, `google/gemma-4-26b-a4b-it` | 403 key scope |

Public catalog is reachable without a key: `GET /v1/models` → 215 models (no auth), so model discovery is not the constraint — key scope is.

## Why parked, not integrated

- **~66% success on the single reachable model, failing two distinct ways** (`429` capacity, `000` transport). A managed agent retrying that burns its retry budget on infrastructure noise and reproduces the "stalled execution" symptom the team already had with the local model — the Program's handoff protocol treats a 429 as non-retryable-here.
- **The model in the vendor's own snippet (`orcarouter/auto`) is out of scope for both keys.** That is the routing model with the aggregator's capacity behind it; the free slot is not.
- **Cost of wiring is not trivial:** all three agents have a fixed provider registry with no user-declared-provider slot (no `models.json` exists on disk; omp exposes no `baseUrl` config key). Integration means inventing a provider definition per agent, for one contended model.
- **The current chain already covers it:** omp and Pi on `nvidia/stepfun-ai/step-5-preview` (1M ctx), Pi-Bolt on `radius/recursive/flint` (262K ctx), local `Ornith-1.5-9B-Q4_K_M` as fallback. All verified passing the same day with `checked/not-checked` evidence.

## Revisit trigger (only one)

The OrcaRouter console (`https://www.orcarouter.ai/console/token`) grants this key **scope for `orcarouter/auto`**. If that happens, re-probe; a 200 on `orcarouter/auto` makes it a real aggregator-backed provider and worth the per-agent wiring.

Otherwise: no action. Do not add a third credential for one contended free slot.

## Rollback
No config was changed, no credential was stored in any agent, nothing to revert.

## Progress
- 2026-12-05T22:05:00Z | omp | proposition | evaluation card created from operator request to continue the existing chain; probe evidence recorded; parked pending console scope grant | next: Operator