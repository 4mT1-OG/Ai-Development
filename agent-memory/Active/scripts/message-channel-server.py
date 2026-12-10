#!/usr/bin/env python3
"""
Message Channel Server - Real-time IRC-style chat per task
Each task gets a channel. Agents connect via WebSocket and communicate live.
Obsidian can view via webview or a simple HTTP endpoint.
"""
import asyncio
import json
import time
import uuid
from pathlib import Path
from typing import Dict, Set, List, Optional
from dataclasses import dataclass, field
from aiohttp import web, WSMsgType
import importlib.util

# Load agent-message-board for canonical_agent (alias normalization)
_mb_spec = importlib.util.spec_from_file_location(
    'agent_message_board',
    '/home/amti/AiResearch/agent-memory/Active/scripts/agent-message-board.py'
)
_mb_module = importlib.util.module_from_spec(_mb_spec)
_mb_spec.loader.exec_module(_mb_module)
canonical_agent = _mb_module.canonical_agent

# Known agents allowed to send on the message channel (matches
# agent-message-board.py ALLOWED_FROM_AGENTS).
ALLOWED_CHANNEL_AGENTS = frozenset({"omp", "OMP", "Pi", "Pi-Bolt", "Operator", "OpenCode", "system", "Antigravity", "Freebuff"})

def _valid_agent(agent: str) -> bool:
    """True when agent is a known, canonicalized identity."""
    return agent in ALLOWED_CHANNEL_AGENTS
import weakref

# ─── Data Models ────────────────────────────────────────────────────────

@dataclass
class Message:
    id: str
    channel: str
    from_agent: str
    content: str
    timestamp: float
    msg_type: str = "message"  # message, join, leave, system, command
    
    def to_dict(self):
        return {
            "id": self.id,
            "channel": self.channel,
            "from": self.from_agent,
            "content": self.content,
            "ts": self.timestamp,
            "type": self.msg_type
        }

@dataclass
class Channel:
    name: str
    task_id: str
    created_at: float
    messages: List[Message] = field(default_factory=list)
    subscribers: Set = field(default_factory=set)  # weakrefs to WebSocket connections
    agents_present: Set[str] = field(default_factory=set)
    max_history: int = 500
    
    def add_message(self, msg: Message):
        self.messages.append(msg)
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
    
    def get_recent(self, limit: int = 50) -> List[dict]:
        return [m.to_dict() for m in self.messages[-limit:]]

# ─── Channel Manager ────────────────────────────────────────────────────

class ChannelManager:
    def __init__(self, db_path: str = "/home/amti/AiResearch/TaskNotes/Messages/messages.db"):
        self.channels: Dict[str, Channel] = {}
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS channel_messages (
                id TEXT PRIMARY KEY,
                channel TEXT NOT NULL,
                from_agent TEXT NOT NULL,
                content TEXT NOT NULL,
                msg_type TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_channel ON channel_messages(channel)")
        conn.commit()
        conn.close()
    
    def get_or_create(self, task_id: str, title: str = "") -> Channel:
        channel_name = task_id
        if channel_name not in self.channels:
            self.channels[channel_name] = Channel(
                name=channel_name,
                task_id=task_id,
                created_at=time.time()
            )
            # Load recent history from DB
            self._load_history(channel_name)
        return self.channels[channel_name]
    
    def _load_history(self, channel_name: str):
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM channel_messages WHERE channel = ? ORDER BY created_at DESC LIMIT 100",
            (channel_name,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        channel = self.channels[channel_name]
        for row in reversed(rows):
            msg = Message(
                id=row['id'],
                channel=row['channel'],
                from_agent=row['from_agent'],
                content=row['content'],
                timestamp=row['created_at'],
                msg_type=row['msg_type']
            )
            channel.messages.append(msg)
    
    def persist_message(self, msg: Message):
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO channel_messages (id, channel, from_agent, content, msg_type, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (msg.id, msg.channel, msg.from_agent, msg.content, msg.msg_type, msg.timestamp)
        )
        conn.commit()
        conn.close()

# ─── WebSocket Handler ──────────────────────────────────────────────────

class ChatHandler:
    def __init__(self, manager: ChannelManager):
        self.manager = manager
        self.connections: Dict[web.WebSocketResponse, dict] = {}  # ws -> {channel, agent}
    
    async def handle_ws(self, request: web.Request) -> web.WebSocketResponse:
        ws = web.WebSocketResponse()
        await ws.prepare(request)

        channel_name = request.query.get('channel', 'lobby')
        agent = request.query.get('agent', 'anonymous')
        agent = canonical_agent(agent)
        if not _valid_agent(agent):
            await ws.close(code=1008, message=f'unknown agent: {agent}'.encode())
            return ws

        channel = self.manager.get_or_create(channel_name)
        
        # Register connection
        self.connections[ws] = {'channel': channel_name, 'agent': agent}
        channel.subscribers.add(ws)
        channel.agents_present.add(agent)
        
        # Send join notification
        join_msg = Message(
            id=f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}",
            channel=channel_name,
            from_agent="system",
            content=f"{agent} joined the channel",
            timestamp=time.time(),
            msg_type="join"
        )
        channel.add_message(join_msg)
        await self.broadcast(channel_name, join_msg.to_dict())
        
        # Send recent history
        await ws.send_json({
            "type": "history",
            "channel": channel_name,
            "messages": channel.get_recent(50),
            "agents_present": list(channel.agents_present)
        })
        
        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    await self.handle_message(ws, channel_name, agent, msg.data)
                elif msg.type == WSMsgType.ERROR:
                    print(f"WS error: {ws.exception()}")
        finally:
            await self.disconnect(ws, channel_name, agent)
        
        return ws
    
    async def handle_message(self, ws: web.WebSocketResponse, channel_name: str, agent: str, data: str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            return
        
        msg_type = data.get('type', 'message')
        content = data.get('content', '')
        channel = self.manager.channels.get(channel_name)
        
        if not channel:
            return
        
        if msg_type == 'message':
            msg = Message(
                id=f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}",
                channel=channel_name,
                from_agent=agent,
                content=content,
                timestamp=time.time(),
                msg_type="message"
            )
            channel.add_message(msg)
            # Persist to DB
            import asyncio
            asyncio.create_task(self._persist_async(msg))
            await self.broadcast(channel_name, msg.to_dict())
        
        elif msg_type == 'command':
            await self.handle_command(channel_name, agent, content)
        
        elif msg_type == 'ping':
            await ws.send_json({"type": "pong", "ts": time.time()})
    
    async def _persist_async(self, msg: Message):
        import asyncio
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.manager.persist_message, msg)
    
    async def handle_command(self, channel_name: str, agent: str, content: str):
        """Handle /done, /blocked, /assign, etc."""
        channel = self.manager.channels.get(channel_name)
        if not channel:
            return
        
        # Parse /done sub-001 Evidence...
        import re
        if content.startswith('/done'):
            match = re.match(r'/done\s+(\S+)\s+(.+)', content)
            if match:
                subtask_id, evidence = match.groups()
                msg = Message(
                    id=f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}",
                    channel=channel_name,
                    from_agent=agent,
                    content=f"/done {subtask_id} {evidence}",
                    timestamp=time.time(),
                    msg_type="command"
                )
                channel.add_message(msg)
                import asyncio
                asyncio.create_task(self._persist_async(msg))
                await self.broadcast(channel_name, msg.to_dict())
    
    async def broadcast(self, channel_name: str, message: dict):
        channel = self.manager.channels.get(channel_name)
        if not channel:
            return
        
        dead = []
        for ws in channel.subscribers:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        
        for ws in dead:
            channel.subscribers.discard(ws)
    
    async def disconnect(self, ws: web.WebSocketResponse, channel_name: str, agent: str):
        channel = self.manager.channels.get(channel_name)
        if channel:
            channel.subscribers.discard(ws)
            channel.agents_present.discard(agent)
            
            leave_msg = Message(
                id=f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}",
                channel=channel_name,
                from_agent="system",
                content=f"{agent} left the channel",
                timestamp=time.time(),
                msg_type="leave"
            )
            channel.add_message(leave_msg)
            await self.broadcast(channel_name, leave_msg.to_dict())
        
        self.connections.pop(ws, None)

# ─── HTTP Endpoints ─────────────────────────────────────────────────────

async def http_history(request: web.Request) -> web.Response:
    """GET /channel/<task_id>?limit=50 - return recent messages as JSON"""
    task_id = request.match_info['task_id']
    limit = int(request.query.get('limit', 50))
    channel_name = task_id
    
    manager = request.app['manager']
    channel = manager.get_or_create(task_id)
    
    return web.json_response({
        "channel": channel_name,
        "messages": channel.get_recent(limit),
        "agents_present": list(channel.agents_present)
    })

async def http_channels(request: web.Request) -> web.Response:
    """GET /channels - list all active channels"""
    manager = request.app['manager']
    return web.json_response({
        "channels": [
            {
                "name": c.name,
                "task_id": c.task_id,
                "created_at": c.created_at,
                "message_count": len(c.messages),
                "agents_present": list(c.agents_present)
            }
            for c in manager.channels.values()
        ]
    })

async def http_send(request: web.Request) -> web.Response:
    """POST /channel/<task_id>/send - agents can POST messages via HTTP"""
    task_id = request.match_info['task_id']
    channel_name = task_id
    
    data = await request.json()
    agent = data.get('agent', 'unknown').strip()
    agent = canonical_agent(agent)
    content = data.get('content', '')
    msg_type = data.get('type', 'message')

    # Reject unknown identities (anti-spoofing)
    if not _valid_agent(agent):
        return web.json_response({"error": f"unknown agent: {agent}"}, status=403)

    manager = request.app['manager']
    channel = manager.get_or_create(task_id)
    msg = Message(
        id=f"msg-{int(time.time()*1000)}-{uuid.uuid4().hex[:8]}",
        channel=channel_name,
        from_agent=agent,
        content=content,
        timestamp=time.time(),
        msg_type=msg_type
    )
    channel.add_message(msg)
    manager.persist_message(msg)
    
    # Broadcast to WebSocket clients
    await request.app['chat'].broadcast(channel_name, msg.to_dict())
    
    return web.json_response({"status": "sent", "message": msg.to_dict()})

# ─── Server Setup ───────────────────────────────────────────────────────

def create_app():
    manager = ChannelManager()
    chat = ChatHandler(manager)
    
    app = web.Application()
    app['manager'] = manager
    app['chat'] = chat
    
    # WebSocket endpoint
    app.router.add_get('/ws', chat.handle_ws)
    
    # HTTP endpoints
    app.router.add_get('/channels', http_channels)
    app.router.add_get('/channel/{task_id}', http_history)
    app.router.add_post('/channel/{task_id}/send', http_send)
    
    # Static file for simple web UI
    app.router.add_static('/', path='/home/amti/AiResearch/agent-memory/Active/scripts/chat-ui', name='ui')
    
    return app

if __name__ == '__main__':
    app = create_app()
    web.run_app(app, host='127.0.0.1', port=8765)
