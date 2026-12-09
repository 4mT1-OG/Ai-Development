---
title: Drift Audit Process
date: 2026-12-09
status: active
owner: omp
version: 2.1
supersedes: Drift Audit Checklist v1 (archived 2026-12-09)
---

# Drift Audit Process

Detect and record divergence between **what the configs claim** and **what exists on disk / runs on the system**. Drift here means stale paths, broken symlinks, missing skill files, inactive services, unregistered skills, tracked runtime data, or legacy-vault writes.

Run it read-only. Fix only after recording evidence.

## Canonical topology (verified 2026-12-09)

```bash
VAULT=/home/amti/AiResearch
```

| Component | Canonical value |
|---|---|
| Active vault | `$VAULT` (git work tree) |
| Legacy vault | `/home/amti/Hesa` (retired; no new agent state) |
| Memory | Obsidian vault notes: `agent-memory/MEMORY.md`, `agent-memory/USER.md` |
| References | `$VAULT/agent-memory/References` |
| Proposals | `$VAULT/agent-memory/Active/proposals` |
| Reports | `$VAULT/agent-memory/Archive/reports` |
| Task board | `$VAULT/TaskNotes/Tasks` |
| Message board | `$VAULT/TaskNotes/Messages/messages.db` |
| Pi config | `~/.pi/agent/settings.json` (`extensions`, `packages`) |
| Pi-Bolt config | `~/.pi-bolt/agent/settings.json` (`skills[]` -> `References/skills/pi-bolt`) |
| OpenCode config | `~/.config/opencode/` (`cli.json`, `opencode.json`, `service.json`, `skills/`) |
| Freebuff config (pending --acp) | `~/.config/manicode/` (`credentials.json`, `settings.json`, `projects/`, `skills/`), project root `.freebuff/project-id` |
| Antigravity config (optional) | `~/.gemini/antigravity-cli/settings.json`, `~/.gemini/config/` (`AGENTS.md`, `skills.json`, `mcp_config.json`) |
| OMP config | `~/.omp/AGENTS.md` |
| llama router | `127.0.0.1:9931` (on-demand) |
| Backup | obsidian-git, hourly **while Obsidian is open** |

The path is lowercase `agent-memory`. `AgentMemory` (capital) is stale and must not appear in active configs, scripts or skill docs.

`pi-hermes-memory` was removed 2026-12-09. There is no `.pi-memory` store, no `hermes-memory-config.json`, and no `pi-hermes-memory` npm dependency. Memory is plain Obsidian vault notes; the vault is the single source of truth.
## When to run
- After any config, skill, service or vault-structure change.
- Weekly baseline check.
- Before/after an agent migration or new agent onboarding.
- Whenever a path, skill or service is suspected stale.

## Rules
- Read-only first. Record actual output, not memory.
- One FAIL = drift. Classify: **blocker** (agent cannot work), **hygiene** (tracked runtime data), **stale** (docs/legacy path).
- Do not rewrite `Archive/` records; they are the audit trail.
- Fix blockers/hygiene only with approval if they affect other agents' configs.
- Never copy secrets or runtime DB contents into a report.

---

## A. Vault identity & contamination

```bash
VAULT=/home/amti/AiResearch
git -C "$VAULT" rev-parse --is-inside-work-tree
test -d /home/amti/Hesa && echo "Hesa present (expected)"

# live config targets only (skip ~/.pi/agent/{sessions,git,cache,*-bak})
CONF="$HOME/.config/opencode/cli.json $HOME/.config/opencode/opencode.json $HOME/.config/opencode/service.json \
$HOME/.config/manicode/credentials.json $HOME/.config/manicode/settings.json \
$HOME/.gemini/config/AGENTS.md $HOME/.gemini/config/skills.json $HOME/.gemini/antigravity-cli/settings.json \
$HOME/.pi/agent/settings.json $HOME/.omp/AGENTS.md $HOME/.omp/agent/skills \
$HOME/.pi-bolt/agent/settings.json $HOME/.pi-bolt/agent/extensions"

# no legacy-vault writes in live configs
for f in $CONF; do
  grep -RIn '/home/amti/Hesa' "$f" 2>/dev/null | grep -vi legacy || true
done | head -1 | grep -q . && echo "FAIL: legacy writes found" || echo "PASS: no legacy writes"

# no stale capital `AgentMemory/` path in live configs or agent scripts
for f in "$VAULT/agent-memory/Active/scripts" "$VAULT/agent-memory/References" $CONF; do
  grep -RIn 'AgentMemory/' "$f" 2>/dev/null --exclude='drift-audit.md' --exclude='*bak*' | grep -v '/Archive/' || true
done | head -1 | grep -q . && echo "FAIL: stale capital paths found" || echo "PASS: no stale capital paths"

Expected: git work tree; Hesa present but not written; no `AgentMemory` path in configs/scripts/skill docs.

## B. Memory (Obsidian source of truth)

```bash
test -s "$VAULT/agent-memory/MEMORY.md" && test -s "$VAULT/agent-memory/USER.md" \
  && echo "PASS: memory notes present" || echo "FAIL: memory notes missing"

# hermes-memory must be fully gone
test -e "$VAULT/agent-memory/.pi-memory" && echo "FAIL: leftover .pi-memory" || echo "PASS: no .pi-memory"
test -e "$HOME/.pi/agent/hermes-memory-config.json" && echo "FAIL: hermes config present" || echo "PASS: no hermes config"
grep -q 'pi-hermes-memory' "$HOME/.pi/agent/npm/package.json" \
  && echo "FAIL: pi-hermes-memory dependency" || echo "PASS: no hermes dependency"
```

Expected: memory lives only as visible vault notes (`agent-memory/MEMORY.md`, `agent-memory/USER.md`); no `.pi-memory` dir, no config, no npm dependency.

## C. Config pointers resolve

```bash
VAULT=/home/amti/AiResearch

# every path named in AGENTS.md must exist
for am in ~/.gemini/config/AGENTS.md ~/.omp/AGENTS.md; do
  grep -oE '/home/amti/[^ `)]+' "$am" \
    | while read -r p; do test -e "$p" || echo "MISSING ($am) $p"; done
done

# OpenCode config files must exist
for f in ~/.config/opencode/cli.json ~/.config/opencode/opencode.json ~/.config/opencode/service.json; do
  test -f "$f" || echo "MISSING OpenCode config: $f"
done

# Antigravity skills.json entries must exist
jq -r '.entries[].path' ~/.gemini/config/skills.json \
  | while read -r d; do test -d "$d" || echo "MISSING skills dir: $d"; done

# every Pi-Bolt skill file must exist
jq -r '.skills[]' ~/.pi-bolt/agent/settings.json \
  | while read -r f; do test -f "$f" || echo "MISSING $f"; done

Expected: no `MISSING` lines. (Ignore `Hesa` if the entry is explicitly marked legacy.)

## D. Skills: registry vs disk vs loaded copy

```bash
S="$VAULT/agent-memory/References/skills"

# every skill folder must have SKILL.md
for d in "$S"/*/*/; do test -f "$d/SKILL.md" || echo "NO SKILL.md: $d"; done
# OpenCode skills must have SKILL.md
for d in ~/.config/opencode/skills/*/; do
  test -f "$d/SKILL.md" || echo "NO SKILL.md: $d"
done
# Freebuff skills must have SKILL.md (when --acp available)
for d in ~/.config/manicode/skills/*/; do
  test -f "$d/SKILL.md" || echo "NO SKILL.md: $d"
done
# Antigravity skills.json must resolve to the vault OMP skills
for d in "$S"/OMP/*/; do n=$(basename "$d")
  test -f "$d/SKILL.md" || echo "MISSING vault OMP skill: $n"
done
grep -q "$S/OMP" ~/.gemini/config/skills.json \
  || echo "MISSING Antigravity skills.json pointer to $S/OMP"

# loaded copies (OMP) and Antigravity skill sources must not carry stale paths
for ld in "$S"/OMP ~/.omp/agent/skills ~/.config/opencode/skills ~/.config/manicode/skills; do
  grep -RIn 'AgentMemory/\|\.pi-memory\|team-status\.sh' "$ld" --include='*.md' \
    --exclude='*bak*' || echo "PASS: no stale paths in $ld"
done

# Pi-Bolt configured count should match the registry rows
echo "pi-bolt configured: $(jq '.skills | length' ~/.pi-bolt/agent/settings.json)"
# Count registered Pi-Bolt skills by checking skill directories (more robust than markdown parsing)
pi_bolt_skills=$(find "$S/pi-bolt" -mindepth 1 -maxdepth 1 -type d | wc -l)
echo "pi-bolt registered: $pi_bolt_skills"

Expected: all folders have SKILL.md; Antigravity skills.json points at References/skills/OMP; OpenCode skills in ~/.config/opencode/skills/; Freebuff skills in ~/.config/manicode/skills/; configured Pi-Bolt count = registry count; no skill exists only outside the registry.

## E. Services & timers

```bash
for u in vault-watch.service llama-router.service n8n.service \
         omp-cron.timer pi-cron.timer pi_bolt-cron.timer operator-cron.timer \
         task-handover-daemon.timer pibolt-kanban-scanner.timer; do
  printf '%-28s %s\n' "$u" "$(systemctl --user is-active "$u")"
done
for u in vault-watch.service llama-router.service; do
  printf '%-28s %s\n' "$u" "$(systemctl --user is-enabled "$u")"
done
curl -fsS http://127.0.0.1:9931/health
```

Expected: `vault-watch` and `llama-router` **active + enabled**; `n8n` **inactive** (superseded); all agent cron + handover + scanner timers listed and active; router health `{"status":"ok"}`.

## F. Task board & message DB

```bash
python3 - "$VAULT/TaskNotes/Messages/messages.db" "$VAULT/TaskNotes/Tasks" <<'PY'
import sqlite3, sys, re, pathlib
db, tasks = sys.argv[1], pathlib.Path(sys.argv[2])
c = sqlite3.connect(db)
print("integrity:", c.execute("pragma integrity_check").fetchone()[0])
print("messages:", c.execute("select count(*) from messages").fetchone()[0])
print("pending:", c.execute("select count(*) from messages where status='pending'").fetchone()[0])
need = ("id", "title", "status", "assignees", "next_agent")
bad = 0
for p in sorted(tasks.glob("*.md")):
    t = p.read_text(errors="ignore")
    miss = [k for k in need if not re.search(rf"(?m)^{k}:", t)]
    if miss:
        bad += 1
        print("card missing", p.name, miss)
print("cards:", len(list(tasks.glob("*.md"))), "bad:", bad)
PY
```

Expected: integrity `ok`; zero cards missing required fields; pending backlog small (warn if > 200 with no consumer).

## G. Backup & git hygiene

```bash
git -C "$VAULT" log -1 --format='%ci %s'

# runtime / WAL data must not be tracked
git -C "$VAULT" ls-files | grep -E '(sessions\.db|pi-hermes-locks|\.db-wal|\.db-shm)' \
  && echo "FAIL: runtime DB tracked" || echo "PASS: no runtime DB tracked"

# WAL/shm sidecars of the message DB must be ignored
git -C "$VAULT" check-ignore -q TaskNotes/Messages/messages.db-wal \
  && echo "PASS: message WAL ignored" || echo "FAIL: message WAL not ignored"
```

Expected: latest `Auto-backup` commit under ~2h while Obsidian is open; `messages.db` is the only intentionally tracked DB; no runtime DB, locks or `-wal/-shm` tracked; ignore rules match lowercase paths.

## H. Resources

```bash
df -h /home/amti | awk 'NR==2{print "disk used:",$5}'
command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader || echo "no GPU"
```

Expected: disk < 85%; VRAM free enough to load the intended model (not pinned at 100%).

---

## Report

Write one dated report: `agent-memory/Archive/reports/YYYY-MM-DD-drift-audit.md`.

```md
| Check | Expected | Actual | Result | Evidence |
|---|---|---|---|---|
| A vault/capital paths | clean | ... | PASS/FAIL | command |
...
Summary: X PASS / Y FAIL. Blockers: ... . Fix or escalate.
```

Keep evidence to commands and paths, never secret contents or full DB dumps.

## Remediation & rollback

| Drift | Fix |
|---|---|
| `hermes-memory` residue reappears | Remove `hermes-memory-config.json` / `.pi-memory` / `pi-hermes-memory` dep; keep memory as vault notes |
| Stale `AgentMemory` path | Update the config/doc to lowercase `agent-memory`; restart the unit/agent |
| Missing skill file | Restore from `Archive/skill-vendor-backups/` or re-register in `skills/index.md` |
| Runtime DB tracked | `git rm --cached <file>`; correct `.gitignore` to lowercase paths |
| Service down | `systemctl --user enable --now <unit>`; check `journalctl --user -u <unit>` |

Rollback: `git checkout -- <file>`; restore from `/home/amti/backups/`; stop a service with `systemctl --user disable --now <unit>`.

Do not mark the audit complete while any **blocker** remains.
