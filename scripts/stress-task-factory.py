#!/usr/bin/env python3
"""
Stress Task Factory - Creates temporary task cards for stress testing.
Each task has 3-5 subtasks assigned to different agents (Pi, Pi-Bolt, OMP).
Cleans up on test completion.
"""

import argparse
import uuid
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

VAULT_ROOT = Path("/home/amti/AiResearch")
TASKS_DIR = VAULT_ROOT / "TaskNotes" / "Tasks"

AGENT_TYPES = ["Pi", "Pi-Bolt", "OMP"]
SUBTASK_TEMPLATES = [
    "Research and analyze {topic}",
    "Implement {component}",
    "Test and validate {feature}",
    "Document {area}",
    "Review and approve {deliverable}",
]


def generate_task_id() -> str:
    return f"stress-{uuid.uuid4().hex[:12]}"


def create_task_card(task_id: str, num_subtasks: int = 4) -> str:
    """Create a task card markdown with frontmatter and subtasks."""
    title = f"Stress Test Task {task_id}"
    now = datetime.now().isoformat()
    
    subtasks = []
    for i in range(num_subtasks):
        agent = AGENT_TYPES[i % len(AGENT_TYPES)]
        template = SUBTASK_TEMPLATES[i % len(SUBTASK_TEMPLATES)]
        subtasks.append({
            "id": f"subtask-{i+1}",
            "title": template.format(
                topic=f"topic-{i}",
                component=f"component-{i}",
                feature=f"feature-{i}",
                area=f"area-{i}",
                deliverable=f"deliverable-{i}",
            ),
            "assignee": agent,
            "status": "pending",
            "evidence": "",
        })
    
    # Build frontmatter
    frontmatter = f"""---
id: {task_id}
title: "{title}"
status: "in-progress"
assignees: {AGENT_TYPES}
dateCreated: "{now}"
dateModified: "{now}"
subtasks:
"""
    for st in subtasks:
        frontmatter += f"  - id: {st['id']}\n"
        frontmatter += f"    title: \"{st['title']}\"\n"
        frontmatter += f"    assignee: {st['assignee']}\n"
        frontmatter += f"    status: {st['status']}\n"
        frontmatter += f"    evidence: \"\"\n"
    
    frontmatter += "---\n\n"
    
    # Build body
    body = f"# {title}\n\n"
    body += "## Subtasks\n\n"
    for st in subtasks:
        body += f"- [{st['id']}] {st['title']} (assignee: {st['assignee']}, status: {st['status']})\n"
    
    body += "\n---\n*Auto-generated for stress testing*\n"
    
    return frontmatter + body


def create_tasks(count: int, subtasks_per_task: int = 4) -> List[str]:
    """Create multiple task cards and return their IDs."""
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    task_ids = []
    
    for _ in range(count):
        task_id = generate_task_id()
        content = create_task_card(task_id, subtasks_per_task)
        filepath = TASKS_DIR / f"{task_id}.md"
        filepath.write_text(content)
        task_ids.append(task_id)
        print(f"Created task: {task_id} with {subtasks_per_task} subtasks")
    
    return task_ids


def cleanup_tasks(task_ids: List[str]):
    """Remove task cards created for stress testing."""
    removed = 0
    for task_id in task_ids:
        filepath = TASKS_DIR / f"{task_id}.md"
        if filepath.exists():
            filepath.unlink()
            removed += 1
            print(f"Removed: {task_id}")
        else:
            print(f"Not found: {task_id}")
    print(f"Cleaned up {removed} task(s)")


def list_stress_tasks() -> List[str]:
    """List all stress test task IDs."""
    tasks = []
    for f in TASKS_DIR.glob("stress-*.md"):
        tasks.append(f.stem)
    return tasks


def main():
    parser = argparse.ArgumentParser(description="Stress Task Factory")
    parser.add_argument("--create", type=int, help="Number of tasks to create")
    parser.add_argument("--subtasks", type=int, default=4, help="Subtasks per task (3-5)")
    parser.add_argument("--cleanup", action="store_true", help="Clean up all stress tasks")
    parser.add_argument("--list", action="store_true", help="List existing stress tasks")
    parser.add_argument("--task-ids", nargs="+", help="Specific task IDs to clean up")
    
    args = parser.parse_args()
    
    if args.list:
        tasks = list_stress_tasks()
        print(f"Found {len(tasks)} stress tasks:")
        for t in tasks:
            print(f"  {t}")
        return
    
    if args.cleanup:
        if args.task_ids:
            cleanup_tasks(args.task_ids)
        else:
            tasks = list_stress_tasks()
            cleanup_tasks(tasks)
        return
    
    if args.create:
        if args.subtasks < 3 or args.subtasks > 5:
            print("Subtasks must be between 3 and 5")
            return
        task_ids = create_tasks(args.create, args.subtasks)
        print(f"\nCreated {len(task_ids)} tasks:")
        for tid in task_ids:
            print(f"  {tid}")
        # Save task IDs for later cleanup
        (VAULT_ROOT / "TaskNotes" / "Messages" / "stress-task-ids.json").write_text(
            json.dumps(task_ids, indent=2)
        )
        return
    
    parser.print_help()


if __name__ == "__main__":
    import json
    main()