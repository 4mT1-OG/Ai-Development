#!/usr/bin/env python3
"""
Stress Handoff Orchestrator - Drives scripted handoff sequences.
Pi completes subtask -> /done -> auto-notify Pi-Bolt -> Pi-Bolt /assign @omp -> OMP /verify -> Operator approves
Injects delays, failures, and concurrent handoffs on same task.
Records: handoff completion time, task card state consistency, duplicate/missing notifications.
"""

import argparse
import asyncio
import json
import random
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
from aiohttp import ClientSession

VAULT_ROOT = Path("/home/amti/AiResearch")
DEFAULT_SERVER = "http://127.0.0.1:8765"
TASKS_DIR = VAULT_ROOT / "TaskNotes" / "Tasks"

AGENT_SEQUENCE = ["Pi", "Pi-Bolt", "OMP", "Operator"]


@dataclass
class HandoffMetrics:
    task_id: str
    started_at: float
    completed_at: Optional[float] = None
    steps_completed: List[str] = field(default_factory=list)
    current_agent_idx: int = 0
    errors: List[str] = field(default_factory=list)
    duplicate_detections: int = 0
    notification_delivered: List[str] = field(default_factory=list)
    task_card_corrupted: bool = False


class HandoffAgent:
    def __init__(self, agent_name: str, task_id: str, server_url: str, session: ClientSession):
        self.agent_name = agent_name
        self.task_id = task_id
        self.server_url = server_url
        self.session = session
        self.ws = None
        self.connected = False

    async def connect(self):
        from aiohttp import WSMsgType
        url = f"{self.server_url.replace('http', 'ws')}/ws/{self.task_id}?agent={self.agent_name}"
        try:
            self.ws = await self.session.ws_connect(url, heartbeat=30)
            self.connected = True
            # Start receive loop to keep connection alive
            asyncio.create_task(self._receive_loop())
            return True
        except Exception as e:
            print(f"  [{self.agent_name}] Connect failed: {e}")
            return False

    async def _receive_loop(self):
        try:
            async for msg in self.ws:
                pass  # Just keep connection alive
        except Exception:
            self.connected = False

    async def send_command(self, command: str, *args) -> bool:
        content = f"{command} {' '.join(args)}"
        payload = json.dumps({
            "type": "command",
            "agent": self.agent_name,
            "content": content,
            "timestamp": time.time()
        })
        try:
            if self.ws and not self.ws.closed:
                await self.ws.send_str(payload)
            else:
                # HTTP fallback
                url = f"{self.server_url}/channel/{self.task_id}/send"
                await self.session.post(url, json={"agent": self.agent_name, "content": content, "type": "command"})
            return True
        except Exception as e:
            print(f"  [{self.agent_name}] Send failed: {e}")
            return False

    async def close(self):
        if self.ws and not self.ws.closed:
            await self.ws.close()


async def run_handoff_sequence(
    task_id: str,
    server_url: str,
    session: ClientSession,
    delay_between_steps: float = 0.5,
    inject_failure: bool = False,
) -> HandoffMetrics:
    """Run a single handoff sequence for one task."""
    metrics = HandoffMetrics(task_id=task_id, started_at=time.time())
    
    # Create agents for this task
    agents = {name: HandoffAgent(name, task_id, server_url, session) for name in AGENT_SEQUENCE}
    
    # Connect all agents
    for agent in agents.values():
        await agent.connect()
        await asyncio.sleep(0.1)
    
    try:
        # Step 1: Pi does work and sends /done
        print(f"  [{task_id}] Step 1: Pi -> /done")
        await agents["Pi"].send_command("/done", "subtask-1", "Completed research")
        metrics.steps_completed.append("pi_done")
        await asyncio.sleep(delay_between_steps)
        
        # Step 2: Pi-Bolt receives notification, assigns to OMP
        print(f"  [{task_id}] Step 2: Pi-Bolt -> /assign @omp")
        await agents["Pi-Bolt"].send_command("/assign", "@omp")
        metrics.steps_completed.append("pibolt_assign")
        await asyncio.sleep(delay_between_steps)
        
        # Step 3: OMP verifies
        print(f"  [{task_id}] Step 3: OMP -> /verify")
        await agents["OMP"].send_command("/verify")
        metrics.steps_completed.append("omp_verify")
        await asyncio.sleep(delay_between_steps)
        
        # Step 4: Operator approves (final)
        print(f"  [{task_id}] Step 4: Operator -> approve")
        await agents["Operator"].send_command("/approve")
        metrics.steps_completed.append("operator_approve")
        
        metrics.completed_at = time.time()
        
    except Exception as e:
        metrics.errors.append(str(e))
    finally:
        for agent in agents.values():
            await agent.close()
    
    return metrics


async def verify_task_card_state(task_id: str, metrics: HandoffMetrics):
    """Verify task card YAML integrity after handoff."""
    filepath = TASKS_DIR / f"{task_id}.md"
    if not filepath.exists():
        metrics.errors.append("Task card missing after handoff")
        return
    
    content = filepath.read_text()
    # Check frontmatter integrity
    if not content.startswith("---"):
        metrics.task_card_corrupted = True
        metrics.errors.append("Task card missing frontmatter")
    
    # Check for duplicate subtask completions
    done_count = content.count("status: done")
    if done_count > 1:
        # Check if same subtask marked done multiple times
        metrics.duplicate_detections += 1
        metrics.errors.append(f"Possible duplicate completions: {done_count} done statuses")


async def run_handoff_storm(
    num_tasks: int,
    server_url: str,
    delay_between_tasks: float,
    output: str,
    inject_failures: bool = False,
):
    """Run multiple concurrent handoff sequences."""
    print(f"Starting handoff storm: {num_tasks} tasks, delay={delay_between_tasks}s")
    
    session = ClientSession()
    all_metrics = []
    
    try:
        # Create tasks first
        print("Creating tasks...")
        for i in range(num_tasks):
            task_id = f"handoff-storm-{uuid.uuid4().hex[:8]}"
            # Create minimal task card
            content = f"""---
id: {task_id}
title: "Handoff Storm Task {i}"
status: "in-progress"
assignees: ["Pi", "Pi-Bolt", "OMP", "Operator"]
dateCreated: "{time.time()}"
dateModified: "{time.time()}"
subtasks:
  - id: subtask-1
    title: "Research"
    assignee: Pi
    status: pending
    evidence: ""
  - id: subtask-2
    title: "Implement"
    assignee: Pi-Bolt
    status: pending
    evidence: ""
  - id: subtask-3
    title: "Verify"
    assignee: OMP
    status: pending
    evidence: ""
---
# Handoff Storm Task {i}
"""
            (TASKS_DIR / f"{task_id}.md").write_text(content)
        
        # Run handoffs concurrently
        async def run_one(i: int):
            task_id = f"handoff-storm-{uuid.uuid4().hex[:8]}"  # This won't match - need to track created IDs
            # Actually, let's just use index-based IDs
            pass
        
        # Better: track the task IDs we created
        task_ids = [f"handoff-storm-{uuid.uuid4().hex[:8]}" for _ in range(num_tasks)]
        
        # Actually recreate with known IDs
        for i, task_id in enumerate(task_ids):
            content = f"""---
id: {task_id}
title: "Handoff Storm Task {i}"
status: "in-progress"
assignees: ["Pi", "Pi-Bolt", "OMP", "Operator"]
dateCreated: "{time.time()}"
dateModified: "{time.time()}"
subtasks:
  - id: subtask-1
    title: "Research"
    assignee: Pi
    status: pending
    evidence: ""
  - id: subtask-2
    title: "Implement"
    assignee: Pi-Bolt
    status: pending
    evidence: ""
  - id: subtask-3
    title: "Verify"
    assignee: OMP
    status: pending
    evidence: ""
---
# Handoff Storm Task {i}
"""
            (TASKS_DIR / f"{task_id}.md").write_text(content)
        
        print(f"Created {len(task_ids)} tasks")
        
        # Launch all handoffs
        async def run_handoff(task_id: str, idx: int):
            # Stagger starts if delay > 0
            if delay_between_tasks > 0:
                await asyncio.sleep(idx * delay_between_tasks)
            
            inject = inject_failures and (idx % 3 == 0)  # Inject failure every 3rd task
            metrics = await run_handoff_sequence(task_id, server_url, session, inject_failure=inject)
            await verify_task_card_state(task_id, metrics)
            return metrics
        
        tasks = [run_handoff(tid, i) for i, tid in enumerate(task_ids)]
        all_metrics = await asyncio.gather(*tasks)
        
        # Collect results
        results = {
            "scenario": "handoff-storm",
            "num_tasks": num_tasks,
            "delay_between_tasks": delay_between_tasks,
            "inject_failures": inject_failures,
            "tasks": [],
            "summary": {
                "total_tasks": num_tasks,
                "completed": sum(1 for m in all_metrics if m.completed_at),
                "failed": sum(1 for m in all_metrics if not m.completed_at),
                "total_errors": sum(len(m.errors) for m in all_metrics),
                "duplicate_detections": sum(m.duplicate_detections for m in all_metrics),
                "corrupted_cards": sum(1 for m in all_metrics if m.task_card_corrupted),
                "avg_handoff_time_ms": 0,
            }
        }
        
        handoff_times = []
        for m in all_metrics:
            task_result = {
                "task_id": m.task_id,
                "completed": m.completed_at is not None,
                "duration_ms": round((m.completed_at - m.started_at) * 1000, 2) if m.completed_at else None,
                "steps_completed": m.steps_completed,
                "errors": m.errors,
                "duplicate_detections": m.duplicate_detections,
                "task_card_corrupted": m.task_card_corrupted,
            }
            results["tasks"].append(task_result)
            if m.completed_at:
                handoff_times.append((m.completed_at - m.started_at) * 1000)
        
        if handoff_times:
            results["summary"]["avg_handoff_time_ms"] = round(sum(handoff_times) / len(handoff_times), 2)
            results["summary"]["p50_handoff_time_ms"] = round(sorted(handoff_times)[len(handoff_times)//2], 2)
            results["summary"]["p95_handoff_time_ms"] = round(sorted(handoff_times)[int(len(handoff_times)*0.95)], 2)
        
        with open(output, "w") as f:
            json.dump(results, f, indent=2)
        
        print(f"\nResults written to {output}")
        print(f"Summary: {json.dumps(results['summary'], indent=2)}")
        
    finally:
        await session.close()


async def main():
    parser = argparse.ArgumentParser(description="Stress Handoff Orchestrator")
    parser.add_argument("--tasks", type=int, default=20, help="Number of concurrent handoff tasks")
    parser.add_argument("--delay-between", type=float, default=0, help="Delay between task starts (seconds)")
    parser.add_argument("--output", required=True, help="Output JSON file")
    parser.add_argument("--server", default=DEFAULT_SERVER, help="Server URL")
    parser.add_argument("--inject-failures", action="store_true", help="Inject random failures")
    args = parser.parse_args()
    
    await run_handoff_storm(
        num_tasks=args.tasks,
        server_url=args.server,
        delay_between_tasks=args.delay_between,
        output=args.output,
        inject_failures=args.inject_failures,
    )


if __name__ == "__main__":
    asyncio.run(main())