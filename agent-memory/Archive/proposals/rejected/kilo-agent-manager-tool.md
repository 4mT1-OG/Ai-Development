---
title: Draft: add Kilo Code (`kilo`) as a built-in agent-manager tool
date: 2026-12-10
status: draft
owner: operator
target: agent-manager (upstream)
filing_command: agent-manager feature "<title>" --body "<text>"
related: agent-memory/Archive/proposals/rejected/2026-12-09-freebuff-tool-for-agent-manager.md
---

# Draft: `kilo` as a built-in agent-manager tool

**Status:** draft, NOT filed. Filing posts publicly to agent-manager's GitHub repo via `gh`; that is the Operator's call. Preview first with `agent-manager feature "<title>" --body "<text>"` (no `--confirm`), then file with `--confirm <preview-id>`.

Preview id (preview only, nothing posted): `bff736d4a6247a56e6dc3397114d611e4b9b451a438f1cffdf86238a37b4a516`

## Title

```
Add Kilo Code (`kilo`) to the built-in tool list (drive it as a TUI in its pane, like claude/opencode)
```

## Body

```markdown
### What

`agent-manager` 0.50.0 accepts a fixed set of CLIs:

    claude, opencode, codex, grok, gemini, pi, antigravity, command-code,
    copilot, cursor, hermes, kiro, muse, omp

`spawn --tool kilo` fails with `tool "kilo" is not configured; configured tools are claude, opencode, codex, grok, gemini, pi, antigravity, command-code, copilot, cursor, hermes, kiro, muse, omp`. There is no setting, catalog or hook that registers another one.

Please add **`kilo`** (npm `@kilocode/cli`, https://github.com/Kilo-Org/kilocode, MIT) to that list.

### Why it fits this tool's model

Kilo is an interactive terminal agent: `kilo [project]` starts the kilo TUI (the default action), so it needs exactly what agent-manager already gives claude/opencode: a pane, `send` to type a prompt, `read` for the screen, `wait` for it to come to rest. No new transport is required.

Unlike Freebuff (see the rejected draft `agent-memory/Archive/proposals/rejected/2026-12-09-freebuff-tool-for-agent-manager.md`), kilo is not TUI-only: it also has `kilo run [message..]` (with `--format json` for raw JSON events), `kilo serve` (headless server) and `kilo acp` (ACP server). Those are separate transport options; the pane model remains the primary integration.

### Verified facts about the CLI (kilo 7.8.40, Linux x64, 2026-12-10)

- Binary: `/home/amti/.local/bin/kilo` (symlink to `../lib/node_modules/@kilocode/cli/bin/kilo`); alias `kilocode`.
- npm package: `@kilocode/cli`, version 7.8.40; repo `https://github.com/Kilo-Org/kilocode`; license MIT.
- Default action: `kilo [project]` starts the kilo TUI.
- Subcommands: `acp` (start ACP server), `run [message..]` (run with a message; `--format json` emits raw JSON events), `serve` (headless server), `models`, `auth`, `mcp`, `plugin`, `db`, etc.
- Models are served via the kilo gateway (`kilo models` lists them; `.hermes` registers a `kilocode` model provider with base URL `https://api.kilo.ai/api/gateway`).

### What a tool entry would need to tolerate

1. **First-run prompts** (auth/model selection) — unverified; kilo has `kilo auth` for credentials.
2. **Model routing** — models come from the kilo gateway; a tool entry would need a default model selection.

### Alternatives considered

- **ACP adapter driven externally** — kilo has `kilo acp`; an external ACP client would be needed (none installed on this box).
- **`ask-kilo` wrapper** (like `ask-pi`/`ask-opencode`) for `kilo run` — local ad-hoc, no registration.
- **Message-board identity only** — skipped per user instruction ("forget free buff").
```
