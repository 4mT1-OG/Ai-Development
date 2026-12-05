---
title: Pi Agent Skills/Capabilities Audit
date: 2026-12-05
status: draft-proposal
owner: opencode
---

# Pi Agent — Skills/Capabilities Audit (2026-12-05)

## Summary
Pi (main) has **no configured SKILL.md skills** (`settings.skills` not set). It uses extensions + npm packages. Pi-Bolt has the 9 Obsidian SKILL.md skills (already in vault).

## Configured (Pi main, ~/.pi/agent/settings.json)
- **Default provider/model:** llama-server / `Ornith-1.5-9B-Q4_K_M` (local, 32k ctx after 2026-12-05 change)
- **Extensions (configured):** `/home/amti/.pi/agent/npm/node_modules/pi-llama-server/extensions/llama-server.ts`
- **Extensions present (dir):** `~/.pi/agent/extensions/obsidian-vault/index.ts` (present; verify auto-load behavior)
- **Packages:** `@juicesharp/rpiv-ask-user-question`, `pi-open-tui`, `pi-tool-repair`, `pi-web-access`, `pi-goal-x`
- **Removed (2026-12-05):** `pi-hermes-memory` (vault memory framework used instead)

## Role fit (proposed, non-overlapping)
- Pi = read/research/context-retrieval/evidence packs. No vault writes, no orchestration, no implementation ownership.
- OpenCode = orchestrate/verify/implement.
- Pi-Bolt = vault executor/writer.

## Gaps / recommendations
- No Pi SKILL.md skills in vault (none exist). If Pi needs skills, add only non-overlapping ones (evidence-pack, research-brief, context-freshness check) as proposals.
- For 32k local model, keep Pi lean: avoid heavy packages not needed for research lane.
- Confirm whether `obsidian-vault` extension is intentionally loaded for Pi main (overlaps with Pi-Bolt vault-executor remit); if not needed, disable.

## Checked / not checked
- Checked: settings.json, extensions dir, package list, pi-bolt skill separation.
- Not checked: runtime-loaded extension behavior; actual prompt/tool overhead per package.