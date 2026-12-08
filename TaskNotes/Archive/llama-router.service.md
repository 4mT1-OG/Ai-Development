---
id: cron-llama-router
unit: llama-router.service
state: active
cadence: always-on; loads models on demand
owner: opencode
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "systemctl --user is-active llama-router && curl -s http://127.0.0.1:9931/v1/models | jq -r '.data[] | \"\\(.id) \\(.status.value)\"'"
what: llama.cpp router on 127.0.0.1:9931, --models-max 1, -c 32768. Serves Ornith-1.5-9B-Q4_K_M as the local fallback for Pi, Pi-Bolt and omp.
health: active, enabled; Ornith answers ~1s; ctx 32768 (reverted from a 64k experiment at operator request)
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified active, serving, healthy."
---

## Note
`Restart=on-failure`, `RestartSec=5`. VRAM headroom is ~1.0 GB free of 8 GB — a second GPU model will not allocate. Unloaded models report `context_length: 262144` while the loaded one reports `n_ctx: 32768`; the extension reads `n_ctx || context_length`, which is why Pi once saw 262K for a model actually capped at 32K.

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab from live systemd state | next: none
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
