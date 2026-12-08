#!/usr/bin/env bash
""":"
# pi-kanban-scanner.sh - Pi-side Kanban pickup scan (AiResearch vault)
#
# Polyglot launcher: this file runs as bash (trampoline to python3) or python3
# directly. All three invocations are valid:
#   ./pi-kanban-scanner.sh          bash pi-kanban-scanner.sh          python3 pi-kanban-scanner.sh
exec python3 "$0" "$@"
":"""
#!/usr/bin/env python3
"""pi-kanban-scanner -- Pi-side Kanban pickup scan.

Scans the AiResearch Kanban board for work routed to the Pi agent, per
kanban-process v3.0 (agent-memory/Processes/kanban-process.md):

  1. Task cards with next_agent = Pi, or Pi in assignees (actionable statuses)
  2. Message-board threads addressed to Pi (TaskNotes/Messages/messages.db),
     cross-checked against the card's own status (dual-tracking drift)
  3. Silent reassignments: cards whose Pi ownership was removed in the
     uncommitted git diff (the kanban-process section 12 weak spot:
     "owner/evidence not mechanical")

Read-only: this scanner never writes cards or messages. It reports what needs
pickup; acting on items is the agent's job (post /done, /blocked, /status per
the message-board protocol).

Usage:
  pi-kanban-scanner.sh [--json] [--threads] [--help]

Exit codes:
  0  scan completed (items may or may not be found)
  2  usage error
"""

import json
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

VAULT = Path("/home/amti/AiResearch")
TASKS_DIR = VAULT / "TaskNotes" / "Tasks"
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"

# kanban-process v3.0 section 1: canonical status flow.
ACTIONABLE = {"proposition", "planning", "in-progress", "verification", "final-confirmation"}
STATUS_RANK = {"proposition": 0, "planning": 1, "in-progress": 2,
               "verification": 3, "final-confirmation": 4, "done": 5}


def log(msg="", ts=True):
    stamp = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] " if ts else ""
    print(f"{stamp}{msg}", flush=True)


def parse_card(path):
    """Minimal frontmatter reader (no PyYAML dependency in vault)."""
    text = path.read_text()
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    fields = {}
    if not m:
        return fields
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^(\w+):\s*(.*)$", line)
        if km and not line.startswith((" ", "\t", "-")):
            key, val = km.group(1), km.group(2).strip()
            if val.startswith("- "):  # inline list item: key: - value
                fields[key] = [val[2:].strip()]
            elif val == "":  # block list follows on indented "- item" lines
                fields[key] = []
            else:
                fields[key] = val.strip('"').strip("'")
        elif re.match(r"^\s+-\s+", line) and key:
            item = re.sub(r"^\s+-\s+", "", line).strip()
            fields.setdefault(key, [])
            if isinstance(fields[key], list):
                fields[key].append(item)
    return fields


def norm_agent(v):
    """assignees/next_agent may be str or list -> normalized comparison string."""
    if isinstance(v, list):
        return [a.strip().lower() for a in v]
    return [v.strip().lower()] if v else []


def scan_cards():
    """Cards routed to Pi (next_agent=Pi or Pi in assignees), actionable only."""
    routed, all_cards = [], []
    for f in sorted(TASKS_DIR.glob("*.md")):
        fm = parse_card(f)
        card = {
            "file": f.name,
            "id": fm.get("id", f.stem),
            "title": fm.get("title", f.stem),
            "status": fm.get("status", "?"),
            "assignees": fm.get("assignees", []),
            "next_agent": fm.get("next_agent", "?"),
        }
        all_cards.append(card)
        if card["status"] not in ACTIONABLE:
            continue
        agents = norm_agent(card["assignees"]) + norm_agent(card["next_agent"])
        if "pi" in agents:
            card["as"] = ("assignee" if "pi" in norm_agent(card["assignees"])
                          else "next")
            routed.append(card)
    return routed, all_cards


def scan_threads():
    """Message-board threads addressed to Pi + drift vs card status."""
    out = []
    if not DB_PATH.exists():
        return out
    db = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        rows = db.execute(
            "SELECT id, thread, from_agent, to_agent, status, title, created_at "
            "FROM messages ORDER BY created_at"
        ).fetchall()
    finally:
        db.close()
    threads = {}
    for mid, thread, fa, ta, st, title, ts in rows:
        # Normalize thread spelling: omp automation uses 'task-<id>' while
        # cards/older messages use '<id>' (process v4.2 says thread_id=task_id).
        key = thread[len("task-"):] if thread.startswith("task-") else thread
        th = threads.setdefault(key, {"messages": [], "to_pi": 0, "pi_replies": 0,
                                     "aliases": set()})
        th["aliases"].add(thread)
        th["messages"].append({"id": mid, "from": fa, "to": ta,
                               "status": st, "title": title, "at": ts})
        if ta == "Pi":
            th["to_pi"] += 1
        if fa == "Pi":
            th["pi_replies"] += 1
    cards = {c["id"]: c for c in scan_cards()[1]}
    for thread, th in threads.items():
        if th["to_pi"] == 0:
            continue  # thread never addressed to Pi
        last = th["messages"][-1]
        card = cards.get(thread)
        card_status = card["status"] if card else None
        # Pi was assigned but never replied (assignment is latest to-Pi message)
        awaiting_pi = (last["to"] == "Pi" and th["pi_replies"] == 0)
        drift = None
        if card and card_status in STATUS_RANK and last["status"] in STATUS_RANK:
            if STATUS_RANK[last["status"]] > STATUS_RANK[card_status]:
                drift = f"thread={last['status']} > card={card_status}"
            elif STATUS_RANK[last["status"]] < STATUS_RANK[card_status] - 1:
                drift = f"thread={last['status']} < card={card_status}"
        out.append({
            "thread": thread,
            "messages": th["messages"],
            "aliases": sorted(th["aliases"]),
            "to_pi": th["to_pi"],
            "pi_replies": th["pi_replies"],
            "last": last,
            "card_status": card_status,
            "awaiting_pi": awaiting_pi,
            "drift": drift,
        })
    return out


def scan_reassignments():
    """Cards whose Pi ownership was removed in uncommitted git changes.

    Catches the silent-reassignment weak spot (kanban-process section 12).
    Only meaningful while the ownership change is still uncommitted.
    """
    try:
        diff = subprocess.run(
            ["git", "-C", str(VAULT), "diff", "--unified=0", "--",
             "TaskNotes/Tasks/"],
            capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return []
    out, path = [], None
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            path = line[len("+++ b/"):]
        elif line.startswith("-") and path:
            old = line[1:]
            if re.match(r"^(owner|assignees|next_agent)\s*:\s*", old):
                value_tokens = re.split(r"[,\s]+", old.split(":", 1)[1].strip().lower())
                # 'pi' as a whole agent name only - never 'pi-bolt'
                if "pi" in value_tokens:
                    out.append({"file": path, "removed_field": old.strip()})
    # de-duplicate per file
    seen, uniq = set(), []
    for r in out:
        if r["file"] not in seen:
            seen.add(r["file"])
            uniq.append(r)
    return uniq


def main(argv):
    json_mode = "--json" in argv
    show_threads = "--threads" in argv
    if any(a in ("-h", "--help") for a in argv) or any(
            a.startswith("-") and a not in ("--json", "--threads") for a in argv):
        print(__doc__)
        return 0 if any(a in ("-h", "--help") for a in argv) else 2

    routed, _ = scan_cards()
    threads = scan_threads()
    reassign = scan_reassignments()

    if json_mode:
        print(json.dumps({
            "routed_cards": routed,
            "pi_threads": threads,
            "reassigned_away": reassign,
            "pickup_needed": [c["id"] for c in routed] + [
                t["thread"] for t in threads if t["awaiting_pi"]],
        }, indent=2, default=str))
        return 0

    log("Pi Kanban Scanner started (read-only, v4.2 schema)")
    log()
    log(f"[1] CARDS ROUTED TO PI (next_agent=Pi / assignees=Pi, actionable) - {len(routed)}")
    for c in routed:
        log(f"    {c['id']} | {c['title']} | {c['status']} | "
            f"as={c['as']} next={c['next_agent']} assignees={c['assignees']}")
    log()
    log(f"[2] MESSAGE THREADS TO PI - {len(threads)}")
    for t in threads:
        last = t["last"]
        flag = " <-- AWAITING PI" if t["awaiting_pi"] else ""
        drift = f" DRIFT[{t['drift']}]" if t["drift"] else ""
        alias = (f" ALIAS[{','.join(a for a in t['aliases'] if a != t['thread'])}]"
                 if len(t["aliases"]) > 1 else "")
        log(f"    {t['thread']} | last={last['status']} by {last['from']}->{last['to']}"
            f" ({last['title']}) | card={t['card_status']} | "
            f"to_pi={t['to_pi']} pi_replies={t['pi_replies']}{flag}{drift}{alias}")
        if show_threads:
            for m in t["messages"]:
                log(f"        - {m['at']} {m['from']}->{m['to']} [{m['status']}] {m['title']}")
    log()
    log(f"[3] SILENT REASSIGNMENTS (Pi ownership removed, uncommitted) - {len(reassign)}")
    for r in reassign:
        log(f"    {r['file']} | removed: {r['removed_field']}")
    log()
    pickup = [c["id"] for c in routed] + [t["thread"] for t in threads if t["awaiting_pi"]]
    log(f"SUMMARY: pickup_needed={len(pickup)} drift={sum(1 for t in threads if t['drift'])} "
        f"reassigned={len(reassign)} | cards={len(pickup)}")
    log("Pi Kanban Scanner completed (no writes performed)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))