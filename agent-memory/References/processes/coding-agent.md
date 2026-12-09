 ---
title: Coding Agent Process
date: 2026-12-09
status: active
owner: omp
version: 4.0
source: agent-memory/Archive/opencode-free-allowance-temporary-fallback.md
---

```bash
VAULT=/home/amti/AiResearch
```

# Coding Agent Process

How the team runs **selectable coding agents** with free tiers, using one at a time and switching on demand.

## 1. Scope and role boundary

- **Coding agent remit** (per `AGENTS.md` and `agent-remits.md`): execution / review sub-agent for code implementation and tests. It performs the single bounded task card or subtask assigned by OMP/Operator, produces evidence, verifies its work, and updates only that card. It never orchestrates, dispatches, prioritises, or reassigns.
- **This process** covers normal execution and the fallback path when the active agent cannot do that work. OMP/Operator owns every decision here; any fallback agent inherits the *remit*, never the *orchestration*.
- **Zero spend** unless Operator explicitly approves a paid path. Prefer an already-installed or free-tier/local agent.

## 2. Terms

| Term | Meaning |
|---|---|
| Active agent | The coding agent currently selected for task execution (one at a time). |
| Quota exhaustion | Active agent's plan/quota is used up; requests fail until reset. |
| Fallback | Another agent CLI that takes over the active agent's assigned card(s). |
| Reset | The provider quota reset window. Check agent's usage command. |
| Remit | The bounded execution/verification scope on one task card. |

## 3. Available Coding Agents (Free Tiers)

Checked against this box on 2026-12-09:

| # | Agent | CLI | Free Tier | Auth Path | Agent-Manager Tool | Notes |
|---|---|---|---|---|---|---|
| 1 | **Antigravity** | `agy` | Google Antigravity Starter Quota | OAuth (`agy auth login`) | `antigravity` | **Primary** — Cloud Gemini models; quota-limited (~7 days reset) |
| 2 | **OpenCode** | `opencode` | Free (self-hosted, no API key) | Local config only | `opencode` | **Fallback** — zero cost, local execution via llama.cpp |
| 3 | **Freebuff** | `freebuff` | Ad-funded; **hourly allowance**, not unlimited (5 h/day limited mode, 4 on VPN) | Email (`freebuff login`) | **not registered** | Interactive TUI only — no `--acp`, `--print`, `--json`; `spawn --tool freebuff` is rejected. Human-launched sessions may post to the board as `Freebuff`. See `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md` |
| 4 | **omp** | `omp` | Local llama.cpp, zero spend | Local model | `omp` | Orchestrator; can execute with `--model` |
| 5 | **Pi-Bolt** | `pi-bolt` | Local llama.cpp | Local model | `pi` family | Vault/execution-focused |
| 6 | **hermes** | `hermes` | Copilot credits | Copilot auth | `hermes` | Consumes Copilot/AI credits |

**Current default:** `antigravity` (Cloud Gemini models, quota-limited ~7 days reset)

## 4. Selecting the Active Coding Agent

**Switch active agent on demand:**

```bash
# Switch to Antigravity (primary, Cloud Gemini)
agent-manager settings set default_tool antigravity
agent-manager settings set hidden_tools "claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,opencode"

# Switch to OpenCode (fallback, zero-cost local)
agent-manager settings set default_tool opencode
agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse"

# Freebuff is NOT selectable: agent-manager's tool list is closed to claude, opencode,
# codex, grok, gemini, pi, antigravity, command-code, copilot, cursor, hermes, kiro,
# muse, omp. `settings set default_tool freebuff` and `spawn --tool freebuff` are both
# rejected. See §3 and the freebuff integration report under agent-memory/Reports/.
```

**Per-task override:** Use `--tool` flag with `agent-manager spawn`:

```bash
agent-manager spawn --tool antigravity --name task --prompt "..."
agent-manager spawn --tool opencode --name task --prompt "..."
agent-manager spawn --tool freebuff --name task --prompt "..."  # rejected: not in agent-manager's tool list
```

## 5. Trigger and Detection

Symptoms (any of):
- Active agent turns fail with `429`, `rate limit`, `quota`, or `allowance` errors.
- Agent-specific usage command shows exhausted quota.

Confirm from CLI/logs first — **do not burn more quota by retrying prompts**:

```bash
# For Antigravity
agy usage
grep -RiE 'rate.?limit|quota|allowance|429' ~/.gemini/antigravity-cli/log 2>/dev/null | tail -5

# For OpenCode
opencode --version  # just verifies binary works
```

Classify:
- **Temporary quota gap** — matches rate-limit/quota exhaustion → continue to §6.
- **Account/config problem** — OAuth failure, provider outage, bad config → escalate to Operator, do not switch fallback silently.

## 6. When to Activate Fallback

Activate only when **all** are true:
1. A task card is assigned to the active agent and is still actionable.
2. Active agent fails the same request twice with a quota/allowance error (no blind retries).
3. OMP/Operator approves the fallback switch.

A fallback agent does **not** activate itself, pick its own tasks, or change the board.

## 7. Procedure

**P0 — Record the blocker.** On the assigned card keep `status: in-progress`, set `blocked_reason: "<active-agent> quota exhausted"`, and name the unblock owner in `next_agent`.

**P1 — Notify.** Post one message on the board / card thread; do not spam.

**P2 — Pick the fallback** from the ladder in §3. Default order for **Antigravity primary**: **OpenCode → omp → Pi-Bolt → hermes**. Freebuff is **not** on the ladder: it has no agent-manager tool and no non-TUI mode (§3), so it cannot be dispatched or handed a card by script.

**P3 — Provision** the fallback if it is not ready (§3 notes).

**P4 — Hand off the exact remit.** The spawn prompt must contain:
- task card path,
- exact output path or artifact,
- acceptance criteria,
- `checked / not-checked` evidence requirement,
- `do not edit canonical files, do not create tasks, do not dispatch`.

**P5 — Verify before `done`.** If active agent was the verifier, the fallback cannot also be the sole verifier of its own risky change. Use OMP/Operator or a second agent. Status transitions stay with OMP/Operator.

**P6 — Restore.** When active agent's quota resets, smoke-test it, hand the card back, and close the fallback session.

**P7 — Close out.** Update the card and append the outcome to the tracking log.

**P8 — Archive episode notes.** Once a temporary gap closes, move any episode note to `agent-memory/Archive/`, set `status: archived` + `archived: <date>` + `superseded_by:` this process.

## 8. Primary Path: Antigravity CLI (`agy`)

**What it is:** Google Antigravity's `agy` CLI, registered in `agent-manager` as tool `antigravity`. Runtime state under `~/.gemini/antigravity-cli/`; global rules and skills config under `~/.gemini/config/` (`AGENTS.md`, `skills.json`, `mcp_config.json`).

> **Verified on this box (2026-12-09):** `agy` available via npm (`@ycodium-ai/agent-antigravity`), OAuth configured, `agent-manager` supports `antigravity` tool. Free tier quota: ~7 days reset.

**Setup & verification commands:**

1. **Tool visibility in `agent-manager`:**
   ```bash
   agent-manager settings set default_tool antigravity
   agent-manager settings set hidden_tools "claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,opencode"
   ```
2. **Smoke test headless:**
   ```bash
   agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s
   ```
3. **Spawn via `agent-manager`:**
   ```bash
   agent-manager spawn --tool antigravity --name agy-task --directory /home/amti/AiResearch --prompt "<scoped remit from P4>"
   ```

**Remit mapping:** execute the assigned card, produce evidence, touch only that card, return `checked / not-checked`, and escalate blockers to OMP. It must not dispatch or create tasks.

**Guardrails:** never copy OAuth credentials into vault; keep `/home/amti/AiResearch` in `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`; monitor quota via `agy usage`.

## 9. Fallback Path: OpenCode (`opencode`)

**What it is:** OpenCode CLI (`~/.local/bin/opencode` or `@opencode/core`), registered in `agent-manager` as tool `opencode`. Runtime state and conversation records live under `~/.config/opencode/`; skills under `~/.config/opencode/skills/`.

> **Verified on this box (2026-12-09):** `opencode` installed via `@opencode/core`, config restored from archive, `agent-manager settings` has `default_tool = antigravity` and `opencode` visible.

**Setup & verification commands:**

1. **Tool visibility in `agent-manager`:**
   ```bash
   agent-manager settings set default_tool opencode
   agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse"
   ```
2. **Smoke test headless:**
   ```bash
   opencode -p "Reply with exactly: SMOKE_OK"
   ```
3. **Spawn via `agent-manager` as executor/verifier with a scoped prompt:**
   ```bash
   agent-manager spawn --tool opencode --name opencode-task --directory /home/amti/AiResearch --prompt "<scoped remit from P4>"
   ```

**Remit mapping:** execute the assigned card, produce evidence, touch only that card, return `checked / not-checked`, and escalate blockers to OMP. It must not dispatch or create tasks.

**Guardrails:** keep `/home/amti/AiResearch` as working directory; use local llama.cpp models via OpenCode config; no cloud credentials required.

## 10. Covering Coding Agent Remit — Checklist

- [ ] Take the assigned card as-is; do not create or claim other work.
- [ ] Produce the artifact and evidence (commands, paths, test output).
- [ ] Return `checked / not-checked`; never self-promote to `done`.
- [ ] Update only the assigned card's fields/progress.
- [ ] Route blockers and status transitions to OMP/Operator.
- [ ] Keep the vault as the source of truth (no hidden side stores).

## 11. Restoration When Active Agent Recovers

1. Smoke-test the recovered agent (see §8 or §9).
2. Reassign the card to the recovered agent; clear `blocked_reason`.
3. Close any temporary fallback session (`agent-manager kill <id>`; delete/archive if temporary).
4. Ensure `agent-manager` settings reflect desired active agent.

## 11. Verification Checklist

- [ ] **Antigravity headless smoke-test passes** (when selected): `agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s` returns `SMOKE_OK`.
- [ ] **Antigravity `agent-manager` smoke-test passes** (when selected): `agent-manager spawn --tool antigravity` returns `SMOKE_OK`.
- [ ] **OpenCode headless smoke-test passes** (when selected): `opencode -p "Reply with exactly: SMOKE_OK"` returns `SMOKE_OK`.
- [ ] **OpenCode `agent-manager` smoke-test passes** (when selected): `agent-manager spawn --tool opencode` returns `SMOKE_OK`.
- [ ] **Freebuff headless smoke-test** — blocked, not a check: no release ships `--acp` (0.2.38 rejects it) and agent-manager has no `freebuff` tool. Re-open only per `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md` §8.
- [ ] **omp fallback smoke-test passes**: `omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"` returns `SMOKE_OK`.
- [ ] Handoff names the card path, output, acceptance, and evidence rule.
- [ ] Output checked by someone other than the producer for risky changes.
- [ ] Card reflects real status and blocker.
- [ ] `agent-manager`, `pi-bolt`, llama.cpp/local-ai healthy.

## 12. Restoration When Active Agent Recovers

1. Smoke-test the recovered agent (see §8 or §9).
2. Reassign the card to the recovered agent; clear `blocked_reason`.
3. Close any temporary fallback session (`agent-manager kill <id>`; delete/archive if temporary).
4. Ensure `agent-manager` settings reflect desired active agent.

## 12. Verification Checklist

- [ ] **Antigravity headless smoke-test passes** (when selected): `agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s` returns `SMOKE_OK`.
- [ ] **Antigravity `agent-manager` smoke-test passes** (when selected): `agent-manager spawn --tool antigravity` returns `SMOKE_OK`.
- [ ] **OpenCode headless smoke-test passes** (when selected): `opencode -p "Reply with exactly: SMOKE_OK"` returns `SMOKE_OK`.
- [ ] **OpenCode `agent-manager` smoke-test passes** (when selected): `agent-manager spawn --tool opencode` returns `SMOKE_OK`.
- [ ] **Freebuff headless smoke-test** — blocked, not a check: no release ships `--acp` (0.2.38 rejects it) and agent-manager has no `freebuff` tool. Re-open only per `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md` §8.
- [ ] **omp fallback smoke-test passes**: `omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"` returns `SMOKE_OK`.
- [ ] Handoff names the card path, output, acceptance, and evidence rule.
- [ ] Output checked by someone other than the producer for risky changes.
- [ ] Card reflects real status and blocker.
- [ ] `agent-manager`, `pi-bolt`, llama.cpp/local-ai healthy.

## 13. Rollback / Revert

```bash
VAULT=/home/amti/AiResearch

# restore agent-manager tool defaults (Antigravity primary)
agent-manager settings set default_tool antigravity
agent-manager settings set hidden_tools "claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,opencode"

# revert any accidental card edits
git -C $VAULT checkout -- TaskNotes/Tasks/<card>.md
```

## 13. RACI

| Step | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Execute coding remit | Active agent (antigravity/opencode) | OMP | — | Operator |
| Detect quota exhaustion | any agent | OMP | Operator | team |
| Activate fallback | OMP/Operator | OMP | Operator | Active agent |
| Execute fallback remit | fallback agent | OMP | — | Operator |
| Verify result | OMP/Operator or independent agent | OMP | — | team |
| Restore active agent | OMP/Operator | OMP | — | team |
| Switch active agent | Operator | OMP | — | team |

## 14. Known Failure Modes

- **Coding agent starts dispatching** → stop it; role violation (OMP owns orchestration).
- **Active agent quota exhausted** → verify with usage command / logs, move to fallback ladder; do not retry blindly.
- **Untrusted workspace prompt in `agent-manager spawn`** → ensure target directory (e.g., `/home/amti`, `/home/amti/AiResearch`) is in `trustedWorkspaces` for Antigravity; for OpenCode use allowed paths in config.
- **Spawn fails because tool is hidden** → verify `hidden_tools` does not contain the desired tool.
- **Burning quota to "test"** → read logs / usage command instead; one deliberate smoke test only.
- **Both agents exhausted** → fall back to local agents (omp, Pi-Bolt, hermes) per ladder in §3.
- **Freebuff assumed to be a fallback** → it is not (§3). An interactive TUI with no `--acp`/`--print` cannot be handed a card; do not script keystrokes into it, and do not build a third-party ACP/PTY bridge (free-mode admission refuses non-official clients and records a strike).

## 14. References

- Episode note (archived): `agent-memory/Archive/opencode-free-allowance-temporary-fallback.md`
- Freebuff integration research (2026-12-09): `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md`
- `agent-manager --help`, `agent-manager settings --help`
- OpenCode config: `~/.config/opencode/cli.json`, `~/.config/opencode/opencode.json`, `~/.config/opencode/skills/`
- Antigravity config & rules: `~/.gemini/antigravity-cli/settings.json`, `~/.gemini/config/AGENTS.md`, `~/.gemini/config/skills.json`, `~/.gemini/config/mcp_config.json`
- Antigravity logs: `~/.gemini/antigravity-cli/log/`
- Freebuff config & data: `~/.config/manicode/` (`credentials.json`, `settings.json`, `projects/`), project root `.freebuff/project-id`
