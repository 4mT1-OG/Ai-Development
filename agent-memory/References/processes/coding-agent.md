---
title: Coding Agent Fallback Process
date: 2026-12-09
status: active
owner: omp
version: 1.1
source: agent-memory/Archive/opencode-free-allowance-temporary-fallback.md
---

# Coding Agent Fallback Process

How the team keeps a coding agent working when the primary one cannot execute its remit.
Written for the OpenCode free-allowance exhaustion case: a **temporary gap** (allowance
resets), not a migration.

## 1. Scope and role boundary

- **OpenCode remit** (per `AGENTS.md`): execution / review sub-agent. It performs the one
  bounded task card assigned by OMP/Operator, produces evidence, verifies its work, and
  updates only that card. It never orchestrates, dispatches, prioritises, or reassigns.
- **This process** covers only the gap where OpenCode cannot do that work. OMP/Operator owns
  every decision here; the fallback agent inherits the *remit*, never the *orchestration*.
- **Zero spend** unless Operator explicitly approves a paid path. Prefer an already-installed
  or free-tier agent.

## 2. Terms

| Term | Meaning |
|---|---|
| Free-tier exhaustion | OpenCode's free model quota is used up; requests fail until the daily reset. |
| Fallback | Another agent CLI that takes over OpenCode's assigned card(s). |
| Reset | The daily free-model allowance reset. No fixed clock time assumed — check the provider. |
| Remit | The bounded execution/verification scope on one task card. |

## 3. Trigger and detection

Symptoms (any of):

- OpenCode turns fail with `429`, `rate limit`, `quota`, `free usage`, or `allowance` errors.
- The configured free model is unavailable or silently refuses until reset.
- OpenCode starts but every prompt errors out.

Confirm from logs first — **do not burn more quota by retrying prompts**:

```bash
opencode --version
ls -lt ~/.local/share/opencode/log 2>/dev/null | head
grep -RiE 'rate.?limit|quota|allowance|429|free' ~/.local/share/opencode/log 2>/dev/null | tail -5
```

Classify:

- **Temporary** — matches the free-tier reset pattern → continue to §5.
- **Account/config problem** — auth failure, provider outage, bad key → escalate to Operator,
  do not switch fallback (it will not help).

## 4. When to activate

Activate only when **all** are true:

1. A task card is assigned to OpenCode and is still actionable.
2. OpenCode fails the same request twice with a quota/allowance error (no blind retries).
3. OMP/Operator approves the fallback switch.

A fallback agent does **not** activate itself, pick its own tasks, or change the board.

## 5. Procedure

**P0 — Record the blocker.** On the assigned card keep `status: in-progress`, set
`blocked_reason: "opencode free tier exhausted (reset: unknown)"`, and name the unblock owner
in `next_agent`.

**P1 — Notify.** Post one message on the board / card thread; do not spam.

**P2 — Pick the fallback** from the ladder in §6. Default order: Antigravity CLI → omp →
Pi-Bolt → hermes → (install-gated) Gemini/Copilot CLI.

**P3 — Provision** the fallback if it is not ready (§7 for Antigravity, §6 notes for others).

**P4 — Hand off the exact remit.** The spawn prompt must contain:
- task card path,
- exact output path or artifact,
- acceptance criteria,
- `checked / not-checked` evidence requirement,
- `do not edit canonical files, do not create tasks, do not dispatch`.

**P5 — Verify before `done`.** If OpenCode was the verifier, the fallback cannot also be the
sole verifier of its own risky change. Use OMP/Operator or a second agent. Status transitions
stay with OMP/Operator.

**P6 — Restore.** When OpenCode's allowance resets, smoke-test it, hand the card back, and
close the fallback session.

**P7 — Close out.** Update the card and append the outcome to the tracking log.

**P8 — Archive the episode note.** Once the gap is closed, the temporary-fallback note (e.g.
`Notes/opencode-free-allowance-temporary-fallback.md`) is no longer needed. Move it to
`agent-memory/Archive/`, set `status: archived` + `archived: <date>` + `superseded_by:` this
process, and repoint any `source:`/reference lines. Do not delete it — it holds the decision
and test record.

## 6. Fallback ladder and alternatives

Checked against this box on 2026-12-09: `agent-manager 0.50.0`, hidden tools
`antigravity,claude,codex,command-code,cursor,gemini,grok,kiro,muse`; installed agents:
`opencode`, `omp`, `pi`, `pi-bolt`, `hermes`. Not installed: `agy`/`antigravity`, `gemini`,
`codex`, `claude`, `grok`. GitHub Copilot CLI was installed, smoke-tested, then removed.

| # | Candidate | Status here | Zero-cost path | agent-manager | Catch |
|---|---|---|---|---|---|
| 1 | **omp** (oh-my-pi) | installed and **proven** (2026-12-05) | local llama.cpp model `Ornith-1.5-9B-Q4_K_M`, zero spend | built-in tool `omp` | cloud setup parks at onboarding; must pass `--model` explicitly |
| 2 | **Antigravity CLI** (`agy`) | **not installed**; built-in `antigravity` hidden | Antigravity/Gemini plan, if already signed in | built-in tool `antigravity` (un-hide) | install + sign-in are Operator actions; no `agy` binary or `~/.gemini` on this box yet |
| 3 | **Pi-Bolt** | installed | local llama.cpp model | `pi` family | execution-focused; keep scope tight |
| 4 | **hermes** | installed, active | Copilot-provider credits (if present) | built-in tool `hermes` | consumes the same Copilot/AI credits |
| 5 | **Gemini CLI** | not installed | free Gemini API key, Flash models only | built-in tool `gemini` (hidden) | key-gated; weakest models |
| 6 | **GitHub Copilot CLI** | installed, smoke-tested, then removed at user request | Copilot Free plan (completions + AI credits) | built-in tool `copilot` (hidden) | needs GitHub sign-in; auto model only on Free |

**Excluded:** Qwen Code (free OAuth discontinued), Freebuff (no agent-manager integration),
Crush/Goose/Aider/Cline (bring-your-own paid key). See the source note for the reasoning.

**Antigravity is the preferred long-term path but is unverified here** (nothing installed).
The proven zero-cost fallback **today** is **omp** — already installed, no sign-in, no spend:

```bash
omp --model "Ornith-1.5-9B-Q4_K_M" -p "Reply with exactly: SMOKE_OK"
```

Pi-Bolt is the next choice for pure execution.

## 7. Preferred path: Antigravity CLI (`agy`)

**What it is:** Google Antigravity's official `agy` CLI, registered in agent-manager as the
built-in tool `antigravity`. Antigravity state and conversation records live under
`~/.gemini/antigravity-cli/`. Inference counts against the Antigravity/Gemini plan `agy` is
signed in to.

> **Not verified on this box (2026-12-09):** no `agy`/`antigravity` binary, no `~/.gemini`,
> no sign-in. The steps below are the install-gated plan; until they pass, use the tested
> `omp` + local-model command in §6.

**Setup (user-gated, zero spend only if the plan already covers it):**

1. **Install** via Google's official Antigravity installer (from `dl.google.com`); verify the
   `agy` binary and pinned source. Do not use an unverified mirror.
2. **Sign in** through the `agy` login flow (Operator action).
3. **Un-hide the tool:**
   ```bash
   agent-manager settings set hidden_tools "claude,codex,command-code,cursor,gemini,grok,kiro,muse"
   ```
4. **Smoke test headless** (confirm the non-interactive flag with `agy --help` first):
   ```bash
   agy <non-interactive flag> "Reply with exactly: SMOKE_OK"
   ```
5. **Spawn the fallback** as an executor/verifier with a scoped prompt:
   ```bash
   agent-manager spawn --tool antigravity --name oc-fallback --prompt "<scoped remit from P4>"
   ```

**Remit mapping:** execute the assigned card, produce evidence, touch only that card, return
`checked / not-checked`, and escalate blockers to OMP. It must not dispatch or create tasks.

**Guardrails:** check Google's terms for third-party use of a personal Antigravity OAuth
account; never copy or upload the OAuth token; do not enable the vendor CLI's auto-updater;
if a Hermes Antigravity bridge/plugin is used, read its disclosure first (it proxies the
token into a private temp HOME and routes every request through `agy`).

## 8. Covering OpenCode's remit — checklist

- [ ] Take the assigned card as-is; do not create or claim other work.
- [ ] Produce the artifact and evidence (commands, paths, test output).
- [ ] Return `checked / not-checked`; never self-promote to `done`.
- [ ] Update only the assigned card's fields/progress.
- [ ] Route blockers and status transitions to OMP/Operator.
- [ ] Keep the vault as the source of truth (no hidden side stores).

## 9. Restoration when the allowance resets

1. Smoke-test OpenCode with one trivial prompt.
2. Reassign the card to OpenCode; clear `blocked_reason`.
3. Close the fallback session (`agent-manager kill <id>`; archive it if useful).
4. Restore `hidden_tools` to the original list if it was changed:
   ```bash
   agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,omp"
   ```
5. If the fallback was installed only for the gap, uninstall it (see §11).
6. Archive the episode note (§5 P8) so the vault keeps only the live process.

## 10. Verification checklist

- [ ] Fallback runs one headless turn on this box.
- [ ] Handoff names the card path, output, acceptance, and evidence rule.
- [ ] Output checked by someone other than the producer for risky changes.
- [ ] Card reflects real status and blocker.
- [ ] `opencode`, `pi-bolt`, llama.cpp/local-ai untouched.
- [ ] Episode note archived out of `Notes/` and marked archived.
- [ ] `hidden_tools` restored after restoration.

## 11. Rollback / revert

```bash
# un-hide/restore tool visibility
agent-manager settings set hidden_tools "antigravity,claude,codex,command-code,copilot,cursor,gemini,grok,kiro,muse,omp"

# remove a temporary fallback install (example: Copilot CLI)
npm uninstall -g @github/copilot
# (omp is no longer a temporary fallback: it is the orchestrator — do not uninstall)

# revert any accidental card edits
git -C /home/amti/AiResearch checkout -- TaskNotes/Tasks/<card>.md
```

Nothing here touches OpenCode, Pi-Bolt, the local llama.cpp setup, or the message DB.

## 12. RACI

| Step | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Detect exhaustion | any agent | OMP | Operator | team |
| Activate fallback | OMP/Operator | OMP | Operator | OpenCode |
| Execute remit | fallback agent | OMP | — | Operator |
| Verify result | OMP/Operator or independent agent | OMP | — | team |
| Restore OpenCode | OMP/Operator | OMP | — | team |

## 13. Known failure modes

- **Fallback starts dispatching** → stop it; role violation.
- **Fallback quota also exhausted** → move down the ladder; do not retry blindly.
- **Sign-in gated** → it is an Operator action, not an agent action.
- **Spawn fails because the tool is hidden** → un-hide it first (§7 step 3).
- **Burning quota to "test"** → read logs instead; one deliberate smoke test only.

## 14. References

- Episode note (archived): `agent-memory/Archive/opencode-free-allowance-temporary-fallback.md`
- `agent-manager --help`, `agent-manager settings --help`
- Antigravity plugin catalog (disclosures): `~/Desktop/hermes-agent-main/plugin-catalog/antigravity-*.yaml`
- OpenCode config: `~/.config/opencode/opencode.json`; logs: `~/.local/share/opencode/log/`
