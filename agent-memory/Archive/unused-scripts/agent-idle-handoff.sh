#!/usr/bin/env bash
""":"
# agent-idle-handoff.sh - idle-agent handoff-request manager (AiResearch board)
#
# Polyglot launcher (bash trampoline to python3):
#   ./agent-idle-handoff.sh    bash agent-idle-handoff.sh    python3 agent-idle-handoff.sh
exec python3 "$0" "$@"
":"""
#!/usr/bin/env python3
"""agent-idle-handoff -- idle-agent handoff-request manager.

Implements the operator's idle-handoff concept (2026-12-08):

  After N idle minutes (or a stale task update), find tasks actionable for an
  agent (agent is current assignee, or an explicit handoff is addressed to
  them), then ASK THE CURRENT OWNER for a structured status/handoff-readiness
  report: status, evidence, remaining work, blocker, acceptance met, intended
  next agent, handoff_ready.

  Route the response:
    ready        -> require evidence; move task to verification, assign OMP,
                    set a different next_agent, notify OMP, and only THEN notify
                    the next agent (explicit + actionable handoff only)
    still working-> record update; keep in-progress; schedule ONE later check
    blocked      -> record blocker in thread; notify OMP to decide
    no response  -> ONE reminder after timeout, then escalate to OMP once;
                    never repeated pings, never auto-reassign

  Dedup: at most ONE outstanding request per task+agent (unique request id,
  state file persists across cron runs); a response is consumed once; a recent
  response suppresses new requests for that task+agent (no ping loops). A
  next_agent value ALONE never triggers a handoff notification - only an
  explicit owner response with evidence does.

Usage:
  agent-idle-handoff.sh [--dry-run] [--status] [--json]

Env: IDLE_MINUTES=5            agent silent (no board activity) threshold
     STALE_MINUTES=30          task-update-stale threshold (card untouched)
     RESPONSE_TIMEOUT_MIN=15   wait for owner response before reminder
     REMINDER_TIMEOUT_MIN=15   wait after reminder before escalating
     CHECK_BACK_MIN=30         cooldown before re-checking a "still working" task
     MANAGER_AGENT=agent-manager   sender identity for manager messages

State: TaskNotes/Messages/idle-handoff-state.json (survives cron restarts).
Read-mostly: writes board messages, the state file, and (only on a ready
response with evidence) moves an in-progress card to verification.
"""

import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

VAULT = Path("/home/amti/AiResearch")
TASKS_DIR = VAULT / "TaskNotes" / "Tasks"
DB_PATH = VAULT / "TaskNotes" / "Messages" / "messages.db"
STATE_PATH = VAULT / "TaskNotes" / "Messages" / "idle-handoff-state.json"

IDLE_MINUTES = float(os.environ.get("IDLE_MINUTES", "5"))
STALE_MINUTES = float(os.environ.get("STALE_MINUTES", "30"))
RESPONSE_TIMEOUT_MIN = float(os.environ.get("RESPONSE_TIMEOUT_MIN", "15"))
REMINDER_TIMEOUT_MIN = float(os.environ.get("REMINDER_TIMEOUT_MIN", "15"))
CHECK_BACK_MIN = float(os.environ.get("CHECK_BACK_MIN", "30"))
MANAGER = os.environ.get("MANAGER_AGENT", "agent-manager")

ACTIONABLE = {"proposition", "planning", "in-progress", "verification"}
KNOWN_AGENTS = ("omp", "Pi", "Pi-Bolt")
RESPONSE_FIELDS = ("status", "evidence", "remaining_work", "blocker",
                   "acceptance_met", "next_agent", "handoff_ready")

DRY_RUN = False


# ---------------------------------------------------------------- board IO

def parse_card(path):
    text = path.read_text()
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    fields = {"file": path.name}
    if not m:
        return fields
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^(\w+):\s*(.*)$", line)
        if km and not line.startswith((" ", "\t", "-")):
            key, val = km.group(1), km.group(2).strip()
            if val.startswith("- "):
                fields[key] = [val[2:].strip()]
            elif val == "":
                fields[key] = []
            else:
                fields[key] = val.strip('"').strip("'")
        elif re.match(r"^\s+-\s+", line) and key:
            fields.setdefault(key, [])
            if isinstance(fields[key], list):
                fields[key].append(re.sub(r"^\s+-\s+", "", line).strip())
    return fields


def list_cards():
    return [parse_card(f) for f in sorted(TASKS_DIR.glob("*.md"))]


def load_messages():
    if not DB_PATH.exists():
        return []
    db = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        return db.execute(
            "SELECT id, thread, from_agent, to_agent, status, title, content, created_at "
            "FROM messages ORDER BY created_at").fetchall()
    finally:
        db.close()


def send_message(from_agent, to_agent, content, thread, priority="normal", title=None):
    if DRY_RUN:
        print(f"[DRY RUN] {from_agent} -> {to_agent} (thread {thread}): "
              f"{(title or content)[:80]}")
        return "dry-run"
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "agent_message_board", VAULT / "agent-memory" / "Active" / "scripts" / "agent-message-board.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.send_message(from_agent=from_agent, to_agent=to_agent, content=content,
                               thread=thread, priority=priority, title=title)


def thread_for(task_id):
    return task_id  # canonical spelling; scanner normalizes 'task-' aliases


def base_thread(thread):
    return thread[5:] if thread.startswith("task-") else thread


# ---------------------------------------------------------------- state

def load_state():
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text())
        except Exception:
            pass
    return {"requests": {}}


def save_state(state):
    if DRY_RUN:
        return
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2))


def open_request_for(state, task_id, to_agent=None):
    for rid, r in state["requests"].items():
        if (r["task_id"] == task_id and not r["closed"]
                and (to_agent is None or r["to_agent"] == to_agent)):
            return rid, r
    return None, None


def response_already_consumed(state, task_id, to_agent, message_id):
    return any(v["closed"] and v["task_id"] == task_id
               and v["to_agent"] == to_agent
               and (v.get("response") or {}).get("message_id") == message_id
               for v in state["requests"].values())


def suppressed(state, task_id, to_agent, now):
    """A closed request with a recent response blocks new requests for the same
    task+agent (prevents ping loops after working/blocked responses)."""
    for v in state["requests"].values():
        if (v["closed"] and v["task_id"] == task_id and v["to_agent"] == to_agent
                and v.get("cooldown_until", 0) > now):
            return True
    return False


# ---------------------------------------------------------------- analysis

def agent_last_activity(messages, agent):
    stamps = [m[7] for m in messages if m[2] == agent]
    return max(stamps) if stamps else None


def normalize_ts(ts_str):
    if not ts_str:
        return None
    try:
        from datetime import datetime
        return datetime.fromisoformat(ts_str.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def card_age_minutes(card, now):
    ts = normalize_ts(card.get("dateModified"))
    return (now - ts) / 60 if ts else float("inf")


def thread_messages(messages, task_id):
    return [m for m in messages if base_thread(m[1]) == task_id]


def classification_of(text):
    """Classify an owner response: ready / working / blocked + parsed fields."""
    fields, lines = {}, text.splitlines()
    for line in lines:
        km = re.match(r"^\s*(?:\d+\)\s*)?(\w+)\s*:\s*(.*)$", line.strip())
        if km and km.group(1).lower() in RESPONSE_FIELDS:
            fields[km.group(1).lower()] = km.group(2).strip()
    low = text.lower()
    if "/blocked" in low or (fields.get("blocker", "none").lower() not in ("", "none")):
        kind = "blocked"
    elif ("/done" in low or re.search(r"(?m)^\s*done\b", low)
          or fields.get("handoff_ready", "").lower().startswith("y")):
        kind = "ready"
    elif (fields or any(k in low for k in ("working", "in progress", "wip",
                                            "ack", "preparing", "reviewing"))):
        kind = "working"  # automation ACKs ('Preparing handoff for X') count as working
    else:
        kind = "unknown"
    if kind == "ready" and not fields.get("evidence"):
        em = re.search(r"(?i)evidence\s*[:\s]+(?:at\s+)?(\S+)", text)
        if em:
            fields["evidence"] = em.group(1)
    return kind, fields


def actionable_for(cards, messages, agent, now):
    """Tasks where `agent` should act: current assignee, or an explicit
    handoff (message to them) with no response from them since. Either the
    agent is idle OR the task update is stale (stale alone must trigger, so a
    machine that keeps ACKing cannot fake being alive)."""
    out = []
    for card in cards:
        status = card.get("status", "")
        if status not in ACTIONABLE:
            continue
        task_id = card.get("id", card["file"])
        assignees = card.get("assignees") or []
        is_assignee = agent in assignees
        tm = thread_messages(messages, task_id)
        handoff = None
        for m in tm:
            if m[3] == agent and m[2] != agent:
                handoff = m  # latest handoff addressed to agent
        responded = any(m[2] == agent and handoff and m[7] > handoff[7] for m in tm)
        if is_assignee or (handoff and not responded):
            reasons = []
            last = agent_last_activity(messages, agent)
            idle = last is None or (now - last) / 60 >= IDLE_MINUTES
            stale = card_age_minutes(card, now) >= STALE_MINUTES
            if idle:
                reasons.append("idle")
            if stale:
                reasons.append("stale-update")
            if reasons:  # either gate suffices: a machine that keeps ACKing
                out.append((card, "+".join(reasons), handoff))  # cannot fake being alive
    return out


# ---------------------------------------------------------------- actions

def create_request(state, card, reason, now, handoff, to_agent):
    task_id = card.get("id", card["file"])
    rid = f"hr-{task_id}-{to_agent}-{int(now * 1000)}"  # agent in id: no dict collisions
    assignee = to_agent
    last_act = agent_last_activity(load_messages(), assignee)
    content = (
        f"HANDOFF REQUEST {rid} - status/readiness report needed\n\n"
        f"Task: {card.get('title', task_id)} ({task_id})\n"
        f"Status at request: {card.get('status', '?')}\n"
        f"Detected: {reason} (agent idle >= {IDLE_MINUTES:g}min or task untouched "
        f">= {STALE_MINUTES:g}min)\n"
        f"Last board activity by you: "
        f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(last_act)) if last_act else 'none on record'}\n\n"
        f"Reply in this thread with these fields (one per line):\n"
        f"  status: <current status + what is done>\n"
        f"  evidence: <path/link to artifacts>\n"
        f"  remaining_work: <what is left / 'none'>\n"
        f"  blocker: <none | exact blocker + who can unblock>\n"
        f"  acceptance_met: <yes|no|partial>\n"
        f"  next_agent: <who takes over>\n"
        f"  handoff_ready: <yes|no>\n\n"
        f"Routing: ready+evidence -> verification (OMP verifies) + next agent notified; "
        f"still working -> one later check; blocked -> OMP decides; "
        f"no response -> one reminder, then OMP escalation (no repeated pings)."
    )
    mid = send_message(MANAGER, assignee, content, thread_for(task_id),
                       priority="high", title=f"HANDOFF REQUEST {rid}: {task_id}")
    entry = {
        "task_id": task_id, "to_agent": assignee, "created_at": now,
        "requested_at_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        "reason": reason, "message_id": mid, "reminder_sent": False,
        "escalated": False, "closed": False, "outcome": None,
        "cooldown_until": 0,
    }
    if not DRY_RUN:
        state["requests"][rid] = entry
    return rid


def move_card_to_verification(card, response_fields, now):
    """Ready+evidence: in-progress -> verification, assignees=omp, different
    next_agent, Progress entry, notify OMP. Returns new frontmatter values."""
    task_id = card.get("id", card["file"])
    if card.get("status") != "in-progress":
        return None  # conservative: only auto-transition in-progress (brief's focus)
    path = TASKS_DIR / card["file"]
    text = path.read_text()
    next_agent = response_fields.get("next_agent", "Operator").strip() or "Operator"
    if next_agent.lower() == "omp":
        next_agent = "Operator"
    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))

    text = re.sub(r"(?m)^status:.*$", "status: verification", text, count=1)
    text = re.sub(r"(?m)^assignees:\n(?:  - .*\n)*", "assignees:\n  - omp\n", text, count=1)
    text = re.sub(r"(?m)^next_agent:.*$", f"next_agent: {next_agent}", text, count=1)
    text = re.sub(r"(?m)^dateModified:.*$", f"dateModified: {iso}", text, count=1)
    evidence = response_fields.get("evidence", "not stated")
    progress_line = (f"- {iso} | {MANAGER} | verification | Ready handoff "
                     f"(handoff_ready=yes, evidence: {evidence}) -> assigned OMP for "
                     f"verification, next_agent={next_agent}; next agent notified "
                     f"only after this explicit+actionable handoff | next: {next_agent}")
    if "## Progress" in text:
        text = text.replace("## Progress", f"## Progress\n{progress_line}", 1)
    else:
        text = text.rstrip() + f"\n\n## Progress\n{progress_line}\n"
    if not DRY_RUN:
        path.write_text(text)
    else:
        print(f"[DRY RUN] would move card {task_id}: status=verification, "
              f"assignees=[omp], next_agent={next_agent}")
    return {"status": "verification", "assignees": ["omp"], "next_agent": next_agent}


def notify_next_agent(card, response_fields, new_state):
    """ONLY for explicit + actionable handoffs (ready + evidence)."""
    task_id = card.get("id", card["file"])
    next_agent = new_state["next_agent"]
    if next_agent == MANAGER:
        return
    evidence = response_fields.get("evidence", "not stated")
    send_message(MANAGER, next_agent,
                 f"HANDOFF (explicit + actionable): {card.get('title', task_id)} "
                 f"({task_id})\nPrevious owner confirmed handoff_ready=yes with evidence: "
                 f"{evidence}\nRemaining work per owner: "
                 f"{response_fields.get('remaining_work', 'see thread')}\n"
                 f"Card is at verification; OMP verifies. Take over only when "
                 f"assigned on the card.",
                 thread_for(task_id), priority="high",
                 title=f"HANDOFF: {task_id} -> {next_agent}")


def process_open_requests(state, messages, cards_by_id, now, report):
    for rid, r in list(state["requests"].items()):
        if r["closed"]:
            continue
        task_id = r["task_id"]
        tm = thread_messages(messages, task_id)
        responses = [m for m in tm if m[2] == r["to_agent"] and m[7] > r["created_at"]]
        card = cards_by_id.get(task_id)
        if responses and response_already_consumed(state, task_id, r["to_agent"],
                                                   responses[-1][0]):
            r["closed"] = True  # duplicate entry (historical collision) - do not re-route
            r["outcome"] = r.get("outcome") or "duplicate-entry-suppressed"
            save_state(state)
            continue

        if responses:
            kind, fields = classification_of(responses[-1][6])
            r["response"] = {"kind": kind, "fields": fields,
                             "message_id": responses[-1][0]}
            if kind == "ready":
                if not fields.get("evidence"):
                    send_message(MANAGER, r["to_agent"],
                                 f"{rid}: handoff_ready=yes but no evidence given. "
                                 f"Add `evidence: <path>` before handoff.",
                                 thread_for(task_id), title=f"{rid}: evidence required")
                    r["outcome"] = "ready-no-evidence"
                    continue
                new = move_card_to_verification(card, fields, now) if card else None
                if new:
                    notify_next_agent(card, fields, new)
                    send_message(MANAGER, "omp",
                                 f"{rid}: owner reported ready with evidence; card moved "
                                 f"to verification, assigned to you. Evidence: "
                                 f"{fields.get('evidence')}",
                                 thread_for(task_id), priority="high",
                                 title=f"VERIFY: {task_id}")
                    r["outcome"] = "ready->verification"
                else:
                    send_message(MANAGER, "omp",
                                 f"{rid}: owner reported ready with evidence "
                                 f"({fields.get('evidence')}) but card status "
                                 f"'{card.get('status') if card else '?'}' is not "
                                 f"in-progress - please route manually.",
                                 thread_for(task_id), priority="high",
                                 title=f"ROUTE: {task_id}")
                    r["outcome"] = "ready-manual-route"
                r["closed"] = True
            elif kind == "blocked":
                r["cooldown_until"] = now + CHECK_BACK_MIN * 4 * 60  # 2h: omp resolves
                send_message(MANAGER, "omp",
                             f"{rid}: owner reports BLOCKED on {task_id}: "
                             f"{fields.get('blocker') or responses[-1][6][:200]}\n"
                             f"Remaining: {fields.get('remaining_work', '?')} | "
                             f"Acceptance: {fields.get('acceptance_met', '?')}. "
                             f"OMP to decide next action.",
                             thread_for(task_id), priority="high",
                             title=f"BLOCKED: {task_id}")
                r["outcome"] = "blocked->omp"
                r["closed"] = True
            elif kind == "working":
                r["outcome"] = "still-working"
                r["cooldown_until"] = now + CHECK_BACK_MIN * 60
                r["closed"] = True  # reopen after cooldown via cooldown check
                report.append(f"{task_id}: owner still working; next check "
                              f"{CHECK_BACK_MIN:g}min")
            else:
                r["outcome"] = "unclassified-response->omp"
                r["cooldown_until"] = now + CHECK_BACK_MIN * 4 * 60  # 2h: no re-ask loop
                send_message(MANAGER, "omp",
                             f"{rid}: response could not be classified: "
                             f"{responses[-1][6][:300]}",
                             thread_for(task_id), title=f"REVIEW: {task_id}")
                r["closed"] = True
            save_state(state)
            continue

        # no response yet
        elapsed_min = (now - r["created_at"]) / 60
        if not r["reminder_sent"] and elapsed_min >= RESPONSE_TIMEOUT_MIN:
            send_message(MANAGER, r["to_agent"],
                         f"Reminder (once): {rid} status report still outstanding "
                         f"for {task_id}. Reply with the requested fields, or state "
                         f"your blocker. No further reminders; OMP escalation follows.",
                         thread_for(task_id), priority="high",
                         title=f"REMINDER: {rid}")
            r["reminder_sent"] = True
            save_state(state)
            report.append(f"{task_id}: reminder sent to {r['to_agent']}")
        elif (r["reminder_sent"] and not r["escalated"]
                and elapsed_min >= RESPONSE_TIMEOUT_MIN + REMINDER_TIMEOUT_MIN):
            send_message(MANAGER, "omp",
                         f"ESCALATION: {rid} - no status response from "
                         f"{r['to_agent']} for {task_id} after reminder "
                         f"(+{REMINDER_TIMEOUT_MIN:g}min). Decision needed: keep, "
                         f"reassign, or close. (No automatic reassignment.)",
                         thread_for(task_id), priority="high",
                         title=f"ESCALATION: no response {task_id}")
            r["escalated"] = True
            save_state(state)
            report.append(f"{task_id}: escalated to omp (no response)")


def reopen_cooldowns(state, now):
    for r in state["requests"].values():
        if (r["closed"] and r.get("outcome") == "still-working"
                and r.get("cooldown_until", 0) and now >= r["cooldown_until"]):
            r["closed"] = False
            r["outcome"] = None
            r["reminder_sent"] = False


# ---------------------------------------------------------------- main

def main(argv):
    global DRY_RUN
    DRY_RUN = "--dry-run" in argv
    show_status = "--status" in argv
    json_mode = "--json" in argv
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    bad = [a for a in argv if a.startswith("-") and a not in
           ("--dry-run", "--status", "--json", "--help")]
    if bad:
        print(f"unknown flags: {bad}\n{__doc__}", file=sys.stderr)
        return 2

    now = time.time()
    state = load_state()
    messages = load_messages()
    cards = list_cards()
    cards_by_id = {c.get("id", c["file"]): c for c in cards}
    report = []

    if show_status:
        open_r = {rid: r for rid, r in state["requests"].items() if not r["closed"]}
        print(json.dumps({"open_requests": open_r,
                          "closed": {k: v.get("outcome") for k, v in
                                     state["requests"].items() if v["closed"]}},
                         indent=2, default=str))
        return 0

    reopen_cooldowns(state, now)
    process_open_requests(state, messages, cards_by_id, now, report)
    save_state(state)

    created = []
    for agent in KNOWN_AGENTS:
        for card, reason, handoff in actionable_for(cards, messages, agent, now):
            task_id = card.get("id", card["file"])
            rid, existing = open_request_for(state, task_id, agent)
            if existing:
                continue  # dedup: one outstanding request per task+agent
            if suppressed(state, task_id, agent, now):
                report.append(f"{task_id} -> {agent}: suppressed (recent response, "
                              f"cooldown active)")
                continue
            rid = create_request(state, card, reason, now, handoff, to_agent=agent)
            created.append(f"{task_id} -> {agent} ({reason})")
            save_state(state)
    report.extend(created)

    if json_mode:
        print(json.dumps({"requests_created": created, "notes": report,
                          "open": {k: v["task_id"] for k, v in
                                   state["requests"].items() if not v["closed"]}},
                         indent=2))
        return 0
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
    print(f"[{ts}] agent-idle-handoff: requests_created={len(created)}")
    for c in created:
        print(f"  + {c}")
    for n in report:
        print(f"  . {n}")
    open_n = sum(1 for r in state["requests"].values() if not r["closed"])
    print(f"[{ts}] open requests: {open_n} (state: {STATE_PATH.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))