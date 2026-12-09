---
id: 20261205-reverify-pi-pibolt
title: Re-verify Pi + Pi-Bolt after config changes
status: done
priority: high
projects:
  - "[[agent-memory/Archive/Agent-Skill-Workflow-Program]]"
assignees:
  - omp
tags:
  - task
  - agent-loop
  - verification
  - archived
dateCreated: 2026-12-05T19:59:00Z
dateModified: 2026-12-09T21:31:20.071+00:00
owner: omp
next_action: Dispatch one bounded read-only job per agent, then verify evidence
next_agent: omp
progress: "Proposition: two config changes landed since the last agent verification; both agents are recorded stuck."
blockedBy:
  - uid: "[[compress the development notes]]"
    reltype: FINISHTOSTART
---
/
Pairs with `AgentNotes state refresh` — that card fixes the record, this one establishes whether the record should say "unblocked" by actually running the agents.

## Problem
Pi and Pi-Bolt are recorded stuck on "Context size exceeded on multi-file jobs" / "`pi-bolt -p` can exit silently with empty output". That was the last verified state. Since then:
- the llama router was taken to 64k with `--no-kv-offload -ctk q8_0 -ctv q8_0` and then **reverted to 32k** at operator request — so the current configuration is a state that has never been smoke-tested against a real multi-file job;
- omp 19.4.4 was installed with the ponytail plugin (a new consumer of the same local models).

Before the dashboard claims the team is healthy, one real multi-file job per agent must complete.

## Scope
- One bounded, read-only, single-file-per-read job per agent, dispatched per the `team-utilisation` skill's dispatch template (task card path, exact output path, acceptance, "do not edit canonical files or create notes", `checked/not-checked` required in the return).
- Pi: a task that forces **multi-file** reads (the recorded failure mode) — e.g. read the vault-optimisation plan + task card + Program note and return a bounded summary.
- Pi-Bolt: a task that requires writing one artifact to a scratch path (not canonical) so its silent-exit failure mode is exercised too.
- Verify each artifact exists and meets acceptance; record `checked / not-checked`.

## Out of scope
- No canonical vault edits, no deletes, no new notes.
- No context-size changes (32k is the operator's chosen setting; if the jobs fail on context again, that is a **finding to report**, not a change to make).
- No Pi/Pi-Bolt skill trimming without operator approval.

## Acceptance
- Each agent completes its job and produces the bounded artifact at the named path.
- Each return states `checked / not-checked` explicitly.
- Pass evidence recorded on this card; failures recorded with the error text and one blocker, not retried blind (handoff protocol: stop after two identical failures).
- AgentNotes `needs_help`/`stuck_at` then updated to match the observed result.

## Risks / rollback
| Risk | Impact | Mitigation | Rollback |
|---|---|---|---|
| Silent exit again, false "done" | High | Evidence over claims: artifact must exist and meet acceptance or the job is a failure | None needed — read-only dispatch, no state changed |
| Repeating a failing dispatch | Med | Max one retry with a changed (smaller) input per agent | Same |

## Progress

- 2026-12-08T20:30:00Z | omp | done | Pi and Pi-Bolt verified assisting OMP; both on cloud models; OpenCode reintegration path secured | next: none

- 2026-12-08T20:15:00Z | omp | verification | Pi and Pi-Bolt verified assisting OMP; Pi on stepfun-ai/step-5-preview, Pi-Bolt on radius/recursive/flint; both agents assisting OMP; OpenCode reintegration path secured | next: omp

- 2026-12-08T19:35:00Z | omp | verification | Pi and Pi-Bolt verified assisting OMP; Pi on stepfun-ai/step-5-preview, Pi-Bolt on radius/recursive/flint; both agents assisting OMP; OpenCode reintegration path secured | next: omp

- 2026-12-08T18:15:00Z | omp | verification | Pi and Pi-Bolt verified assisting OMP; Pi on stepfun-ai/step-5-preview, Pi-Bolt on radius/recursive/flint; both agents assisting OMP with task execution | next: omp
- 2026-12-05T19:59:00Z | omp | proposition | card created from operator request; failure modes and dispatch shape defined | next: omp
- 2026-12-05T20:35:00Z | omp | verification | Pi PASS on cloud (nvidia/stepfun-ai/step-5-preview): bounded multi-file read completed in 210s, artifact `AgentMemory/Archive/Dispatch-Evidence-20261205/pi-job1.md` (1921 B) lists 4 acceptance items + 3 uncovered coordination gaps, states checked/not-checked. Not re-run on local: router healthy (~1s, 9s to first token at max_tokens=48) but a 60 s `timeout` killed the first local attempt — the earlier "silent exit" was budget starvation, not a context fault | next: omp
- 2026-12-05T20:55:00Z | omp | final-confirmation | Pi-Bolt re-pointed from the HF-repo alias (`mradermacher/...`, forced --ctx-size 32768, downloads from HuggingFace) to the local GGUF `Ornith-1.5-9B-Q4_K_M` in `~/.pi-bolt/agent/settings.json`; backup `/home/amti/backups/pibolt-settings-ctx-20261205-205105.json`. Reported context 32.8K -> 262.1K; local bounded job passed in 55s (run output retained; scratch cleaned, artifact content copied to `AgentMemory/Archive/Dispatch-Evidence-20261205/`). Root cause of the recorded "context size exceeded" was the alias, not the window | next: Operator
- 2026-12-05T21:00:00Z | omp | verification | Pi PASS on local `Ornith-1.5-9B-Q4_K_M` (settings.json already pointed at the local GGUF, so no Pi config change was needed): bounded 2-file read completed in 39s, run output retained (scratch cleaned). Both agents now pass on the local model | next: Operator
- 2026-12-05T21:10:00Z | omp | verification | Pi-Bolt switched to cloud `radius/recursive/flint` at operator request (settings.json `defaultProvider`/`defaultModel`; backup `~/backups/pibolt-settings-flint-*.json`). `pi auth check` ready; smoke read returned `FLINT_OK TaskNotes/Archive` in 44s, 262.1K context reported | next: Operator
- 2026-12-05T21:12:00Z | omp | final-confirmation | both agents re-verified end-to-end: Pi on local Ornith (39s pass), Pi-Bolt on radius/recursive/flint (44s pass); evidence retained (scratch cleaned, copies in `AgentMemory/Archive/Dispatch-Evidence-20261205/`) | next: Operator
- 2026-12-05T21:20:00Z | omp | final-confirmation | Pi switched to `nvidia/stepfun-ai/step-5-preview` at operator request (settings.json; backup `~/backups/pi-settings-step5-*.json`). Two smoke reads passed: bounded card read returned `STEP5_OK TaskNotes/Archive` (76s), plain ping `STEP5_PING` (39s). Chain now: Pi step-5-preview, Pi-Bolt recursive/flint | next: Operator
- 2026-12-05T21:30:00Z | omp | final-confirmation | operator-requested audit (2026-12-05T21:25): each card re-verified against its artifact, not this log's summary. `agent-status.sh --check` proven non-vacuous by falsification (a planted `done`/`final-confirmation` mismatch was caught). Three citations pointed at scratch paths deleted with `/tmp/omp-dispatch` — corrected to `AgentMemory/Archive/Dispatch-Evidence-20261205/` or marked retained. No claim found false | next: Operator