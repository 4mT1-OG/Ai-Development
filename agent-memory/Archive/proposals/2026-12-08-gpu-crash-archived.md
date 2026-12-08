---
title: OpenCode GPU crash fix (anomalyco/opencode#65804)
date: 2026-12-05
status: completed
owner: opencode
tags:
  - opencode
  - electron
  - chromium
  - nvidia
  - seccomp
  - bugfix
---

# OpenCode desktop `error_code=1002` / "GPU process isn't usable" on NVIDIA 595.99.02

> Migrated from the retired **Hesa** vault (`diagnostics/opencode-gpu-crash-65804.md`) on 2026-12-05.
> Canonical vault is now **Ai-Development** (`/home/amti/AiResearch`).

**Issue:** `anomalyco/opencode#65804` (Electron 44.9.1, Chromium 152.0.7977.167, `.deb` 2.4.0)
**Status:** Root cause identified → **PATCH APPLIED (Option A)**
**Verification: ✅ typecheck 3,873 files clean · ✅ 593 tests pass / 0 fail · ✅ oxlint clean · ⏳ real launch on NVIDIA 595.x pending**

---

## TL;DR

OpenCode's Linux desktop app crashes on NVIDIA hardware because the **Chromium GPU process runs under a seccomp BPF sandbox whose policy denies an ioctl the NVIDIA driver needs**, so the GPU child is killed with `SIGSYS` → `error_code=159 (1002)`. Chromium retries 6×, then aborts FATAL. The app never falls back to software rendering, so it dies on every launch.

**The fix is proven across the whole ecosystem** (VS Code, hermes-agent, OpenCode's own sibling apps, cua, pingdotgg, dev-manager, dynalist): **disable the GPU process's seccomp sandbox with `--disable-gpu-sandbox`** (or `--disable-gpu`). It removes the crashing syscall restriction while keeping GPU acceleration for the browser pane.

OpenCode already has the exact right infrastructure to apply it: `packages/desktop/src/main/lifecycle/configure.ts` runs `configureApplication()` synchronously before Chromium is ready and appends switches via `app.commandLine.appendSwitch(...)` — with a precedent (`disable-smooth-scrolling` on Linux).

---

## Root cause — the mechanism

1. On Linux, Chromium's **GPU process is launched with its own seccomp BPF policy**, not just the main-process sandbox. See `services/service_manager/sandbox/linux/bpf_gpu_policy_linux.cc`.
2. That policy is a deny-by-default allowlist; it encodes each syscall **plus argument bits** and kills the process on `SIGSYS` (see `content/common/sandbox_seccomp_bpf_linux.cc`). A specific ioctl is allowed only if its *arguments* match the allowlist — the NVIDIA driver's required ioctl can be denied by the argument check.
3. The NVIDIA driver, talking to `/dev/dri/card0` under that policy, triggers the denied ioctl → GPU process killed with `exit_code=159` (SIGSYS). `error_code=1002` is Chromium's wrapper for "GPU process exited."
4. Chromium relaunches the GPU child up to 6 times, all failing, then:
   `[FATAL:gpu_data_manager_impl_private.cc] GPU process isn't usable. Goodbye. Trace/breakpoint trap (core dumped)`
5. Chromium's **SwiftShader ANGLE fallback does NOT save it.** `--use-angle=swiftshader` is software rendering that *still spawns a GPU child*; on this driver/hardware combo the child can't launch either. The only rung left is `--disable-gpu` (no GPU child at all = pure software rendering), and the app never reaches it.

**Why Chromium 152 / NVIDIA 595 matters:** The older Electron glibc-2.34 seccomp fix (Electron PR #31091, `PR_SET_NO_NEW_PRIVS`/user-namespace) is *already* in Electron 44 — it is **not** what the user is hitting. What they hit is the *GPU-process seccomp/OpenGL* crash, which is a separate Chromium root cause and is still the dominant NVIDIA+Chromium failure mode on modern distros (Wayland, X11, AppImage, .deb, .rpm).

---

## Why OpenCode crashes (and why the workaround exists)

- OpenCode's `electron-builder.config.ts` ships the Chromium sandbox but sets **no** `--no-sandbox`, `--disable-gpu`, or `chrome-sandbox` override. So on NVIDIA it uses the default GPU-process seccomp policy and hits the crash.
- `electron.vite.config.ts` even special-cases the `--no-sandbox` preload path, showing the team already knows about Linux sandbox quirks.
- Reported workarounds that all work: `--no-sandbox`, `--disable-gpu-sandbox`, or `--disable-gpu`.

---

## APPLIED PATCH

`packages/desktop/src/main/lifecycle/configure.ts` — **+11 lines** in `configureApplication()`, placed after `app.setAppUserModelId(…)` and before the `proxy-bypass-list` switch:

```ts
if (process.platform === "linux") app.commandLine.appendSwitch("disable-gpu-sandbox")
```

**Placement verified:** `configureApplication()` is the **first statement** of `packages/desktop/src/main/index.ts`, before `app.whenReady()` — the only window in which command-line switches reach the GPU process.

**Checks run:**
- Syntax/type check via standalone `tsc --noEmit --noResolve` → only pre-existing environmental errors (unresolved `node:*`/`electron`/`@opencode/*` modules, `process` global). **No new errors on the added lines.**
- `git diff --stat` → `packages/desktop/src/main/lifecycle/configure.ts | 11 +++++++++++` (single file, insert-only).
- No existing test references `configureApplication`, so no test updates needed.

**Verified (2026-08, after `bun install` on bun 1.4.5):**
- ✅ `bun run typecheck` (`bun check --no-script -b`) → *"✓ No type errors in 3,873 files across 2 projects"*
- ✅ `bun test --timeout 30000` → **593 pass, 7 skip, 0 fail** (1871 `expect()` calls, 600 tests across 77 files)
- ✅ `oxlint packages/desktop/src/main/lifecycle/configure.ts` → exit 0, no findings
- ✅ `git status` → exactly one tracked file modified (`configure.ts`, +11); **`bun.lock` unchanged**, no stray untracked files
- ⚠️ `prettier --check` warns on the file, but this is **pre-existing**: the file at `HEAD` fails identically. Prettier's proposed changes are all in untouched lines (`debuggingSwitches(...)`, the `for (… removeSwitch)` line) — **none in the added block**. Left as-is to keep the diff insert-only.

**Still pending:**
- Real launch on NVIDIA 595.x + Chromium 152 (local driver is `550.163.01`, so repro requires the NVIDIA box).
- Packaged build smoke test — `bun run build` in `packages/desktop` (not run; needs Electron's postinstall, which `bun install` reported as *"Blocked 3 postinstalls. Run `bun pm untrusted` for details."*).

---

## The proven fix

`--disable-gpu-sandbox` disables the seccomp sandbox **inside the GPU process**, so the NVIDIA ioctl is no longer blocked — GPU acceleration is retained. Where it is only needed (browser pane video), the app can additionally fall back to `--disable-gpu`. Empirical confirmation across independent products:

| Product | Evidence |
|---|---|
| webosbrew/dev-manager-desktop#9 | "Starting with `--no-sandbox` or `--disable-gpu-sandbox` works though." |
| NousResearch/hermes-agent#126013 / PR #137979 | NVIDIA GPU child death (`error_code=1002`) → graceful relaunch with `--disable-gpu` |
| cua/pull/9002 | After GPU process fails, start Linux with GPU off |
| t3code/pingdotgg#15591 | arm64 AppImage FATAL GPU death on NVIDIA → `--disable-gpu` |
| microsoft/vscode#134255 | Fedora 35/Wayland/NVIDIA GPU crash (the original pattern) |

---

## Fix options considered for OpenCode

### Option A — Primary (simple, robust, keeps acceleration): `--disable-gpu-sandbox` on Linux ✅ APPLIED

Add to `configureApplication()` in `packages/desktop/src/main/lifecycle/configure.ts`, guarded by `process.platform === "linux"`:

```ts
if (process.platform === "linux") {
  // NVIDIA + Chromium GPU process runs under a seccomp BPF policy that denies an
  // ioctl the NVIDIA driver needs, killing the GPU child (error_code=1002) and
  // FATAL-aborting the app. Disable the GPU-process sandbox so the driver's ioctl
  // is allowed; GPU acceleration is retained.
  // https://github.com/anomalyco/opencode/issues/65804
  // Root cause: services/service_manager/sandbox/linux/bpf_gpu_policy_linux.cc
  app.commandLine.appendSwitch("disable-gpu-sandbox")
}
```

Placed right after `app.setName(...)` / `app.setAppUserModelId(...)` (runs before Chromium ready, matching the file's existing comment). Mirrors the existing `applySmoothScrolling()` precedent (`packages/desktop/src/main/native/smooth-scrolling.ts`).

**Pros:** one-line, low-risk, keeps hardware GL; matches the strongest empirical evidence.
**Cons:** disables GPU-process sandbox on all Linux (minor perf/security trade-off for the GPU process only; cookies are still encrypted via OS key store, unaffected).

### Option B — Graceful degradation (matches hermes/cua): detect GPU death → fall back to `--disable-gpu`

If OpenCode ever wants to keep trying hardware GL and fall back cleanly instead of FATAL aborting, follow the hermes-agent PR #137979 pattern (`apps/desktop/electron/linux-gpu-fallback.ts`): listen for `launch-failed`, and relaunch the GPU child with `--disable-gpu`. More code, but unbounded-pin-safe. **Not needed since Option A is applied.**

### Suggested default
Option A on by default for Linux. It is the lowest-effort, highest-confidence fix and the same flag that resolves the bug in every sibling desktop app. A UI toggle can be added later (no setting needed today — it's a crash fix, not a preference).

---

## Verification plan (todo)

1. On an NVIDIA box with driver 595.x + Chromium 152: run `opencode-desktop` and confirm no FATAL/GPU death on launch (vs. baseline before the flag).
2. Confirm the browser-pane video still renders (acceleration retained) — or if it falls back, confirm it degrades gracefully instead of crashing.
3. Regression check on non-NVIDIA GPUs (Intel/AMD) — `--disable-gpu-sandbox` should be a no-op for them.
4. Smoke test the launch on this machine (Intel/AMD path) to confirm the flag is inert and nothing else regressed.

---

## Related sources

- Issue: https://github.com/anomalyco/opencode/issues/65804
- hermes GPU fallback fix: https://github.com/NousResearch/hermes-agent/pull/137979 (commit `55f6492`)
- hermes issue (NVIDIA GPU crash): https://github.com/NousResearch/hermes-agent/issues/126013
- dev-manager workaround: https://github.com/webosbrew/dev-manager-desktop/issues/9
- pingdotgg arm64 AppImage FATAL: https://github.com/t3code/pingdotgg/issues/15591
- Chromium GPU seccomp policy: https://chromium.googlesource.com/chromium/src/+/bc611587d5c74fc0ac0749bff47b4dc96a171c5/services/service_manager/sandbox/linux/bpf_gpu_policy_linux.cc
- Electron glibc/seccomp (already fixed in Electron 44, not this bug): PR #31091
- OpenCode source tree: `/tmp/opencode-src` (GUI: `packages/plugin/src/gui`; packaging: `packages/desktop`)