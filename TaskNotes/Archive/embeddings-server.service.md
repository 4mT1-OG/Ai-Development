---
id: cron-embeddings-server
unit: embeddings-server.service
state: active
cadence: always-on (CPU, --device none)
owner: opencode
tags:
  - task
  - cron
dateCreated: 2026-12-05T22:30:00Z
dateModified: 2026-12-05T22:30:00Z
status_cmd: "systemctl --user is-active embeddings-server && curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9933/v1/models"
what: bge-small-en-v1.5-f16 embeddings on 127.0.0.1:9933, CPU-only, -c 2048, 12 threads.
health: active, enabled; startup 2026-12-05T20:41:10Z
updated: 2026-12-05T22:30:00Z
status: done
progress: "Verified active."
---

## Note
No active consumer recorded in AgentMemory — the pi-hermes-memory vector path was removed and n8n is disabled. If nothing uses :9933 this is ~70 MB of model in RAM plus 12 threads doing nothing. Left running pending operator decision (stopping it is safe: `systemctl --user stop embeddings-server`).

## Progress
- 2026-12-05T22:30:00Z | OpenCode | done | registered in cron-services tab; possible-unused noted for operator | next: Operator
- 2026-12-06T00:59:00Z | OpenCode | done | archived: moved from TaskNotes/Tasks/ to TaskNotes/Archive/ by Phase 1 (operator-approved, moves only, zero deletions); content unchanged | next: none
