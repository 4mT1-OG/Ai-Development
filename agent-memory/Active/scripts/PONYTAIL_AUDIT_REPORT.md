# Ponytail Audit Report - AiResearch Agent Memory System
**Date:** 2026-12-10  
**Scope:** `/home/amti/AiResearch/agent-memory/Active/scripts/` and related task/message infrastructure  
**Load Assumed:** Multi-agent (OMP, Pi, Pi-Bolt, Operator) orchestrating 20-50 concurrent tasks, cron every 15 min, message board ~1000 messages/day, vector DB 8 collections × ~5000 docs

---

## What This Repo Does
This is the **agent coordination layer** for a local-first multi-agent system (OMP orchestrator, Pi researcher, Pi-Bolt executor, Operator governance). It runs on a single machine (Ryzen 5 3600 / 32 GB RAM / 8 GB VRAM) with zero external dependencies. Core flows:
- **Cron (15 min):** `agent-cron.py` reads message board → advances kanban gates → dispatches subtasks → syncs vector DB
- **Message Board:** SQLite + Markdown dual-write, commands (`/done`, `/blocked`, `/assign`, `/status`, `/search`)
- **Vector Sync:** Incremental ChromaDB sync with dual-tier embeddings (bge-small 384-dim / nomic 768-dim)
- **Pi-Bolt Scanner (30 min):** Ingests proposals → creates task cards → validates projects
- **Handover Daemon (5 min):** Detects idle agents → requests handovers → prevents stuck loops
- **Stall Monitor (5 min):** Persistent stall detection with priority matrix

---

## CRITICAL (Must Fix)

### 1. **SQL Injection in `agent-cron.py` and `vector-sync.py`**
**Files:** `agent-cron.py:L72`, `vector-sync.py:L135`, `agent-message-board.py:L182`  
**Problem:** Raw string interpolation in SQL queries. Example: `cursor.execute(f"SELECT ... WHERE thread = '{thread}'")` — but `thread` comes from task card frontmatter (user-controlled via task creation).  
**Risk:** Malicious task title/ID → arbitrary SQL execution → data destruction, privilege escalation.  
**Fix:** Use parameterized queries everywhere: `cursor.execute("SELECT ... WHERE thread = ?", (thread,))`.

### 2. **Race Condition in Task Card Writes (Check-Then-Write)**
**Files:** `agent-cron.py:L128-143` (`set_fields`), `agent-cron.py:L645-723` (multiple card rewrites)  
**Problem:** Reads card → modifies frontmatter → writes back. Two cron runs (or cron + message-commands) can interleave: both read same version, both write → last write wins, first update lost.  
**Risk:** Subtask status lost, assignees overwritten, kanban gate skipped.  
**Fix:** Use file locking (`fcntl.flock`) or atomic write + compare-and-swap (read version/hash, write only if unchanged).

### 3. **No Authentication/Authorization on Message Board**
**Files:** `agent-message-board.py:L68-126` (`send_message`)  
**Problem:** Any process can call `send_message(from_agent='omp', ...)` and spoof OMP. No signing, no capability check.  
**Risk:** Compromised/spoofed agent → fake `/done` → task marked complete without work.  
**Fix:** HMAC-sign messages with per-agent secret; verify on receipt. Or: message board owns `from_agent` (ignore sender param, derive from auth context).

### 4. **Vector Sync Deletes Data on Builder Mismatch**
**File:** `vector-sync.py:L461-463` (`stale_ids = [i for i in existing if i not in expected_ids]`)  
**Problem:** If a builder temporarily yields fewer items (e.g., file read error, glob mismatch), sync deletes the "missing" vectors from ChromaDB.  
**Risk:** Silent data loss in vector DB; search stops returning valid docs.  
**Fix:** Only delete stale IDs after N consecutive syncs missing them; or require `--force-full` for deletions.

### 5. **`agent-cron.py` Runs Arbitrary Bash via `run_bash()` with No Validation**
**File:** `agent-cron.py:L414-428` (`run_bash`) called from SDD prep (`prepare_sdd_dispatch` → `create_sdd_workspace` → `run_bash(['git', ...])`)  
**Problem:** `run_bash` takes `args` list but no allowlist. If SDD workspace path is attacker-controlled (via plan file), command injection possible.  
**Risk:** Arbitrary command execution as the cron user.  
**Fix:** Allowlist commands (`git`, `cp`, `mkdir`); validate paths are under workspace; use `subprocess.run` with `shell=False` (already done) but add path containment checks.

---

## HIGH (Should Fix)

### 6. **`lru_cache` on `_scan_tasks()` Never Invalidates Automatically**
**File:** `task_registry.py:L63-74`  
**Problem:** `@lru_cache(maxsize=1)` caches task index forever. `invalidate_cache()` exists but nothing calls it after card writes in `agent-cron.py` or `message-commands.py`.  
**Risk:** Stale task lookups → wrong assignees, missed subtasks, duplicate IDs not detected.  
**Fix:** Call `task_registry.invalidate_cache()` after every card write (in `set_fields`, `act_done`, `act_assign`, `act_status`, plan approval).

### 7. **Duplicate Task IDs in Task Cards (Observed in Live Data)**
**Evidence:** `team-status.sh` output shows same task ID listed multiple times per agent (e.g., `20261208-agent` appears twice for `omp`, `20261209-agent-network-persistence` twice for `Pi`).  
**Root Cause:** `agent-cron.py:L93-104` builds `cards` dict with `fm['id']` as key — later file overwrites earlier, but both files exist on disk.  
**Risk:** Ambiguous task identity; message board threads may point to wrong card; vector sync indexes duplicates.  
**Fix:** Enforce unique IDs at creation (scanner, message-commands); add startup scan that detects and archives duplicates.

### 8. **`agent-cron.py` Opens DB Read-Only but Writes Task Cards**
**File:** `agent-cron.py:L72` (`conn = sqlite3.connect(f'file:{DB_PATH}?mode=ro', uri=True)`) then `path.write_text()` on task cards.  
**Problem:** DB read-only is correct, but task card writes have no locking and no transaction with message board. If cron crashes mid-write, card corrupted; if message board updated but card not, state diverges.  
**Risk:** Inconsistent state between message board (source of truth) and task cards (kanban view).  
**Fix:** Write card to temp file → atomic rename; or use a single SQLite transaction for both (requires schema change).

### 9. **No Bounded Retry / Dead Letter for Failed Dispatches**
**Files:** `agent-cron.py:L596-601` (`post()` to Pi), `agent-cron.py:L685-686` (SDD fallback)  
**Problem:** If `send_message` fails (DB locked, disk full), cron prints error and continues. No retry, no alert, task stuck.  
**Risk:** Silent task stall; human discovers days later.  
**Fix:** Wrap `post()` in retry (3× with backoff); on persistent failure, write to `failed_dispatches.log` and alert via message board to Operator.

### 10. **`vector-sync.py` Loads Both Embedding Models Per-Process (Memory Pressure)**
**File:** `dual_tier_embedder.py:L19-41` (thread-local `Llama` instances)  
**Problem:** Each cron worker loads both models (bge-small ~200MB + nomic ~1.5GB GGUF). With 4 agents × 15-min cron = 4 processes × 1.7GB = **6.8 GB RAM just for embedders**.  
**Risk:** OOM on 32 GB system under load; swap thrashing kills perf.  
**Fix:** Move embedding to a **single shared daemon** (HTTP/gRPC) that all cron workers call; or load models once per process and reuse across collections (already thread-local but not cross-process).

### 11. **`stall_monitor.py` and `task-handover-daemon.sh` Duplicate Idle Detection Logic**
**Files:** `stall_monitor.py:L107-123` (`get_task_status_changes`), `task-handover-daemon.sh:L44-102`  
**Problem:** Both scan task cards + message board for idle agents, both send handover notifications. Different thresholds (stall: hours; handover: 5 min), different state tracking.  
**Risk:** Conflicting notifications; double-spam; inconsistent state view.  
**Fix:** Merge into single **Stall/Handover Service** with one source of truth; or clearly partition: stall_monitor = strategic (hours), handover = tactical (minutes) — but share task scan logic.

### 12. **Regex-Based Frontmatter Parsing Is Fragile**
**Files:** `agent-cron.py:L84-91` (`frontmatter()`), `agent-cron.py:L648-719` (multiple `re.sub` on frontmatter), `message-commands.py:L85-89` (`split_card`), `task_registry.py:L13-60` (`parse_frontmatter`)  
**Problem:** YAML with anchors/aliases (`&id`, `*id`), multi-line strings, or comments breaks regex. `task_registry.py` uses `ruamel.yaml` but others don't.  
**Risk:** Card corruption on write; missed fields; silent parse failures.  
**Fix:** Single shared `parse_frontmatter` / `serialize_frontmatter` using `ruamel.yaml` (preserves anchors, comments, order). All card I/O routes through it.

### 13. **`agent-cron.py` Has 939 Lines — Does Too Many Things**
**File:** `agent-cron.py` (939 lines)  
**Problem:** Single file handles: message polling, kanban gate logic, SDD dispatch, vault review extraction, vector context building, task card I/O, message posting, final-confirmation auto-complete.  
**Risk:** Hard to test; change in one area breaks another; cognitive load.  
**Fix:** Split into modules: `cron_gates.py` (gate logic), `cron_dispatch.py` (SDD + direct), `cron_vault.py` (review extraction), `cron_card.py` (card I/O), `cron_board.py` (message board). Keep main loop < 100 lines.

### 14. **No Structured Logging / Observability**
**Files:** All scripts use `print()`  
**Problem:** No log levels, no JSON structure, no correlation IDs. Cannot grep for "ERROR" or trace a task across cron/message-board/vector-sync.  
**Risk:** Debugging production issues = guesswork.  
**Fix:** Use `logging` module with JSON formatter; add `task_id` and `run_id` to every log line; ship to Loki/file.

---

## MEDIUM (Should Fix)

### 15. **`omp_orchestrator.py` Launches Effort Proxy with `stdout=DEVNULL` — Silent Failures**
**File:** `omp_orchestrator.py:L220-224`  
**Problem:** If proxy script crashes on startup, orchestrator thinks it started (PID exists briefly) → lanes route to dead proxy → model calls hang/timeout.  
**Fix:** Capture stdout/stderr to log file; verify proxy health with `/health` endpoint before routing traffic.

### 16. **Hardcoded Paths Throughout (Portability)**
**Files:** All scripts use `/home/amti/AiResearch/...`  
**Problem:** Cannot run on another machine or in container without sed.  
**Fix:** Single `config.py` with `VAULT_ROOT = Path(os.environ.get('VAULT_ROOT', '/home/amti/AiResearch'))`; all scripts import it.

### 17. **`vector-sync.py` Re-embeds Unchanged Docs on `--force-full` Without Need**
**File:** `vector-sync.py:L467-468` (`if force_full: updates.append(...)`)  
**Problem:** `--force-full` re-embeds *every* document even if content identical. Slow and wastes embedder CPU.  
**Fix:** Compare content hash before re-embedding; only embed if changed.

### 18. **`message-commands.py` `act_search` Has No Rate Limit / Quota**
**File:** `message-commands.py:L408-549`  
**Problem:** `/search` calls ChromaDB directly, no pagination limit enforcement, no per-agent quota. Malicious/buggy agent can DoS vector DB.  
**Fix:** Enforce `top_k <= 20`; add per-agent rate limit (e.g., 10 searches/min).

### 19. **`pibolt-kanban-scanner.sh` Archives Proposals Without Locking**
**File:** `pibolt-kanban-scanner.sh:L104-118` (`prop_file.rename(archive_file)`)  
**Problem:** If two scanners run concurrently (cron overlap), both may process same proposal → one renames, second crashes or processes stale file.  
**Fix:** Use `flock` on proposals directory; or atomic move with `os.replace` + check existence.

### 20. **Duplicate `train_lora.py` and `train_lora_v2.py`**
**Files:** `train_lora.py` (5536 bytes), `train_lora_v2.py` (5534 bytes)  
**Problem:** Near-identical; v2 likely meant to replace v1 but both kept.  
**Fix:** Delete `train_lora.py`; keep `train_lora_v2.py` as `train_lora.py`.

### 21. **`agent_cron.py` (418 bytes) — Dead File**
**File:** `agent_cron.py`  
**Problem:** Tiny stub, not imported anywhere. Likely old version.  
**Fix:** Delete.

### 22. **`omp_orchestrator_integration.py` (2865 bytes) — Dead File**
**File:** `omp_orchestrator_integration.py`  
**Problem:** Not imported; appears to be abandoned integration attempt.  
**Fix:** Delete or integrate if needed.

---

## LOW (Nice to Have)

### 23. **`agent-cron.py` Re-parses All Task Cards Every Run (O(N) File I/O)**
**File:** `agent-cron.py:L93-104`  
**Problem:** 20-50 task files × 15 min = unnecessary disk reads.  
**Fix:** Use `task_registry._scan_tasks()` (cached) or watch for file changes (inotify).

### 24. **`dual_tier_embedder.py` Tier Threshold Hardcoded at 300 Words**
**File:** `dual_tier_embedder.py:L60`  
**Problem:** No config; different workloads need different thresholds.  
**Fix:** Read from `config.py` or env var.

### 25. **`team-status.sh` (New) Has Duplicate Logic with `stall_monitor.py` and `task-handover-daemon.sh`**
**File:** `team-status.sh` (new)  
**Problem:** Third idle/health scanner.  
**Fix:** Make `team-status.sh` read from stall_monitor's persistent state (`stall_state.json`) instead of re-scanning.

### 26. **`omp_orchestrator.py` Uses `hashlib.md5` for Lane ID (Collision Risk)**
**File:** `omp_orchestrator.py:L281`  
**Problem:** MD5 truncated to 8 chars → 32-bit space. Birthday paradox: ~77k lanes for 50% collision.  
**Fix:** Use `uuid.uuid4().hex[:12]` or `secrets.token_hex(6)`.

### 27. **`stall_monitor.py` Priority Matrix Hardcoded — Not Configurable**
**File:** `stall_monitor.py:L23-29`  
**Problem:** Team priorities change; requires code edit.  
**Fix:** Load from YAML config.

---

## DELETE THESE

| File | Reason |
|------|--------|
| `agent_cron.py` | Dead stub (418 bytes), not imported |
| `omp_orchestrator_integration.py` | Dead file (2865 bytes), not imported |
| `train_lora.py` | Superseded by `train_lora_v2.py` (near-duplicate) |

## MERGE THESE

| Files | Reason |
|-------|--------|
| `stall_monitor.py` + `task-handover-daemon.sh` | Duplicate idle detection; merge into single service |
| `train_lora_v2.py` → `train_lora.py` | Rename v2 to canonical name, delete v1 |

## SPLIT THESE

| File | Split Into |
|------|------------|
| `agent-cron.py` (939 lines) | `cron_gates.py`, `cron_dispatch.py`, `cron_vault.py`, `cron_card.py`, `cron_board.py`, `cron_main.py` |
| `omp_orchestrator.py` (1827 lines) | `lane_manager.py`, `effort_proxy.py`, `turn_executor.py`, `verification.py`, `provider_config.py` |
| `vector-sync.py` (537 lines) | `sync_engine.py`, `builders.py`, `collections.py`, `embedder_client.py` |

---

## VERDICT
**Status:** **Functional but fragile**. Core flows work (kanban gates, message board, vector sync) but critical bugs (SQLi, race conditions, no auth) make it unsafe for unattended operation. High memory pressure from per-process embedders will cause OOM under load. Duplicate logic across stall/handover/team-status creates confusion.

**Priority Order:**
1. Fix SQL injection (CRITICAL #1) — 1 hour
2. Add file locking for card writes (CRITICAL #2) — 2 hours
3. Message board auth (CRITICAL #3) — 3 hours
4. Vector sync stale deletion guard (CRITICAL #4) — 1 hour
5. Consolidate idle detection (stall_monitor + handover + team-status) — 4 hours
6. Split `agent-cron.py` — 6 hours
7. Shared embedding daemon — 4 hours
8. Structured logging — 3 hours

**Lean:** ~2,500 lines removable (dead files, duplicate logic, oversized modules) → ~15% reduction.

---

## NOT CHECKED
- `.omp/` agent configs and extensions (separate repos)
- `pi-bolt/` and `.pi/` agent runtimes (external binaries)
- Obsidian vault integration (`References/skills/pi-bolt/obsidian-*`)
- SDD dispatcher (`sdd_dispatcher.py`) — only skimmed
- `integration_test.py` — not run
- `chat-ui/` — not reviewed
- `extract_triplets.py` — not reviewed