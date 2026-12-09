#!/usr/bin/env python3
"""sync-canvas.py - Sync Obsidian Canvas from message board state.

Reads message board DB (messages.db) and Kanban cards, updates
.obsidian/canvas/agent-communication.canvas nodes/edges to reflect
current state: thread activity, card statuses, handoffs, escalations.

Usage:
  python3 sync-canvas.py [--dry-run] [--apply]
  --dry-run   Show what would change without writing
  --apply     Write changes to canvas file (default if neither specified)

Environment:
  DRY_RUN=1   Same as --dry-run
"""

import os
import sys
import json
import re
import time
import sqlite3
import argparse
from pathlib import Path

VAULT = Path("/home/amti/AiResearch")
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"
CANVAS_PATH = VAULT / ".obsidian" / "canvas" / "agent-communication.canvas"
TASKS_DIR = Path("/home/amti/AiResearch/TaskNotes/Tasks")

# Node IDs that represent dynamic state (updated on sync)
DYNAMIC_NODES = {
    "status-prop", "status-plan", "status-iprog", "status-verify", 
    "status-final", "status-done",
    "esc-prop", "esc-plan", "esc-iprog", "esc-verify", "esc-final",
    "msg-handover-req", "msg-handover-notif", "msg-completion", "msg-final",
    "cron-pi", "cron-pibolt", "cron-omp", "cron-operator", "cron-pibolt-30", "daemon-handover"
}

# Colors for active/inactive states
COLOR_ACTIVE = "#fbbf24"   # amber - active/alert
COLOR_INACTIVE = "#64748b" # slate - inactive
COLOR_NORMAL = {
    "status": "#22c55e",
    "escalation": "#ef4444",
    "message": "#a855f7",
    "cron": "#64748b",
    "agent": "#3b82f6",
    "command": "#f97316",
    "system": "#8b5cf6",
}

# Canonical agent names
CANONICAL_AGENTS = {
    "omp", "Pi", "Pi-Bolt", "OpenCode", "Operator", "Freebuff", "system", "agent-manager"
}

DRY_RUN = False


def load_canvas():
    """Load canvas JSON."""
    with open(CANVAS_PATH) as f:
        return json.load(f)


def save_canvas(canvas, dry_run=False):
    """Save canvas JSON."""
    if dry_run:
        print("[DRY RUN] Would write canvas changes")
        return
    with open(CANVAS_PATH, "w") as f:
        json.dump(canvas, f, indent=2)
    print(f"Canvas saved: {CANVAS_PATH}")


def load_messages():
    """Load message board state from SQLite."""
    if not DB_PATH.exists():
        return [], {}
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        # Recent messages (last 24h)
        msgs = conn.execute(
            "SELECT id, thread, from_agent, to_agent, status, title, content, created_at "
            "FROM messages WHERE created_at > ? ORDER BY created_at",
            (time.time() - 86400,)
        ).fetchall()
        
        # Thread activity summary
        threads = conn.execute(
            "SELECT thread, MAX(created_at) as last_activity, COUNT(*) as msg_count "
            "FROM messages WHERE created_at > ? GROUP BY thread",
            (time.time() - 86400,)
        ).fetchall()
        
        return msgs, {t[0]: {"last_activity": t[1], "msg_count": t[2]} for t in threads}
    finally:
        conn.close()


def load_cards():
    """Load Kanban cards."""
    import yaml
    cards = {}
    for path in Path("/home/amti/AiResearch/TaskNotes/Tasks").glob("*.md"):
        text = path.read_text()
        m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
        if not m:
            continue
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except Exception:
            continue
        if fm.get("id"):
            fm["_path"] = str(path)
            cards[fm["id"]] = fm
    return cards


def canonical_thread(thread):
    """Normalize thread ID (strip task- prefix)."""
    if thread.startswith("task-"):
        return thread[5:]
    return thread


def get_thread_state(canvas, thread_id):
    """Determine state signature for a thread."""
    # Check recent activity in message board
    # This would need message board data - simplified for now
    return None


def update_status_nodes(canvas, cards, dry_run=False):
    """Update status nodes based on card statuses."""
    status_counts = {}
    for fm in canvas["nodes"]:
        if fm["id"].startswith("status-"):
            pass  # Status nodes are static in v1; could highlight active status
    
    # Count cards per status
    status_counts = {}
    for card_id, fm in canvas.get("_cards", {}).items():
        status = fm.get("status", "unknown")
        status_counts[status] = status_counts.get(status, 0) + 1
    
    # Could highlight active status nodes here
    return canvas


def update_escalation_nodes(canvas, messages, threads, dry_run=False):
    """Update escalation nodes based on stall detection."""
    now = time.time()
    stall_thresholds = {
        "esc-prop": 600,      # 10 min
        "esc-plan": 1800,     # 30 min
        "esc-iprog": 1800,    # 30 min
        "esc-verify": 900,    # 15 min
        "esc-final": 3600,    # 60 min
    }
    
    # Group messages by thread
    thread_last = {}
    for msg in messages:
        thread = msg[1]
        ts = msg[7]
        if thread not in thread_last or ts > thread_last[thread]:
            thread_last[thread] = ts
    
    # Check each thread for stalls
    for node_id, threshold in stall_thresholds.items():
        # Simplified: would need to map threads to status
        pass
    
    return True


def update_message_nodes(canvas, messages, dry_run=False):
    """Update message type nodes based on recent handover messages."""
    # Look for handover-related messages in recent activity
    handover_types = {
        "HANDOVER REQUEST": "msg-handover-req",
        "HANDOVER NOTIFICATION": "msg-handover-notif",
        "COMPLETION HANDOVER": "msg-completion",
        "FINAL-CONFIRMATION READY": "msg-final",
    }
    
    recent_types = set()
    for msg in messages:
        title = msg[5] or ""
        for key, node_id in handover_types.items():
            if key in title:
                recent_types.add(node_id)
    
    # Update node colors to show recent activity
    for node in canvas["nodes"]:
        if node["id"] in handover_types.values():
            if node["id"] in recent_types:
                node["color"] = "#c084fc"  # lighter purple - active
            else:
                node["color"] = "#a855f7"  # normal purple
    
    return True


def update_cron_nodes(canvas, dry_run=False):
    """Update cron nodes to show last run time."""
    # Could show last run time from cron logs
    # For now, just ensure they exist
    return True


def sync_canvas(dry_run=False):
    """Main sync function."""
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] sync-canvas: starting {'(dry-run)' if dry_run else ''}")
    
    # Load data
    canvas = load_canvas()
    messages, threads = load_messages()
    cards = load_cards()
    
    # Store cards for reference
    canvas["_cards"] = {cid: fm for cid, fm in cards.items()}
    
    # Update dynamic nodes
    update_status_nodes(canvas, cards, dry_run)
    update_escalation_nodes(canvas, [], {}, dry_run)
    update_message_nodes(canvas, [], dry_run)
    update_cron_nodes(canvas, dry_run)
    
    # Save
    save_canvas(canvas, dry_run)
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] sync-canvas: completed")
    return True


def main():
    parser = argparse.ArgumentParser(description="Sync Obsidian Canvas from message board")
    parser.add_argument("--dry-run", action="store_true", help="Show changes without writing")
    parser.add_argument("--apply", action="store_true", help="Apply changes (default)")
    args = parser.parse_args()
    
    dry = args.dry_run or os.environ.get("DRY_RUN") == "1"
    if not args.apply and not args.dry_run:
        dry = True  # default to dry-run for safety
    
    return 0 if sync_canvas(dry) else 1


if __name__ == "__main__":
    sys.exit(main())