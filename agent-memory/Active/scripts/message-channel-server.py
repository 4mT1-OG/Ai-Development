#!/usr/bin/env python3
"""
Real-time chat layer over the canonical message board.

Write path: every posted message goes through agent-message-board.send_message()
(one task = one thread = thread_id = task_id, canonical agent names, 30-min
dedupe, markdown export). This server is only a thin WebSocket + HTTP read
layer on top of the board's SQLite state — it no longer maintains a separate
channel_messages table or duplicate Message/Channel models.

Endpoints (chat-ui/index.html needs no edit):
  GET    /channels              list threads as channels
  GET    /channel/<task_id>     message history for a task thread
  POST   /channel/<task_id>/send post a message to a task thread
  GET    /unified               aggregated feed across all channels
  GET    /dashboard             unified dashboard UI (all channels, one view)
  WS     /ws?channel=&agent=    real-time push (join/leave/message)
"""
import asyncio
import importlib.util
import json
import re
import time
from pathlib import Path
from typing import Dict, Set, List, Optional
from dataclasses import dataclass, field
from pathlib import Path as _Path
from aiohttp import web, WSMsgType

# ── Load the canonical message board for all persistence ──────────────────
_mb_spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
)
_mb_module = importlib.util.module_from_spec(_mb_spec)
_mb_spec.loader.exec_module(_mb_module)
send_message = _mb_module.send_message
get_messages = _mb_module.get_messages
canonical_agent = _mb_module.canonical_agent
canonical_thread = _mb_module.canonical_thread
ALLOWED_FROM_AGENTS = _mb_module.ALLOWED_FROM_AGENTS
init_db = _mb_module.init_db
DB_PATH = _mb_module.DB_PATH
DEDUPE_WINDOW = _mb_module.DEDUPE_WINDOW

# Known agents allowed to send on the message channel.
ALLOWED_CHANNEL_AGENTS = frozenset({"omp", "OMP", "Pi", "Pi-Bolt", "Operator", "OpenCode", "system", "Antigravity", "Freebuff"})

# Unified dashboard (single self-contained page served by this server).
DASHBOARD_INDEX = _Path('/home/amti/AiResearch/agent-memory/Active/scripts/unified-dashboard/index.html')


def _valid_agent(agent: str) -> bool:
    """True when agent is a known, canonicalized identity."""
    return agent in ALLOWED_CHANNEL_AGENTS


def _collapse_dupes(rows: List[Dict]) -> List[Dict]:
    """Read-path dedupe mirroring send_message: collapse identical
    (thread, from_agent, to_agent, content) rows emitted within DEDUPE_WINDOW
    seconds, keeping the first occurrence. send_message only blocks duplicates
    on the write path, but legacy imports appended duplicate rows directly, so
    reads must collapse them too or the unified feed replays the same content
    every window (the ~1,200/hour board noise).
    """
    seen: Dict[tuple, float] = {}
    kept: List[Dict] = []
    for row in sorted(rows, key=lambda r: float(r.get("created_at") or 0)):
        ts = float(row.get("created_at") or 0)
        key = (
            row.get("thread", ""),
            row.get("from_agent", ""),
            row.get("to_agent", ""),
            row.get("content", ""),
        )
        first_ts = seen.get(key)
        if first_ts is not None and (ts - first_ts) <= DEDUPE_WINDOW:
            continue
        seen[key] = ts
        kept.append(row)
    return kept
import time as _time


def _find_duplicate(channel_name: str, agent: str, content: str) -> Optional[str]:
    """Return existing msg id if same thread+from+to+content was sent within
    the dedupe window (30 min), else None. Mirrors send_message's dedupe so
    we skip broadcasting stale repeats."""
    init_db()
    import sqlite3
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.row_factory = sqlite3.Row
        row = db.execute(
            "SELECT id FROM messages WHERE thread=? AND from_agent=? AND to_agent=? "
            "AND content=? AND created_at > ? ORDER BY created_at DESC LIMIT 1",
            (channel_name, agent, "all", content, _time.time() - 1800),
        ).fetchone()
    return row["id"] if row else None


# ── In-memory WebSocket presence (not persisted) ──────────────────────────

@dataclass
class WSClient:
    ws: web.WebSocketResponse
    channel: str
    agent: str


class ChatHandler:
    def __init__(self):
        self.connections: Dict[web.WebSocketResponse, WSClient] = {}  # ws -> WSClient
        self.channels: Dict[str, dict] = {}  # channel_name -> {subscribers, agents_present}

    def _channel(self, name: str) -> dict:
        if name not in self.channels:
            self.channels[name] = {'subscribers': set(), 'agents_present': set()}
        return self.channels[name]

    async def handle_ws(self, request: web.Request) -> web.WebSocketResponse:
        ws = web.WebSocketResponse()
        await ws.prepare(request)

        channel_name = canonical_thread(request.query.get('channel', 'lobby'))
        agent = canonical_agent(request.query.get('agent', 'anonymous'))
        if not _valid_agent(agent):
            await ws.close(code=1008, message=f'unknown agent: {agent}'.encode())
            return ws

        channel = self._channel(channel_name)
        client = WSClient(ws=ws, channel=channel_name, agent=agent)
        self.connections[ws] = client
        channel['subscribers'].add(ws)
        channel['agents_present'].add(agent)

        # Persist join notification so it is visible in /unified and channel history
        await self._persist_and_broadcast(channel_name, "system", f"{agent} joined the channel", msg_type="join")

        # Send recent history from the canonical board
        history = get_messages(thread=channel_name)
        history = history[-50:]
        await ws.send_json({
            "type": "history",
            "channel": channel_name,
            "messages": [self._row_to_dict(r) for r in history],
            "agents_present": list(channel['agents_present']),
        })

        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    await self._handle_message(ws, channel_name, agent, msg.data)
                elif msg.type == WSMsgType.ERROR:
                    print(f"WS error: {ws.exception()}")
        finally:
            await self.disconnect(ws, channel_name, agent)

        return ws

    async def _handle_message(self, ws: web.WebSocketResponse, channel_name: str, agent: str, data: str):
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            return

        msg_type = payload.get('type', 'message')
        content = (payload.get('content') or '').strip()
        if not content:
            return

        if msg_type == 'command' and content.startswith('/done'):
            # /done commands are evidence — persist them on the task thread.
            await self._persist_and_broadcast(channel_name, agent, content, msg_type="command")
        else:
            await self._persist_and_broadcast(channel_name, agent, content, msg_type="message")

    async def _persist_and_broadcast(self, channel_name: str, agent: str, content: str, msg_type: str = "message"):
        """Persist through the canonical board, then broadcast to WS clients.

        Skips deduped repeats (same thread+from+to+content within the
        dedupe window) so stale messages are not re-broadcast as fresh.
        """
        try:
            dup = _find_duplicate(channel_name, agent, content)
        except Exception:
            dup = None
        if dup:
            return  # deduped existing message; do not rebroadcast

        try:
            msg_id = send_message(
                from_agent=agent,
                to_agent="all",
                content=content,
                thread=channel_name,
                priority="normal",
            )
        except Exception as exc:
            print(f"board send_message failed: {exc}")
            return

        row = {
            "id": msg_id,
            "thread": channel_name,
            "from_agent": agent,
            "to_agent": "all",
            "status": "pending",
            "priority": "normal",
            "title": f"Message from {agent} to all",
            "content": content,
            "created_at": time.time(),
            "updated_at": time.time(),
        }
        await self._broadcast(channel_name, self._row_to_dict(row, msg_type=msg_type))

    @staticmethod
    def _row_to_dict(row: dict, msg_type: str = "message") -> dict:
        return {
            "id": row["id"],
            "channel": row.get("thread"),
            "from": row["from_agent"],
            "content": row["content"],
            "ts": row["created_at"],
            "type": msg_type,
        }

    async def _broadcast(self, channel_name: str, message: dict):
        channel = self.channels.get(channel_name)
        if not channel:
            return
        dead = []
        for ws in list(channel['subscribers']):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            channel['subscribers'].discard(ws)
            self.connections.pop(ws, None)

    async def disconnect(self, ws: web.WebSocketResponse, channel_name: str, agent: str):
        channel = self.channels.get(channel_name)
        if channel:
            channel['subscribers'].discard(ws)
            channel['agents_present'].discard(agent)
            await self._persist_and_broadcast(channel_name, "system", f"{agent} left the channel", msg_type="leave")
        self.connections.pop(ws, None)


# ── HTTP endpoints ────────────────────────────────────────────────────────
async def http_index(request: web.Request) -> web.Response:
    """GET / - serve the chat UI."""
    return web.FileResponse('/home/amti/AiResearch/agent-memory/Active/scripts/chat-ui/index.html')

async def http_channels(request: web.Request) -> web.Response:
    """GET /channels - list all task threads as channels."""
    init_db()
    import sqlite3, re
    from pathlib import Path as _Path
    TASKS_DIR = _Path('/home/amti/AiResearch/TaskNotes/Tasks')
    def _task_status(task_id: str) -> str:
        p = TASKS_DIR / f'{task_id}.md'
        if not p.exists():
            return 'unknown'
        text = p.read_text(errors='replace')
        m = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
        if not m:
            return 'unknown'
        for line in m.group(1).splitlines():
            if line.strip().lower().startswith('status:'):
                return line.split(':',1)[1].strip()
        return 'unknown'
    with sqlite3.connect(DB_PATH, timeout=30) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("""
            SELECT thread AS name, thread AS task_id,
                   COUNT(*) AS message_count,
                   MAX(created_at) AS created_at
            FROM messages
            GROUP BY thread
            ORDER BY MAX(created_at) DESC
        """).fetchall()
    channels = []
    for r in rows:
        ch = dict(r)
        ch['agents_present'] = []
        ch['status'] = _task_status(r['task_id'])
        ch['is_active'] = (time.time() - float(r['created_at'])) < 900
        channels.append(ch)
    return web.json_response({"channels": channels})
async def http_history(request: web.Request) -> web.Response:
    """GET /channel/<task_id>?limit=50 - return recent messages as JSON."""
    task_id = canonical_thread(request.match_info['task_id'])
    limit = int(request.query.get('limit', 50))
    rows = _collapse_dupes(get_messages(thread=task_id))
    rows = rows[-limit:]
    return web.json_response({
        "channel": task_id,
        "messages": [ChatHandler._row_to_dict(r) for r in rows],
        "agents_present": [],
    })


async def http_unified(request: web.Request) -> web.Response:
    """GET /unified?limit=200&since=<epoch>&channel=&agent=
    One chronological feed across every channel (the unified dashboard's API).
    Reads go through the board's markdown-backed get_messages(); since/channel/
    agent filter it. Rows are newest-first (descending created_at).
    """
    limit = min(int(request.query.get('limit', 200)), 1000)
    since = float(request.query.get('since', 0) or 0)
    channel = request.query.get('channel') or None
    agent = request.query.get('agent') or None

    rows = _collapse_dupes(get_messages(thread=channel, from_agent=agent))
    # get_messages returns ascending; unified dashboard wants newest first.
    rows = [r for r in rows if since <= r["created_at"]]
    rows = rows[-limit:][::-1]

    messages = [ChatHandler._row_to_dict(r) for r in rows]
    return web.json_response({
        "messages": messages,
        "server_time": time.time(),
    })


async def http_dashboard(request: web.Request) -> web.Response:
    """GET /dashboard - serve the unified dashboard UI."""
    if not DASHBOARD_INDEX.is_file():
        return web.json_response(
            {"error": f"dashboard UI not installed at {DASHBOARD_INDEX}"}, status=404)
    return web.FileResponse(DASHBOARD_INDEX)


async def http_send(request: web.Request) -> web.Response:
    """POST /channel/<task_id>/send - post a message to a task thread."""
    task_id = canonical_thread(request.match_info['task_id'])
    data = await request.json()
    agent = canonical_agent(data.get('agent', 'unknown').strip())
    content = (data.get('content') or '').strip()
    msg_type = data.get('type', 'message')

    # Reject unknown identities (anti-spoofing)
    if not _valid_agent(agent):
        return web.json_response({"error": f"unknown agent: {agent}"}, status=403)
    if not content:
        return web.json_response({"error": "empty content"}, status=400)

    try:
        await chat._persist_and_broadcast(task_id, agent, content, msg_type=msg_type)
    except Exception as exc:
        return web.json_response({"error": str(exc)}, status=500)

    return web.json_response({"status": "sent"})


# ── Server Setup ──────────────────────────────────────────────────────────

# One shared handler instance so WS presence and HTTP sends talk to the same
# set of subscribers.
chat = ChatHandler()

def create_app():
    app = web.Application()
    app.router.add_get('/', http_index)
    app.router.add_get('/ws', chat.handle_ws)
    app.router.add_get('/channels', http_channels)
    app.router.add_get('/channel/{task_id}', http_history)
    app.router.add_post('/channel/{task_id}/send', http_send)
    app.router.add_get('/unified', http_unified)
    app.router.add_get('/dashboard', http_dashboard)
    app.router.add_static('/', path='/home/amti/AiResearch/agent-memory/Active/scripts/chat-ui', name='ui')
    return app


if __name__ == '__main__':
    app = create_app()
    web.run_app(app, host='127.0.0.1', port=8765)
