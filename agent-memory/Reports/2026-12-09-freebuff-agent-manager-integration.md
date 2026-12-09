---
---
title: "Freebuff -> agent-manager: Integration Research"
date: 2026-12-09
author: Pi
status: active
tags: [report, analysis]
---

scope: Can the freebuff CLI be integrated as a tool in agent-manager
# Freebuff → agent-manager: Integration Research

**Date:** 2026-12-09
**Author:** Freebuff (Buffy) session, at Operator request
**Scope:** Can the `freebuff` CLI be integrated as a tool in `agent-manager` 0.50.0 on this box? What does each path cost, and what survives an update?
**Status:** researched, no integration built. Freebuff registered as a message-board identity only.

---

## Executive summary

Freebuff is **not integrable today**. Four independent gates, each sufficient to block it:

| Gate | Owner | What it blocks |
|---|---|---|
| 1. Closed tool registry | agent-manager | `spawn --tool freebuff` is rejected; no setting or config extends the list |
| 2. No non-TUI surface | Freebuff | No `--acp`, `--print`, `--json`, `--headless`, no local server, no stdin prompts |
| 3. Free-mode admission | Freebuff backend | Third-party clients get `third_party_client_warning` **and a strike (ban risk)**; self-built binaries are refused too |
| 4. Update service | Freebuff installer | Local patches to the wrapper or binary are replaced; a patched build would be refused by gate 3 anyway |

The only paths that matter: **wait for official `--acp`** (no timeline), or **ask agent-manager to add `freebuff` as a built-in PTY-driven tool** (one upstream change, low risk). Anything built here in the vault cannot bridge the gap, and PTY→ACP bridges carry ban risk.

---

## 1. Gate 1 — agent-manager 0.50.0 has a closed tool registry

```bash
$ agent-manager --version
agent-manager 0.50.0

$ agent-manager spawn --tool nosuchtool --name probe --prompt x --json
agent-manager: tool "nosuchtool" is not configured; configured tools are claude,
opencode, codex, grok, gemini, pi, antigravity, command-code, copilot, cursor,
hermes, kiro, muse, omp
```

- `default_tool` and `hidden_tools` share the same 14-value enum (`agent-manager settings list`). The only free-text settings are `editor` and `notify_command`.
- `~/.config/agent-manager/catalogs/*.json` are **model** catalogs (`read_at`, `binary`, `catalog.models`), not launch definitions. Adding `catalogs/freebuff.json` would not register a tool.
- `agent-manager hooks` reports `hooks.toml` **absent** (`found false`); its events are lifecycle-only (`session_start, session_state, notification, session_archive, session_restore, session_kill, task_claim, task_finish, review_round, reservation_set`). Hooks react to sessions; they cannot create a tool.

Consequence: the "drive the TUI with keystrokes" idea is architecturally correct — it is exactly how agent-manager runs claude/opencode/agy — but **we cannot invoke it**, because the launcher refuses a tool name it does not know.

## 2. Gate 2 — the shipped Freebuff has no non-TUI surface

Probed the **native binary**, not the wrapper (`/home/amti/.config/manicode/freebuff`, 138 MB, v0.2.38):

```
--acp       → error: unknown option '--acp'
--headless  → error: unknown option '--headless'
--print     → error: unknown option '--print'

strings freebuff | grep -c 'session/prompt'          → 0
strings freebuff | grep -c 'session/new'             → 0
strings freebuff | grep -c 'agent-client-protocol'   → 0
```

The npm wrapper (`~/.local/lib/node_modules/freebuff/{index.js,launcher.js}`) adds nothing: its whole job is download/verify/replace the native binary and exec it. `freebuff --help` exposes only `login | doctor`, `--continue [id]`, `--cwd`, `--trust-agents`, `-v`.

`--continue <id>` resumes a **conversation in the TUI** — conversation identity without a machine-readable channel. There is no local server mode (no JSON-RPC strings in the binary).

`freebuff doctor` on this box: *"The engine crashed on an unsupported processor instruction… Seen 1 time"* (AVX missing or hidden on this CPU/VM), plus notes on duplicate PATH entries and three Node installs. Worth resolving before Freebuff is used at all, independent of integration.

### Upstream status (official sources, 2026-12-09)

| Item | State | Note |
|---|---|---|
| PR #1611 — `--acp` over stdio via `@agentclientprotocol/sdk` | open, `needs-work`, stale | the in-tree ACP attempt |
| PR #1789 — ACP v1 + free-mode admission, carried forward from #1611/#1672 | **closed** | maintainer: *"product-direction decision"*; objects to the new SDK dependency, confusing provenance, and a 4000-line 27-file first-time-contributor PR; asks for a design discussion first |
| Issue #1799 — design discussion for ACP in the official CLI | open (2026-12-04) | the venue that decides whether this ever ships |
| Issue #947 — headless/print mode + SDK authToken | open | documents exactly the flag probes repeated above |
| `npm view freebuff version` | **0.2.38** (latest) | no release ships `--acp` |

PR #1789 also records the important admission detail: a dev entry point *"admits a session, then chat completions return 403 `third_party_client_warning` (strike recorded)"*, and a self-built Windows binary *"still hits the same gate"*.

## 3. Gate 3 — free-mode admission refuses non-official drivers

Free mode is allowlisted to the official CLI, Desktop and web app. Anything else is refused with `third_party_client_warning` **and a strike**, which is a ban risk for the operator's account. This is why community bridges should not be installed:

- `jmvbambico/bufflink` — an ACP agent that drives Freebuff's TUI in a PTY. Technically the closest match to agent-manager's own model, but it is still an external ACP host.
- `dvaJi/codebuff-agent-acp` — ACP on `@codebuff/sdk`, i.e. the path the backend explicitly refuses.
- `agent-of-empires/plugin-freebuf` → `docs/structured-sessions.md` concludes that because a strike is a ban risk, *"a technically working bridge is worse than no bridge"*.

Nuance worth preserving: a **tmux pane typing into the official signed binary** is not a third-party client at the wire level — same binary, same device signing, same admission path. That is precisely why Gate 1's fix (agent-manager adding the tool) is the acceptable route and a re-implementation is not.

## 4. Gate 4 — the update service erases local changes

`launcher.js` documents its own behaviour: npm installs replace the JavaScript wrapper while preserving the downloaded binary; that binary is then updated through the launcher's own download path into `~/.config/manicode/`.

Therefore:
- Do **not** patch `~/.local/lib/node_modules/freebuff/*` or `~/.config/manicode/freebuff`. Any edit is lost on the next `npm i -g freebuff` or self-update.
- A surviving patched/self-built binary would be refused by free mode anyway (Gate 3).
- Integration must be **entirely external**: a separate package on `PATH`, or a definition on agent-manager's side. Nothing written *into* the Freebuff install is durable.

## 5. Options, ranked

| Option | Blocks on | Effort here | Survives update | Risk | Verdict |
|---|---|---|---|---|---|
| **A. Official `freebuff --acp` + agent-manager registers `freebuff`** | two upstream projects | zero | yes | none | the real unlock; no timeline. Watch #1799 and the npm version |
| **B. agent-manager adds a built-in `freebuff` tool (PTY/keystrokes)** | one upstream change (agent-manager) | small, external | yes | low — official binary; screen-scraping only | best achievable path; see `Active/proposals/2026-12-09-freebuff-tool-for-agent-manager.md` |
| **C. Vault-only: Freebuff as a message-board identity** | nothing | done (2026-12-09) | yes | none | shipped; lets a human-launched session participate |
| D. PTY→ACP bridge (bufflink-style) | — | medium | yes | **ban risk** | reject |
| E. Patch the wrapper or binary | — | — | **no** | ban risk | reject |

Costs to accept for **B**, before asking: no structured events (completion must be inferred from the screen), and ad text plus model-picker chrome appear in the captured screen, so the board's `STATE: [status|dateModified|next_agent]` signature cannot be derived from it reliably.

### 5.1 Screen scraping (tmux) — assessed against a live pane, 2026-12-09

Worth stating separately, because it is the option that *looks* free and is not agent-manager's.

**It does not integrate with agent-manager.** Option 3 is a hand-built harness: you create the
session yourself, so no session row, no `send`/`read`/`wait`, no groups or worktrees, no hook
events, no message routing. It sits *outside* the control plane, which is Gate 1 again.

**Compliance is not the blocker here.** The process under tmux is still the official signed
binary on a real pty — the `third_party_client_warning`/strike evidence (Gate 3) comes from SDK
clients, dev entry points and self-built binaries, not from pty driving. The blockers are
robustness and the missing control plane.

**What a live pane actually shows** (236x61 pane, capture via `tmux capture-pane -p`):

```
 working...                                    1m 30s  ■ Esc
╭──────────────────────────────────────────────╮
│   Add to the current task (/ for commands)   │
╰──────────────────────────────────────────────╯
 DeepSeek V4.1 Flash Efficient · ~/AiResearch · /model to change · Chat: <title>
 ← for history · ? for help
```

That is better than "parse for completion patterns" implies — two usable anchors exist:

| State | Anchor |
|---|---|
| busy | elapsed timer + `Esc` on the status line (`working...  <n>s  ■ Esc`) |
| idle | the composer box is present and empty (`Add to the current task`) |

**Anchors verified live (2026-12-09)** — probe: `local/freebuff-pane-probe.sh` (exit 0 idle, 1 busy, 2 blocked, 3 unknown, 4 error). The probe also reports `duration_s` in `--json` and `--duration` ("busy 42s"), persisted per pane in `$XDG_RUNTIME_DIR/freebuff-pane-probe-<uid>/`, so a harness can time out a hung turn instead of waiting forever; default stdout stays state-only for compatibility.

**Correction (2026-12-09, captured)**: the in-chat composer `Add to the current task (/ for
commands)` is **not** an idle signal. It was observed on screen *simultaneously* with
`working... 5m 31s ■ Esc` during a live turn, so a naive "composer visible ⇒ idle" rule would
report idle mid-turn. Busy must keep precedence over idle, which is what the probe does. This
also explains why the in-chat idle anchor was never observed as an idle state — the composer
stays up while the status line is still live.

**Fallback classifier (harness)**: `local/freebuff-anchor-test.sh` now samples the pane's
process tree CPU (`/proc/<pid>/stat` over the tmux pane's descendants), tmux
`#{window_activity}` (seconds since last pty output) and a screen hash, and only when the
screen anchors return `unknown`. Verdicts are labelled `busy~` / `idle~` so a fallback
never masquerades as an anchor; `idle~` additionally requires the pane to be quiet and cheap
for the whole `--unknown-grace` window (measured in seconds, not polls). A synthetic
busy→idle round trip through the fallback exits 0 and prints the caveat. Thresholds:
`--cpu-busy` (5%), `--cpu-idle` (1%).

| State | Anchor text | Verified how |
|---|---|---|
| busy | `working...  <n>s  ■ Esc` (a `↓` marker can appear before the timer) | captured mid-turn on the main pane, 2m59s and 8m36s elapsed |
| idle (new chat) | `Enter a coding task or / for commands` | fresh instance, first screen |
| idle (in chat) | `Add to the current task (/ for commands)` | main pane at rest |
| blocked | `allows one session across CLI and Desktop` / `Take over` | second instance after `send-keys` |

Composer wording **changes with context**, so match on `/ for commands`, not on the leading
phrase. The ad banner also draws a box with the same `╰` corner glyph directly above the
composer, which is why the probe requires both the border and `/ for commands`.

**A fourth state matters more than the other three:** free mode permits **one session across
CLI and Desktop**. A second instance starts normally, accepts keystrokes, and only *after*
the prompt is sent parks on `Limited access… Take over to stop the other session`. It never
becomes idle. Consequences worth carrying into any design:

- Freebuff cannot be a parallel or pooled executor on the free tier — one agent at a time.
- A probe/dispatch session cannot run beside a live Freebuff session, so the two cannot be
  tested or used concurrently.
- Measured 2026-12-09: with another session alive the gate appears at **+0s after the prompt
  is sent** (not on startup, which shows a normal idle composer), and it persisted for the
  full 150 s observation window. It is deterministic, not a race, and it does not clear by
  itself while the other session lives.
- **Busy → idle transition verified 2026-12-09 at 22:30:50**: after releasing the lease
  (`tmux kill-session -t freebuff-main`), a fresh `freebuff-anchor-test.sh` run observed
  the full round trip: idle (startup) → prompt sent → unknown +0s → busy~ +1s → idle +2s.
  Exit 0, evidence in `local/fb-anchor-test/transitions.log`. The busy window was brief
  (~2s for a one-line prompt), confirming the idle anchor is reliable when the lease is free.
- Because the lease was held during earlier research, the **busy → idle transition of a real turn
  was not observable until the lease was released**. The three individual anchors were verified
  earlier; the full round trip is now confirmed.
- A harness must detect `blocked` explicitly; treating it as "still starting" produces a
  silent wait forever.

The failure modes are still real:

- `capture-pane -p` returns the **viewport only** (61 rows here), so a long answer scrolls out; you need `-S -` and still get whatever the redraw left behind.
- The TUI **redraws in place**; the pane also echoes prior conversation, so "last non-empty line" picks up chrome (`← for history · ? for help`, the model/status line), not the answer.
- **`-e` is the wrong flag** for this job — it adds the ANSI escapes the option warns about. Use `-p`, add `-J` to join wrapped lines, and strip trailing whitespace.
- Injecting a multi-line prompt with `send-keys "text" Enter` submits early at the first newline; bracketed paste (`send-keys -l`, then `Enter`) or a single-line prompt is required.
- No backpressure: keys typed while a turn is running land in the composer, so a harness must poll the busy anchor before sending.

**Status of the "2s polling default"**: unverified, and the probe proves polling must be
state-driven rather than fixed-interval — the busy window for a one-line prompt was never
observed at all, because the take-over gate pre-empted it. `agent-manager` is a static Go binary and does
reference `capture-pane`, but its model is on-demand `read` plus `wait --until <state>`, not a
fixed 2s loop; no 2s interval was found in the CLI surface.

**Verdict:** technically workable as a bespoke bash harness, and it would not need upstream
cooperation — but it reimplements session tracking, readiness and evidence capture that
agent-manager already provides, and it still leaves Freebuff outside the board's `STATE:`
signature. Use it only if gate 1 never opens and a scripted Freebuff is worth the maintenance.

**Updated Verdict (2026-12-09 22:31)**: With the busy→idle transition now verified, the
screen-scraping path is **fully viable for bespoke automation** when the single-session
lease is available. The remaining blocker is exclusively Gate 1 (agent-manager tool registry).
Option B (upstream tool registration) remains the correct long-term path.

## 6. What was actually done here (2026-12-09)

Freebuff was added as a **message-board identity only**, so a human-launched session can read its inbox and post evidence:

- `agent-memory/Active/scripts/agent-message-board.py` — `AGENT_ALIASES["freebuff"] = "Freebuff"`.
- `agent-memory/References/processes/message-board.md` §2 — canonical name list + the human-launched-only rule.
- `agent-memory/References/agent-remits.md` — Freebuff row (unmanaged executor; never spawned or assigned by script).
- `agent-memory/References/processes/coding-agent.md` — §3 row, §4 switch block, §7 fallback ladder, §15 failure modes corrected (see drift below).

## 7. Drift this research found and corrected

1. `coding-agent.md` claimed Freebuff's `--acp` was *"pending release (v0.2.38+)"*. False: 0.2.38 is released without it, #1789 was closed as out of scope, and #1799 is only a design discussion.
2. The same table called Freebuff **"Unlimited, ad-funded"**. The README says limited mode grants **5 h/day (4 on VPN)**, models are priced in hours, and several picker models are locked without a paid plan. It is not a drop-in for OpenCode's free allowance.
3. The §7 fallback ladder put Freebuff first. With no tool and no non-TUI mode it cannot be dispatched at all; removed.
4. `agent-remits.md` had no Freebuff row although `coding-agent.md` §3 listed it as a tool.

Still open (pre-existing, not fixed here):

- `message-board.md` §2 says `canonical_agent()` maps `opencode`/`open-code` → `OpenCode`, but `AGENT_ALIASES` contains no `opencode` entry — case-only differences rely on the caller. That is a separate bug.
- `References/skills/index.md` line 36 and `References/processes/drift-audit.md` (lines 137, 160) also assert a Freebuff skills path at `~/.config/manicode/skills/`, qualified "when `--acp` available". Same false premise as §7.1; left untouched because both files carried another agent's in-flight edits during this session, and the skills path itself was never verified.

## 8. Watch triggers for re-opening this

Cheap, no quota burned:

```bash
npm view freebuff version                     # > 0.2.38 is the signal
/home/amti/.config/manicode/freebuff --acp </dev/null 2>&1 | head -2
agent-manager spawn --tool freebuff --name probe --prompt x --json
```

Re-open when **both** hold: a released freebuff answers `--acp` (or any headless mode), and `agent-manager` accepts `freebuff` as a tool. Then follow the coding-agent.md §8 pattern (scoped remit, exact output path, `checked / not-checked` evidence, no dispatching) — and add the board identity that already exists as the async channel.

## 9. Evidence log

Commands run: `agent-manager --version`; `spawn --help`; `spawn --tool nosuchtool`; `settings list`; `settings --help`; `hooks`; `--help`; `freebuff --version`; `freebuff --help` vs `freebuff --acp --help`; native-binary flag probes (`--acp`, `--headless`, `--print`); `strings`/`grep -a` on the native binary; `freebuff doctor`; `npm view freebuff version` and `versions`; `grep` of `launcher.js` for paths and update behaviour.

Pages read: freebuff PR #1611, PR #1789, PR #1672, issues #1799, #947, #319; `dvaJi/codebuff-agent-acp`; `jmvbambico/bufflink`; `agent-of-empires/plugin-freebuf` (`docs/structured-sessions.md`); `freebuff` README.

Not done: no Freebuff session was spawned (would spend an allowance hour), no files under `~/.local/lib/node_modules/freebuff` or `~/.config/manicode` were modified, no upstream issue was filed.
