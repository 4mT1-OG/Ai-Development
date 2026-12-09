---
title: Coding Agent Process
date: 2026-12-09
status: active
owner: omp
version: 2.0
source: agent-memory/Archive/opencode-free-allowance-temporary-fallback.md
---

```bash
VAULT=/home/amti/AiResearch
```

# Coding Agent Process

How the team runs the primary coding agent (**Antigravity CLI**, `agy`) and keeps work moving if it cannot execute its remit (e.g., quota exhaustion or account outage).

## 1. Scope and role boundary

- **Antigravity (`agy`) remit** (per `AGENTS.md` and `agent-remits.md`): execution / review sub-agent for code implementation and tests. It performs the single bounded task card or subtask assigned by OMP/Operator, produces evidence, verifies its work, and updates only that card. It never orchestrates, dispatches, prioritises, or reassigns.
- **This process** covers both normal Antigravity execution and the fallback path when Antigravity cannot do that work. OMP/Operator owns every decision here; any fallback agent inherits the *remit*, never the *orchestration*.
- **Zero spend** unless Operator explicitly approves a paid path. Prefer an already-installed or free-tier/local agent.

## 2. Terms

| Term | Meaning |
|---|---|
| Quota exhaustion | Antigravity plan/quota is used up; requests fail until reset. |
| Fallback | Another agent CLI that takes over Antigravity's assigned card(s). |
| Reset | The provider quota reset window. Check `agy usage` instead of guessing. |
| Remit | The bounded execution/verification scope on one task card. |

## 3. Trigger and detection

Symptoms (any of):

- Antigravity turns fail with `429`, `rate limit`, `quota`, or `allowance` errors.
- `agy -p "..."` errors out or `agy usage` shows exhausted quota.

Confirm from CLI/logs first — **do not burn more quota by retrying prompts**:

```bash
agy --version
agy usage
ls -lt ~/.gemini/antigravity-cli/log 2>/dev/null | head
grep -RiE 'rate.?limit|quota|allowance|429' ~/.gemini/antigravity-cli/log 2>/dev/null | tail -5
```

Classify:

- **Temporary quota gap** — matches rate-limit/quota exhaustion → continue to §5.
- **Account/config problem** — OAuth failure, provider outage, bad config → escalate to Operator,
  do not switch fallback silently.

## 4. When to activate fallback

Activate only when **all** are true:

1. A task card is assigned to Antigravity and is still actionable.
2. Antigravity fails the same request twice with a quota/allowance error (no blind retries).
3. OMP/Operator approves the fallback switch.

A fallback agent does **not** activate itself, pick its own tasks, or change the board.

## 5. Procedure

**P0 — Record the blocker.** On the assigned card keep `status: in-progress`, set
`blocked_reason: "antigravity quota exhausted"`, and name the unblock owner in `next_agent`.

**P1 — Notify.** Post one message on the board / card thread; do not spam.

**P2 — Pick the fallback** from the ladder in §6. Default order: omp → Pi-Bolt → hermes →
(install-gated) Gemini CLI.

**P3 — Provision** the fallback if it is not ready (§6 notes).

**P4 — Hand off the exact remit.** The spawn prompt must contain:
- task card path,
- exact output path or artifact,
- acceptance criteria,
- `checked / not-checked` evidence requirement,
- `do not edit canonical files, do not create tasks, do not dispatch`.

**P5 — Verify before `done`.** If Antigravity was the verifier, the fallback cannot also be the
sole verifier of its own risky change. Use OMP/Operator or a second agent. Status transitions
stay with OMP/Operator.

**P6 — Restore.** When Antigravity's quota resets, smoke-test it (`agy -p "Reply with exactly: SMOKE_OK"`), hand the card back, and close the fallback session.

**P7 — Close out.** Update the card and append the outcome to the tracking log.

**P8 — Archive episode notes.** Once a temporary gap closes, move any episode note to `agent-memory/Archive/`, set `status: archived` + `archived: <date>` + `superseded_by:` this process.

## 6. Coding agent & fallback ladder

Checked against this box on 2026-12-09: `agent-manager 0.50.0`, `default_tool = antigravity`,
hidden tools `claude,codex,command-code,cursor,gemini,grok,kiro,muse,opencode`; installed agents:
`agy` (Antigravity CLI 1.5.27), `opencode`, `omp`, `pi`, `pi-bolt`, `hermes`. OpenCode remains installed on standby (`~/.opencode/bin/opencode`, `~/.config/opencode/` preserved) to be selected when required.

| #   | Candidate                   | Status here                              | Cost / auth path                                          | agent-manager                         | Notes                                                                    |
| --- | --------------------------- | ---------------------------------------- | --------------------------------------------------------- | ------------------------------------- | ------------------------------------------------------------------------ |
| 1   | **Antigravity CLI** (`agy`) | **installed, primary, verified**         | Google Antigravity OAuth (`agy`)                          | `default_tool = antigravity` (visible) | Primary coding agent (`agy -p` headless; `agent-manager spawn --tool antigravity`) |
| 2   | **omp** (oh-my-pi)          | installed and **proven**                 | local llama.cpp model `Ornith-1.5-9B-Q4_K_M`, zero spend  | built-in tool `omp`                   | orchestrator; fallback execution requires explicit `--model`             |
| 3   | **Pi-Bolt**                 | installed                                | local llama.cpp model                                     | `pi` family                           | vault/execution-focused; keep scope tight                                |
| 4   | **hermes**                  | installed, active                        | Copilot-provider credits (if present)                     | built-in tool `hermes`                | consumes Copilot/AI credits                                              |
| 5   | **Gemini CLI**              | not installed                            | free Gemini API key, Flash models only                    | built-in tool `gemini` (hidden)       | key-gated; weakest models                                                |

**Standby / Archived:** **OpenCode** (kept installed with config and logs preserved on 2026-12-09 so `agy` or `opencode` can be selected as required; currently hidden in `agent-manager` unless un-hidden).

**Excluded:** Qwen Code (free OAuth discontinued), Freebuff (no agent-manager integration), Crush/Goose/Aider/Cline (bring-your-own paid key), **GitHub Copilot CLI** (installed, smoke-tested, then removed at user request).

Proven zero-cost local fallback test (**omp**):

```bash
omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"
```

Pi-Bolt is the next choice for bounded execution.

## 7. Primary path: Antigravity CLI (`agy`)

**What it is:** Google Antigravity's `agy` CLI (`~/.local/bin/agy`, v1.5.27), registered in `agent-manager` as the default tool `antigravity`. Runtime state and conversation records live under `~/.gemini/antigravity-cli/`; global rules and skills config live under `~/.gemini/config/` (`AGENTS.md`, `skills.json`, `mcp_config.json`).

> **Verified on this box (2026-12-09):** `agy` installed at `~/.local/bin/agy`, OAuth active, `agent-manager settings` has `default_tool = antigravity` and `opencode` hidden, headless `agy -p "Reply with exactly: SMOKE_OK"` and `agent-manager spawn --tool antigravity` both returned `SMOKE_OK`.

**Setup & verification commands:**

1. **Tool visibility & default in `agent-manager`:**
   ```bash
   agent-manager settings set default_tool antigravity
   agent-manager settings set hidden_tools "claude,codex,command-code,cursor,gemini,grok,kiro,muse,opencode"
   ```
2. **Smoke test headless:**
   ```bash
   agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s
   ```
3. **Spawn via `agent-manager` as executor/verifier with a scoped prompt:**
   ```bash
   agent-manager spawn --tool antigravity --name agy-task --directory /home/amti/AiResearch --prompt "<scoped remit from P4>"
   ```

**Remit mapping:** execute the assigned card, produce evidence, touch only that card, return
`checked / not-checked`, and escalate blockers to OMP. It must not dispatch or create tasks.

**Guardrails:** never copy or upload OAuth credentials into the vault; keep `/home/amti/AiResearch` in `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`; keep auto-edits bounded to the assigned card's scope.

## 8. Covering coding-agent remit — checklist

- [ ] Take the assigned card as-is; do not create or claim other work.
- [ ] Produce the artifact and evidence (commands, paths, test output).
- [ ] Return `checked / not-checked`; never self-promote to `done`.
- [ ] Update only the assigned card's fields/progress.
- [ ] Route blockers and status transitions to OMP/Operator.
- [ ] Keep the vault as the source of truth (no hidden side stores).

## 9. Restoration when primary quota resets

1. Smoke-test Antigravity with `agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s`.
2. Reassign the card to Antigravity; clear `blocked_reason`.
3. Close any temporary fallback session (`agent-manager kill <id>`; delete/archive it if temporary).
4. Ensure `agent-manager` settings remain `default_tool = antigravity` and `opencode` hidden.

## 10. Verification checklist

- [ ] **Antigravity headless smoke-test passes**: `agy -p "Reply with exactly: SMOKE_OK" --print-timeout 30s` returns `SMOKE_OK`.
- [ ] **Antigravity `agent-manager` smoke-test passes**: `agent-manager spawn --tool antigravity` returns `SMOKE_OK`.
- [ ] **omp fallback smoke-test passes**: `omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"` returns `SMOKE_OK`.
- [ ] Handoff names the card path, output, acceptance, and evidence rule.
- [ ] Output checked by someone other than the producer for risky changes.
- [ ] Card reflects real status and blocker.
- [ ] `agent-manager`, `pi-bolt`, llama.cpp/local-ai healthy.

## 11. Rollback / revert

```bash
VAULT=/home/amti/AiResearch

# restore agent-manager tool defaults
agent-manager settings set default_tool antigravity
agent-manager settings set hidden_tools "claude,codex,command-code,cursor,gemini,grok,kiro,muse,opencode"

# revert any accidental card edits
git -C $VAULT checkout -- TaskNotes/Tasks/<card>.md
```

## 12. RACI

| Step | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Execute coding remit | Antigravity (`agy`) | OMP | — | Operator |
| Detect quota exhaustion | any agent | OMP | Operator | team |
| Activate fallback | OMP/Operator | OMP | Operator | Antigravity |
| Execute fallback remit | fallback agent | OMP | — | Operator |
| Verify result | OMP/Operator or independent agent | OMP | — | team |
| Restore Antigravity | OMP/Operator | OMP | — | team |

## 13. Known failure modes

- **Coding agent starts dispatching** → stop it; role violation (OMP owns orchestration).
- **Antigravity quota exhausted** → verify with `agy usage` / logs, move to fallback ladder; do not retry blindly.
- **Untrusted workspace prompt in `agent-manager spawn`** → ensure target directory (e.g., `/home/amti`, `/home/amti/AiResearch`) is in `trustedWorkspaces` in `~/.gemini/antigravity-cli/settings.json`.
- **Spawn fails because tool is hidden** → verify `hidden_tools` does not contain `antigravity`.
- **Burning quota to "test"** → read logs / `agy usage` instead; one deliberate smoke test only.

## 14. References

- Episode note (archived): `agent-memory/Archive/opencode-free-allowance-temporary-fallback.md`
- `agent-manager --help`, `agent-manager settings --help`, `agy --help`
- Antigravity config & rules: `~/.gemini/antigravity-cli/settings.json`, `~/.gemini/config/AGENTS.md`, `~/.gemini/config/skills.json`, `~/.gemini/config/mcp_config.json`
- Antigravity logs: `~/.gemini/antigravity-cli/log/`
