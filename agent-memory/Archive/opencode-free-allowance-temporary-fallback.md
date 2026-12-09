---
title: "OpenCode free allowance exhausted — temporary fallback agent"
date: 2026-12-05
tags: [agents, agent-manager, opencode, copilot]
status: archived
archived: 2026-12-09
superseded_by: agent-memory/References/processes/coding-agent.md
---

# OpenCode free allowance exhausted — temporary fallback

> **Archived 2026-12-09.** Superseded by `agent-memory/References/processes/coding-agent.md`.
> Kept for the decision record only (why omp, what was tested, what was rejected).

## Context

OpenCode is temporarily unusable: the free model allowance (opencode free models, daily limit) is exhausted. This is a **days-long** gap until the allowance resets — not a permanent migration. Constraint from the start: **zero spend**, and the replacement must fit the **agent-manager workflow** (spawn / revive / status / cross-session messaging via `agent-manager`).

## Hard constraint that shaped the shortlist

`agent-manager` v0.50.0 only manages its **built-in tools** (from `agent-manager settings list`):

> claude, opencode, codex, grok, gemini, pi, antigravity, command-code, copilot, cursor, hermes, kiro, muse, omp

Currently active (un-hidden) on this box: `opencode`, `pi`, `hermes`. Hidden but flippable: `copilot`, `gemini`, etc. Non-built-in CLIs (Freebuff, Crush, Goose, Aider, Cline) get no launch/revive/status integration — they'd run as unmanaged sessions, so they were excluded.

## Top-3 comparison

| Candidate | License | Zero-cost model path | Install | agent-manager | Catch |
|---|---|---|---|---|---|
| **GitHub Copilot CLI** (`@github/copilot`) | proprietary, free plan | **Copilot Free plan**: 2,000 completions/mo + AI Credits allowance incl. CLI + agent mode, no card | `npm install -g @github/copilot` (Node 22+) | **built-in tool** (v0.50.0 release notes; currently hidden, one settings change) | Needs GitHub sign-in (user action); auto model selection only on Free |
| **hermes** (already installed, v0.18.2) | OSS (hermes-agent) | Models via `copilot` provider (gpt-5.4 etc.) or `moa` mixture — same Copilot credits | already at `~/.local/bin/hermes` | built-in tool, active | Depends on whatever Copilot credits it consumes |
| **Gemini CLI** | Apache-2.0 | Free Gemini API key: ~250 req/day, **Flash models only** (Google-login free tier shut down Jun 18, 2026 — replaced by Antigravity CLI) | `npm install -g @google/gemini-cli` | built-in tool (hidden, needs un-hide) | User must create free API key; weakest models of the three |

Excluded with reasons:
- **Qwen Code** (Apache-2.0, `npm i -g @qwen-code/qwen-code`): Qwen OAuth free tier **discontinued** Apr 15, 2026 → subscription or Alibaba key required. Not zero-cost.
- **Freebuff** (MIT, ads-funded, no key): zero-cost and no signup, but **no agent-manager integration** and models run in the cloud behind text ads.
- **Crush / Goose / Aider / Cline CLI**: fine OSS agents but bring-your-own-key; also no built-in agent-manager integration.

## Recommendation

**GitHub Copilot CLI** as the temporary fallback.

Rationale: it is the only candidate that is simultaneously (a) an agent-manager built-in tool, so spawn/revive/status/messaging work like opencode does today, (b) free at the plan level with a real model allowance for CLI + agent mode, (c) installable in one npm command with no config, and (d) mainstream enough that its quota behaves like opencode's free allowance did — i.e., a genuine drop-in for the same "free allowance until it resets" workflow. Gemini CLI's free tier is Flash-only and key-gated; hermes' free path still bottoms out in the same Copilot credits, making it the natural second step if Copilot CLI's limits get tight. Freebuff remains the zero-friction curiosity but stays outside the managed workflow.

## Setup steps

```bash
# install (agent-doable, zero cost)
npm install -g @github/copilot

# user action required: GitHub login with an account on the Copilot Free plan
copilot   # follow interactive login

# make agent-manager show it
agent-manager settings set hidden_tools ""   # or remove 'copilot' from the list
```

## Uninstall / revert

```bash
npm uninstall -g @github/copilot
agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,omp"  # restore original
```

Nothing in this plan touches opencode, pi-bolt, the local-ai/llama.cpp setup, or the n8n memory setup. No local model server is started.

## Verification results (2026-12-05)

| Check | Result |
|---|---|
| `npm install -g @github/copilot` | ✅ added 3 pkgs, `copilot` 1.0.121 at `~/.local/bin/copilot` |
| Smoke prompt `copilot -p "Reply with exactly: SMOKE_OK"` | ✅ returned `SMOKE_OK`, 0.08 AI Credits (Free plan auth already on box; no keys entered) |
| agent-manager integration | ✅ `copilot` un-hidden via `agent-manager settings set hidden_tools ...` (verified), now a visible built-in tool beside `opencode`/`pi`/`hermes`; v1.0.121 ≥ required 1.0.51 |
| Baseline untouched | ✅ `opencode v2.4.5`, `pi-bolt 1.7.0` both still run; no llama.cpp/local server started |

Optional final check (needs your OK — spawning managed sessions is a user-gated action): `agent-manager spawn --tool copilot` once to confirm launch/revive/status end-to-end.

## Outcome: omp chosen and installed (2026-12-05)

**omp** (oh-my-pi, MIT, Stencil Labs, fork of Pi) replaced GitHub Copilot CLI as the pick. Copilot CLI was installed first, smoke-tested, then **deleted at user request** (`npm uninstall -g @github/copilot`).

### What was done

1. Installed via official installer: `curl -fsSL https://omp.sh/install | sh` → **omp 19.4.4** at `/home/amti/.local/bin/omp`.
2. **agent-manager integration**: `omp` un-hidden (`agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,cursor,gemini,grok,kiro,muse"` — verified). Managed-session smoke test: `agent-manager spawn --tool omp --name omp-smoke` launched fine (omp TUI rendered as a managed session); it parked at omp onboarding step 1/6 (provider sign-in) because no omp credentials exist on this box — session killed after the check.
3. **Model access — zero cost, working**: omp auto-discovers the local llama.cpp models. Headless smoke test with the already-present model passed:
   `omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"` → `SMOKE_OK` (Q4 9B on the RTX 2070 SUPER).
4. **Installation lockdown (user request)**: omp config set — `skills.enabled=false`, `skillful=false`, `marketplace.autoUpdate=off`, `skills.enableSkillCommands=false`, `eval.tools.enabled=false`, `toolInterceptor.enabled=true`, and `bash.patterns` blocking `bun/npm/pnpm/yarn add|install`, `pip install`, `omp plugin|skill|install|setup`, and `curl … | sh`. Note: `tools.approvalMode` is `yolo` in omp's defaults — revisit if running unattended.
5. Sign-in path for cloud models is the user's action: `omp login` (interactive) or `omp login <provider>` — GitHub Copilot, OpenAI/Anthropic subscriptions (paid), OpenRouter (pay-per-use), Gemini API key (free tier) all offered; no keys entered by the agent.

### Uninstall omp / revert agent-manager

```bash
curl -fsSL https://omp.sh/install | sh -s -- --uninstall          # removes the binary
agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,omp"  # restore original list
rm -rf ~/.omp                                                       # omp config/sessions
```

### Baseline verification

`opencode v2.4.5` and `pi-bolt 1.7.0` both still run; local-ai/llama.cpp untouched; no server was started for this (omp loads the GGUF through its own llama.cpp integration).

## Sources

- <https://docs.github.com/en/copilot/get-started/plans> — Copilot plans: Free includes CLI + agent mode, 2,000 completions, AI Credits allowance
- <https://www.npmjs.com/package/@github/copilot> — CLI package, install command
- <https://docs.github.com/en/copilot/get-started/cli-quickstart> — install + auth prerequisites
- <https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/quota-and-pricing.md> + <https://agentdeals.dev/vendor/gemini-cli> — Gemini CLI quotas, Jun 2026 Google-login shutdown
- <https://github.com/QwenLM/qwen-code/issues/3210> — Qwen OAuth free tier disabled
- <https://freebuff.com/cli> — Freebuff positioning (excluded: no agent-manager integration)
- local: `agent-manager settings list`, `agent-manager --help`, `~/.config/agent-manager/catalogs/*.json`