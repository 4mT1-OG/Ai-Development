#!/usr/bin/env python3
"""
Stress Test Harness for Message Channel Server.
Spawns concurrent agent WS clients, sends messages/commands at configurable rates,
tracks latency, delivery success, reconnection events.
"""

import argparse
import asyncio
import json
import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Optional
from aiohttp import ClientSession, WSMsgType, ClientWebSocketResponse
from pathlib import Path

VAULT_ROOT = Path("/home/amti/AiResearch")
DEFAULT_SERVER = "http://127.0.0.1:8765"
AGENT_TYPES = ["Pi", "Pi-Bolt", "OMP", "Operator"]


@dataclass
class AgentMetrics:
    agent_id: str
    task_id: str
    messages_sent: int = 0
    messages_received: int = 0
    commands_sent: int = 0
    commands_acked: int = 0
    latencies_ms: list = field(default_factory=list)
    reconnects: int = 0
    http_fallbacks: int = 0
    errors: list = field(default_factory=list)
    connect_time: float = 0
    first_message_latency_ms: Optional[float] = None


@dataclass
class TestConfig:
    scenario: str
    channels: int
    agents_per_channel: int
    rate: float  # messages per second per agent
    duration: int  # seconds
    output: str
    server_url: str = DEFAULT_SERVER


class StressAgent:
    def __init__(self, agent_id: str, task_id: str, config: TestConfig, session: ClientSession):
        self.agent_id = agent_id
        self.task_id = task_id
        self.config = config
        self.session = session
        self.ws: Optional[ClientWebSocketResponse] = None
        self.metrics = AgentMetrics(agent_id, task_id)
        self.running = False
        self.message_counter = 0
        self._send_task: Optional[asyncio.Task] = None
        self._recv_task: Optional[asyncio.Task] = None

    async def connect(self):
        url = f"{self.config.server_url.replace('http', 'ws')}/ws/{self.task_id}?agent={self.agent_id}"
        start = time.perf_counter()
        try:
            self.ws = await self.session.ws_connect(url, heartbeat=30)
            self.metrics.connect_time = (time.perf_counter() - start) * 1000
            self.running = True
            self._recv_task = asyncio.create_task(self._receive_loop())
            return True
        except Exception as e:
            self.metrics.errors.append(f"connect: {e}")
            return await self._http_fallback_connect()

    async def _http_fallback_connect(self):
        self.metrics.http_fallbacks += 1
        self.metrics.reconnects += 1
        self.running = True
        return True

    async def _receive_loop(self):
        try:
            async for msg in self.ws:
                if msg.type == WSMsgType.TEXT:
                    self.metrics.messages_received += 1
                    # Could parse latency from server timestamp if available
                elif msg.type == WSMsgType.ERROR:
                    self.metrics.errors.append(f"ws error: {self.ws.exception()}")
                    break
        except asyncio.CancelledError:
            pass
        except Exception as e:
            self.metrics.errors.append(f"receive: {e}")
        finally:
            self.running = False

    async def send_message(self, content: str, msg_type: str = "message") -> bool:
        if self.ws and not self.ws.closed:
            try:
                start = time.perf_counter()
                payload = json.dumps({
                    "type": msg_type,
                    "agent": self.agent_id,
                    "content": content,
                    "timestamp": time.time()
                })
                await self.ws.send_str(payload)
                latency = (time.perf_counter() - start) * 1000
                self.metrics.latencies_ms.append(latency)
                if msg_type == "command":
                    self.metrics.commands_sent += 1
                else:
                    self.metrics.messages_sent += 1
                return True
            except Exception as e:
                self.metrics.errors.append(f"ws send: {e}")
                return await self._http_send(content, msg_type)
        else:
            return await self._http_send(content, msg_type)

    async def _http_send(self, content: str, msg_type: str) -> bool:
        self.metrics.http_fallbacks += 1
        url = f"{self.config.server_url}/channel/{self.task_id}/send"
        payload = {"agent": self.agent_id, "content": content, "type": msg_type}
        try:
            start = time.perf_counter()
            async with self.session.post(url, json=payload) as resp:
                await resp.json()
                latency = (time.perf_counter() - start) * 1000
                self.metrics.latencies_ms.append(latency)
                if msg_type == "command":
                    self.metrics.commands_sent += 1
                else:
                    self.metrics.messages_sent += 1
                return True
        except Exception as e:
            self.metrics.errors.append(f"http send: {e}")
            return False

    async def send_command(self, command: str, *args) -> bool:
        content = f"{command} {' '.join(args)}"
        return await self.send_message(content, msg_type="command")

    async def burst_send(self, count: int, interval_ms: float):
        for _ in range(count):
            await self.send_message(f"burst-{self.message_counter}")
            self.message_counter += 1
            await asyncio.sleep(interval_ms / 1000)

    async def run_steady(self, duration: float, rate: float):
        interval = 1.0 / rate if rate > 0 else 1.0
        end_time = time.time() + duration
        message_types = ["message", "command"]
        commands = ["/done", "/blocked", "/assign", "/verify"]
        
        while time.time() < end_time and self.running:
            msg_type = random.choices(message_types, weights=[0.7, 0.3])[0]
            if msg_type == "command":
                cmd = random.choice(commands)
                if cmd == "/assign":
                    await self.send_command(cmd, "@OMP")
                elif cmd == "/done":
                    await self.send_command(cmd, f"subtask-{random.randint(1,5)}", "evidence")
                elif cmd == "/blocked":
                    await self.send_command(cmd, "waiting on dependency")
                else:
                    await self.send_command(cmd)
            else:
                await self.send_message(f"msg-{self.message_counter}")
                self.message_counter += 1
            await asyncio.sleep(interval)

    async def close(self):
        self.running = False
        if self._send_task:
            self._send_task.cancel()
            try:
                await self._send_task
            except asyncio.CancelledError:
                pass
        if self._recv_task:
            self._recv_task.cancel()
            try:
                await self._recv_task
            except asyncio.CancelledError:
                pass
        if self.ws and not self.ws.closed:
            await self.ws.close()

    def get_summary(self) -> dict:
        latencies = self.metrics.latencies_ms
        return {
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "messages_sent": self.metrics.messages_sent,
            "messages_received": self.metrics.messages_received,
            "commands_sent": self.metrics.commands_sent,
            "commands_acked": self.metrics.commands_acked,
            "reconnects": self.metrics.reconnects,
            "http_fallbacks": self.metrics.http_fallbacks,
            "error_count": len(self.metrics.errors),
            "connect_time_ms": round(self.metrics.connect_time, 2),
            "latency_p50_ms": round(sorted(latencies)[len(latencies)//2], 2) if latencies else 0,
            "latency_p95_ms": round(sorted(latencies)[int(len(latencies)*0.95)], 2) if latencies else 0,
            "latency_p99_ms": round(sorted(latencies)[int(len(latencies)*0.99)], 2) if latencies else 0,
            "latency_avg_ms": round(sum(latencies)/len(latencies), 2) if latencies else 0,
        }


async def run_scenario(config: TestConfig) -> dict:
    print(f"Starting scenario: {config.scenario}")
    print(f"  Channels: {config.channels}, Agents/channel: {config.agents_per_channel}")
    print(f"  Rate: {config.rate} msg/s/agent, Duration: {config.duration}s")
    
    session = ClientSession()
    all_agents: list[StressAgent] = []
    
    try:
        # Create agents across channels
        for ch in range(config.channels):
            task_id = f"stress-{config.scenario}-ch{ch}-{uuid.uuid4().hex[:8]}"
            for a in range(config.agents_per_channel):
                agent_type = AGENT_TYPES[a % len(AGENT_TYPES)]
                agent_id = f"{agent_type}-{ch}-{a}"
                agent = StressAgent(agent_id, task_id, config, session)
                if await agent.connect():
                    all_agents.append(agent)
                else:
                    print(f"  Failed to connect {agent_id}")
        
        print(f"  Connected {len(all_agents)} agents")
        
        # Run scenario-specific workload
        if config.scenario == "baseline":
            await run_baseline(all_agents, config.duration, config.rate)
        elif config.scenario == "scaling":
            await run_scaling(all_agents, config.duration, config.rate)
        elif config.scenario == "agent-scaling":
            await run_agent_scaling(all_agents, config.duration)
        elif config.scenario == "mixed":
            await run_mixed(all_agents, config.duration, config.rate)
        else:
            print(f"  Unknown scenario: {config.scenario}")
        
        # Collect results
        results = {
            "scenario": config.scenario,
            "config": {
                "channels": config.channels,
                "agents_per_channel": config.agents_per_channel,
                "rate": config.rate,
                "duration": config.duration,
            },
            "agents": [a.get_summary() for a in all_agents],
            "summary": compute_summary(all_agents),
        }
        
        return results
        
    finally:
        for agent in all_agents:
            await agent.close()
        await session.close()


async def run_baseline(agents: list[StressAgent], duration: float, rate: float):
    print(f"  Running baseline for {duration}s at {rate} msg/s/agent")
    tasks = [agent.run_steady(duration, rate) for agent in agents]
    await asyncio.gather(*tasks)


async def run_scaling(agents: list[StressAgent], duration: float, rate: float):
    print(f"  Running channel scaling for {duration}s at {rate} msg/s/agent")
    tasks = [agent.run_steady(duration, rate) for agent in agents]
    await asyncio.gather(*tasks)


async def run_agent_scaling(agents: list[StressAgent], duration: float):
    print(f"  Running agent scaling (burst) for {duration}s")
    # Group by channel
    by_channel = {}
    for a in agents:
        by_channel.setdefault(a.task_id, []).append(a)
    
    async def channel_burst(channel_agents):
        # Burst: 10 messages in 100ms, then quiet
        for _ in range(int(duration / 2)):
            await asyncio.gather(*[a.burst_send(10, 10) for a in channel_agents])
            await asyncio.sleep(2)
    
    await asyncio.gather(*[channel_burst(agents) for agents in by_channel.values()])


async def run_mixed(agents: list[StressAgent], duration: float, rate: float):
    print(f"  Running mixed workload for {duration}s at {rate} msg/s/agent")
    # 70% messages, 20% commands, 10% handoffs
    tasks = [agent.run_steady(duration, rate) for agent in agents]
    await asyncio.gather(*tasks)


def compute_summary(agents: list[StressAgent]) -> dict:
    all_latencies = []
    total_sent = total_recv = total_cmds = total_fallbacks = total_reconnects = total_errors = 0
    
    for a in agents:
        all_latencies.extend(a.metrics.latencies_ms)
        total_sent += a.metrics.messages_sent + a.metrics.commands_sent
        total_recv += a.metrics.messages_received
        total_cmds += a.metrics.commands_sent
        total_fallbacks += a.metrics.http_fallbacks
        total_reconnects += a.metrics.reconnects
        total_errors += len(a.metrics.errors)
    
    latencies = sorted(all_latencies)
    n = len(latencies)
    
    return {
        "total_agents": len(agents),
        "total_messages_sent": total_sent,
        "total_messages_received": total_recv,
        "total_commands_sent": total_cmds,
        "total_http_fallbacks": total_fallbacks,
        "total_reconnects": total_reconnects,
        "total_errors": total_errors,
        "delivery_rate": round(total_recv / total_sent * 100, 2) if total_sent > 0 else 0,
        "fallback_rate": round(total_fallbacks / total_sent * 100, 2) if total_sent > 0 else 0,
        "latency_p50_ms": round(latencies[n//2], 2) if n > 0 else 0,
        "latency_p95_ms": round(latencies[int(n*0.95)], 2) if n > 0 else 0,
        "latency_p99_ms": round(latencies[int(n*0.99)], 2) if n > 0 else 0,
        "latency_avg_ms": round(sum(latencies)/n, 2) if n > 0 else 0,
    }


async def main():
    parser = argparse.ArgumentParser(description="Message Channel Stress Test Harness")
    parser.add_argument("--scenario", required=True, choices=["baseline", "scaling", "agent-scaling", "mixed"])
    parser.add_argument("--channels", type=int, default=1)
    parser.add_argument("--agents-per-channel", type=int, default=4)
    parser.add_argument("--rate", type=float, default=1.0)
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--output", required=True)
    parser.add_argument("--server", default=DEFAULT_SERVER)
    args = parser.parse_args()
    
    config = TestConfig(
        scenario=args.scenario,
        channels=args.channels,
        agents_per_channel=args.agents_per_channel,
        rate=args.rate,
        duration=args.duration,
        output=args.output,
        server_url=args.server,
    )
    
    results = await run_scenario(config)
    
    with open(config.output, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults written to {config.output}")
    print(f"Summary: {json.dumps(results['summary'], indent=2)}")


if __name__ == "__main__":
    asyncio.run(main())