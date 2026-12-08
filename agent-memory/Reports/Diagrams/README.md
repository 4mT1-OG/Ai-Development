---
title: Diagrams (Archify)
date: 2026-12-05
status: active
---

# Diagrams (Archify convention)

Use the **Archify** skill (`archify` / `archify-pr`) for architecture/flow/sequence/ERD/timeline diagrams.

## Where to save
- Prefer vault-visible outputs for reviewable work:
  - `AgentMemory/Reports/Diagrams/<type>-<slug>-<YYYYMMDD-HHMMSS>/`
  - Keep both `candidate.json` (or draft) and the generated `.html` in the same folder.
- Default Archify output (`.archify/` in working dir) is fine for scratch runs; copy/move important diagrams here.

## How to use in Obsidian
- Obsidian will not fully render the interactive Archify HTML inline.
- Link from a note, e.g.:
  - `[Agent orchestration diagram](AgentMemory/Reports/Diagrams/architecture-agent-orchestration-20261205-033500/agent-orchestration.html)`
- Open the HTML in a browser for the interactive view/export.

## Notes
- Do not store secrets in diagram candidates.
- Mark unknowns; do not invent architecture facts.
- Browser-check may be skipped on machines without Chrome/Chromium; validate/deliver/check gates still apply.
