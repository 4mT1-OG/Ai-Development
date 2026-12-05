---
title: Pi Agent Skills/Capabilities Audit
date: 2026-12-05
status: draft-proposal
owner: opencode
---

# Pi Agent — Skills/Capabilities Audit (2026-12-05, refreshed)

## Evidence
- `~/.pi/agent/settings.json` inspected (no `skills` configured).
- `~/.agents/skills/` contains `archify`, `archify-pr` (globally installed).
- Live Pi session `session-setup` (797ec5cf) reported capability inventory after restart.
- Pi AM sessions restarted to pick up config changes.

## Skills (effective)
| Skill | Source | Status | Notes |
|---|---|---|---|
| archify | `~/.agents/skills/archify/SKILL.md` (global) | available | diagram/explainer skill |
| archify-pr | `~/.agents/skills/archify-pr/SKILL.md` (global) | available | PR/branch diff diagrams |

No Pi-only SKILL.md skills configured in `~/.pi/agent/settings.json`.

## Extensions / packages (Pi main)
- **Configured extension:** `pi-llama-server` (`~/.pi/agent/npm/node_modules/pi-llama-server/extensions/llama-server.ts`) — patched to take context window from model (`meta.n_ctx`/`context_length`).
- **Present extension dir:** `~/.pi/agent/extensions/obsidian-vault/index.ts` (present; verify intended load/overlap).
- **Packages:** `@juicesharp/rpiv-ask-user-question`, `pi-open-tui`, `pi-tool-repair`, `pi-web-access`, `pi-goal-x`.
- **Removed:** `pi-hermes-memory` (2026-12-05, vault memory framework used).

## Runtime/tools reported by session-setup
- Tools: bash, read, edit, write, ask_user_question, web_search, source_check, fetch_content, get_search_content, goal tools, obsidian-vault tools (read-file/search-notes/write-note/list-notes).
- Model: llama-server / `Ornith-1.5-9B-Q4_K_M` (local 9B), 32k target.
- No MCP servers configured.

## Role / overlap assessment
- **Pi role (intended):** read/research/context-retrieval/evidence packs; short bounded tasks on 32k local model.
- **Overlap risk:** obsidian-vault write capability overlaps Pi-Bolt vault-executor remit. If Pi is read-only lane, disable or avoid write use.
- **Good fit:** web research + evidence verification, context gathering, diagnosis summaries handed to OpenCode.

## Recommendations (no config changes applied)
1. Keep Pi lean for 32k: avoid adding heavy skills/packages.
2. Decide if Pi should keep `obsidian-vault` extension (write-capable) or be read-only.
3. If new Pi skills are added, only non-overlapping: evidence-pack / research-brief / context-freshness checklist (vault-first, no writes).
4. Keep OpenCode as orchestrator/verifier; Pi-Bolt as vault executor.

## Checked / not checked
- Checked: settings, global skills, extension files, session inventory, prior smoke tests.
- Not checked: per-package prompt/tool overhead; whether obsidian-vault extension is auto-loaded at runtime despite not listed in `settings.extensions`.