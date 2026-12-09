---
title: Feature request draft — add Freebuff as a built-in agent-manager tool
date: 2026-12-09
status: draft
owner: operator
target: agent-manager (upstream)
filing_command: agent-manager feature "<title>" --body "<text>"
related: agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md
---

# Draft: `freebuff` as a built-in agent-manager tool

**Status:** draft, NOT filed. Filing posts publicly to agent-manager's GitHub repo via `gh`;
that is the Operator's call. Preview first with `agent-manager feature "<title>" --body "<text>"`
(no `--confirm`), then file with `--confirm <preview-id>`.

## Title

```
Add Freebuff to the built-in tool list (drive it as a TUI in its pane, like claude/opencode)
```

## Body

```markdown
### What

`agent-manager` 0.50.0 accepts a fixed set of CLIs:

    claude, opencode, codex, grok, gemini, pi, antigravity, command-code,
    copilot, cursor, hermes, kiro, muse, omp

`spawn --tool <other>` fails with `tool "<name>" is not configured`, and there is no
setting, catalog or hook that registers another one (`settings list` is all enum-bounded;
`hooks` events are lifecycle-only).

Please add **`freebuff`** (https://freebuff.com, MIT npm package `freebuff`, free and
ad-funded) to that list.

### Why it fits this tool's model

Freebuff is an interactive terminal agent, so it needs exactly what agent-manager already
gives claude/opencode/agy: a pane, `send` to type a prompt, `read` for the screen,
`wait` for it to come to rest. No new transport is required — there is no `--acp` and no
headless mode to integrate against, and none is being asked for here.

### What is verified about the CLI (freebuff 0.2.38, Linux x64, 2026-12-09)

- Flags are only `login | doctor`, `--continue [id]`, `--cwd <dir>`, `--trust-agents`, `-v`.
- `--acp`, `--print`, `--headless`, `--json` → `error: unknown option '<flag>'`.
- The shipped binary contains no `session/prompt`, `session/new` or `agent-client-protocol`
  strings; there is no local server mode.
- PR CodebuffAI/freebuff#1611 (`--acp` over stdio) is open/stale; #1789 was closed by the
  maintainers as a product-direction decision; #1799 is the open design discussion; #947
  tracks headless mode. `npm view freebuff version` → 0.2.38, no ACP in any release.

### What a tool entry would need to tolerate

A TUI-only CLI differs from the others in three ways; the tool entry should assume them
rather than paper over them:

1. **No structured completion event.** Completion has to be inferred from the screen
   returning to rest (`wait --until idle` behaviour), not from JSON.
2. **Chrome in the transcript.** The pane renders ads and a model picker, so `read --json`
   output is not a clean answer.
3. **First-run prompts.** A fresh install can ask to log in or pick a model before it
   accepts a prompt; `--trust-agents` already exists for the repository-trust prompt.

### Compliance note (important, and why this is the *only* path we are asking for)

Free mode is allowlisted to the official CLI, Desktop and web app. Third-party clients are
refused with `third_party_client_warning` **and a strike against the user's account**, and
self-built binaries are refused too (CodebuffAI/freebuff#1672). Existing community ACP
bridges therefore put users at ban risk.

A pane running the **official signed binary** keeps the original admission path, device
signing and metadata intact — that is exactly why a first-class tool entry is preferable
to any adapter, and why we are not asking for ACP here.

### If freebuff ships `--acp` later

That becomes a better transport for the same tool entry (structured events, no chrome).
#1799 is the place that decision happens; nothing in this request pre-empts it.

### Alternatives considered

- **Custom tool registration in settings** (e.g. `extra_tools`) — also acceptable; a generic
  `{name, command, args}` entry would cover freebuff and future CLIs. Slightly larger change,
  but it removes the need for one release per new agent.
- **ACP adapter driven externally** — rejected: backend refusal + strike risk.
- **Patching the installed wrapper/binary** — rejected: replaced by the update service, and a
  surviving patched build is refused by free mode.
```

## Operator checklist before filing

- [ ] Read the body; adjust tone/claims to taste.
- [ ] `agent-manager feature "<title>" --body "<text>"` → check the preview, keep the preview id.
- [ ] Re-run with `--confirm <preview-id>` to actually post (needs `gh` logged in, or it prints a prefilled form URL).
- [ ] Record the resulting issue URL in the report: `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md` §5 option B.
