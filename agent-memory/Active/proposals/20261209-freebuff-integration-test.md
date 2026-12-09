---
id: 20261209-freebuff-integration-test
title: Freebuff Integration Test - Busy→Idle Round Trip Verification
status: proposition
priority: high
projects: ["[[Freebuff-Integration-Test]]"]
assignees: ["Pi-Bolt"]
next_agent: "Pi"
tags: ["task", "freebuff", "integration-test", "verification"]
dateCreated: "2026-12-09T07:30:00Z"
dateModified: "2026-12-09T07:30:00Z"
---

# Freebuff Integration Test - Busy→Idle Round Trip Verification

## Objective

Complete the final unverified anchor in the Freebuff integration: **busy → idle transition** during a real turn. Three anchors verified (idle, busy, blocked); this is the last gap preventing completion detection for automated workflows.

## Context

Freebuff v0.2.38 (current) has **no `--acp` flag**, TUI-only. Four-gate analysis confirms:
- Gate 1: agent-manager closed tool registry (upstream change needed)
- Gate 2: No headless interface (verified — no `--acp`, `--headless`, `-p`)
- Gate 3: Single-session lease (verified — one Freebuff instance total, blocked at +0s)
- Gate 4: Update service wipes patches (permanent)

Three of four state anchors verified:
| Anchor | Exit | Status |
|--------|------|--------|
| idle (startup) | 0 | ✅ Verified |
| busy (working) | 1 | ✅ Verified |
| blocked (one-session gate) | 2 | ✅ Verified, deterministic +0s |
| **busy → idle** | — | ❌ **Never observed** |

## The Blocker

Current session (`freebuff-main` tmux) holds the **single-session lease**. Freebuff free mode permits **one instance across CLI + Desktop**. Any second instance hits the "take over" gate at +0s and never becomes idle while the lease holder lives.

**Cannot run the test from inside this session** — the condition "no Freebuff session alive" equals "this process has exited."

## Test Harness Ready

Created and validated:
- `local/freebuff-pane-probe.sh` — state probe with duration tracking (exit 0=idle, 1=busy, 2=blocked, 3=unknown, 4=error)
- `local/freebuff-anchor-test.sh` — full round-trip harness (starts private session, waits for idle, sends prompt, polls for busy→idle, captures transitions)
- Synthetic validation passed (duration accumulation, reset on state change, hang guard with `--max-turn`)

Evidence directory: `local/fb-anchor-test/` (transitions.log + numbered captures)

## Subtasks

| id | title | assignees | next_agent | depends_on | criteria |
|----|-------|-----------|------------|------------|----------|
| sub-001 | Terminate freebuff-main lease | Operator | Pi | [] | `tmux kill-session -t freebuff-main` executed; `pgrep freebuff` returns empty |
| sub-002 | Execute anchor test | Pi | OMP | [sub-001] | `./local/freebuff-anchor-test.sh --prompt "Reply with exactly: SMOKE_OK"` exits 0 |
| sub-003 | Verify evidence | OMP | Operator | [sub-002] | `local/fb-anchor-test/transitions.log` shows idle → busy → idle with timestamps; captures exist |
| sub-004 | Update integration report | OMP | Operator | [sub-003] | `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md` §5.1 updated with round-trip evidence |
| sub-005 | File agent-manager feature request | Operator | — | [sub-004] | GitHub issue on wainmann/agent-manager for built-in `freebuff` tool (Option B) |

## Acceptance Criteria

1. **Lease released**: No Freebuff processes running (`pgrep freebuff` empty)
2. **Test executes**: `freebuff-anchor-test.sh` runs to completion (exit 0)
3. **Transitions observed**: Log shows `idle → busy → idle` with timestamps
4. **Duration tracked**: Probe reports `duration_s` growing during busy, resetting on idle
5. **Report updated**: Integration report §5.1 includes round-trip evidence
6. **Feature request filed**: GitHub issue for agent-manager `freebuff` tool (Option B path)

## Evidence Required

- `local/fb-anchor-test/transitions.log` — full transition log with timestamps
- `local/fb-anchor-test/XXX-*.txt` — pane captures for each state
- Updated `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md`
- GitHub issue URL for agent-manager freebuff tool request

## Risk & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Test exits 1 (busy but never idle) | Low | High | Indicates idle anchor unreliable; fallback to file-based evidence |
| Test exits 2 (blocked) | None (lease released) | — | Verify `pgrep freebuff` empty before run |
| Test exits 3 (startup idle fail) | Low | Medium | Check `freebuff doctor` for AVX/login issues |
| Allowance hour consumed | Certain | Low | One prompt, well under limit |

## Resources

- Test scripts: `local/freebuff-pane-probe.sh`, `local/freebuff-anchor-test.sh`
- Evidence dir: `local/fb-anchor-test/`
- Integration report: `agent-memory/Reports/2026-12-09-freebuff-agent-manager-integration.md`
- Probe docs: `--json` (state, since, duration_s), `--duration` (human "busy 42s"), `--debug`

## Next Agent Actions

**Pi** (this card): Research complete. Plan ready. Awaits Operator to release lease (sub-001).

**Operator**: Execute `tmux kill-session -t freebuff-main` then trigger Pi for sub-002.

**OMP**: Validate evidence (sub-003), update report (sub-004).

**Operator**: File GitHub issue (sub-005).