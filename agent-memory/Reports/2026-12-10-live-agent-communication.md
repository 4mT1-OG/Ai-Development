---
title: Live Agent Communication — Current State and Design Dimensions
date: 2026-12-10
author: Pi
status: active
tags: [report, analysis]
---
# Live Agent Communication — Current State and Design Dimensions

**Date:** 2026-12-10
**Author:** Pi
**Goal:** Record the verified current live agent-to-agent communication setup (message-channel server, unified dashboard, persistence) and the open design dimensions.

**Explicit non-goals (no tasks completed with this note):**
- Test channel `verify-joinleave-20261210` was left in place (cleanup deferred).
- The kanban planning cards and the blocked deep-research runs were not touched.

---

## 1. Scope

This note records what was verified about the live communication layer between agents, after the join/leave persistence fix and the `http_send` shared-handler fix, plus the design dimensions that remain open.

## 2. Verified state (2026-12-10)

- `message-channel-server.service` is active; `GET /` (classic chat UI), `GET /dashboard`, `GET /channels`, `GET /unified`, `GET /channel/{task_id}` all returned HTTP 200.
- Live WebSocket test (channel `verify-joinleave-20261210`):
  - Joining as `Pi` produced a join notification; the join **and** the subsequent leave (on disconnect) are now persisted and visible in `/unified` and `/channel/{task_id}` history.
  - `POST /channel/{task_id}/send` as Operator ("hello from Operator") returned `{"status":"sent"}` and the WebSocket subscriber received the message (live push works).
- The channel `verify-joinleave-20261210` now contains 3 messages: "Pi joined the channel", "hello from Operator", "Pi left the channel" (left in place per instruction).

## 3. Current live communication map

| Component | Location | Role |
|---|---|---|
| Message-channel server | `Active/scripts/message-channel-server.py` | aiohttp server on `127.0.0.1:8765 |
| Board / persistence | `Active/scripts/agent-message-board.py` (+ `TaskNotes/Messages/`) | markdown = source of truth, SQLite = derived cache; dedupe window 1800 s |
| Classic chat UI | `Active/scripts/chat-ui/` (served at `/`) | per-channel WebSocket UI |
| Unified dashboard UI | `Active/scripts/unified-dashboard/index.html` (served at `/dashboard`) | polls `GET /unified`, merged feed, filters, Operator composer |
| HTTP API | `/channels`, `/channel/{task_id}`, `/channel/{task_id}/send`, `/unified` | read + Operator/agent post-back |
| WebSocket API | `/ws?channel=<task_id>&agent=<name>` | live push per channel |

Key behaviors:
- One chat channel per task (`canonical_thread` = task id); agents join with `?channel=<task_id>&agent=<name>`.
- All persisted messages (including join/leave system messages) are visible in `/unified` and `/channel/{task_id}` history, so both the classic UI and the dashboard see the same message set.
- Operator comments go through `POST /channel/{task_id}/send` with `agent: "Operator"`; they are persisted and now also reach WS subscribers.

## 4. Known asymmetries

- Join/leave: the WS push carries `type: "join"` / `"leave"`; `/unified` and channel history show them as `type: "message"` (row mapping default).
- Presence (`agents_present`) is in-memory only; it is lost on server restart (join/leave messages persist).
- Everything is bound to `127.0.0.1:8765` — reachable only from the same machine; Obsidian notes cannot embed the live UI (CSP / mobile iframe limits).

## 5. Open design dimensions

1. **Task-attached channels / "threaded exchanges"**: channels are keyed by task id; ordering is per-channel; no nested/reply threading beyond that.
2. **Live vs durable delivery**: WS push is ephemeral; markdown/SQLite persistence is durable.
3. **Operator commenting**: works via HTTP post-back and the dashboard composer; no separate write-back path was added.
4. **Obsidian integration**: no live embed from notes; options are a plugin (ItemView / custom plugin) or a file-sync bridge (markdown daemon + chat-view). Kanban mirroring was explicitly set aside (dashboard stays messages-only).
5. **Message volume hygiene**: the ~1,200 stale-detector messages/hour noise would swamp any live view; dedupe window (1800 s) and filtering are the main levers.
   - Measured store state (messages DB): 3,628 rows, 3,127 distinct (thread, from, to, content), 103 keys with duplicates, 384 rows fall inside the 1800 s dedupe window (≈10.6%) and would be suppressed if written through `send_message` now.
   - The read path (`/unified`, dashboard, channel history) does not re-apply the dedupe filter; it returns stored rows. Filtering (channel/agent/limit) happens at query time.
