#!/usr/bin/env python3
"""message-commands - message-board command processor (DB-native).

Implements the commands card 20261208-setup-message-commands exists for,
replacing the legacy file-based process-message-commands.sh:
  /done [sub-xxx] [evidence]   mark sender's subtask done; evidence REQUIRED
                                (frozen rule: never mark done without evidence).
                                When all subtasks are done the card moves to
                                verification, assignees [omp], next_agent differs.
  /blocked [reason]            record blocker in thread + notify omp; status unchanged.
  /assign @agent               reassign sender's single subtask (agent must differ
                                from every current assignee).
  /status <status>             set card status (validated; never sets done).
  /search <query> [--tier 1|2|auto]  vector-DB top-k search across tier collections.

Card edits are indentation-agnostic frontmatter rewrites (handles both the vault's
2-space block style and PyYAML column-0 style); the body is never touched; every
action appends a ## Progress entry and posts the outcome to thread_id = task_id.
Never marks a card done: final-confirmation/done is Operator-only (kanban-process 2.4).

Usage:
  message-commands.py --thread <task_id> [--dry-run]
  message-commands.py --self-test
"""

import importlib
import importlib.util
import os
import fcntl
import tempfile
import re
import sys
import time
from pathlib import Path

VAULT = Path("/home/amti/AiResearch")
TASKS_DIR = VAULT / "TaskNotes" / "Tasks"
SCRIPTS = VAULT / "agent-memory" / "Active" / "scripts"
CHROMA_PATH = VAULT / "vectordb"

# Allow importing sibling modules (dual_tier_embedder, etc.)
sys.path.insert(0, str(SCRIPTS))

# Legacy collection names map to their tier1 collection (backward compatibility)
LEGACY_TO_TIER1 = {
    "task_cards": "task_cards_tier1",
    "message_threads": "message_threads_tier1",
    "reports": "reports_tier1",
    "archive_docs": "archive_docs_tier1",
}

STATUSES = ["proposition", "planning", "in-progress", "verification",
            "final-confirmation", "done"]
DRY = os.environ.get("DRY_RUN") == "1" or "--dry-run" in sys.argv
ORIG_KEYS = set()  # set by process_thread: frontmatter keys a card write may not drop


def top_level_keys(fm):
    return set(re.findall(r"(?m)^([A-Za-z_][\w-]*):", fm))


def guard_keys(fm):
    lost = ORIG_KEYS - top_level_keys(fm)
    if lost:
        raise RuntimeError(f"refusing card write: frontmatter keys would be lost: {sorted(lost)}")


def load_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "agent_message_board", SCRIPTS / "agent-message-board.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Task registry for cache invalidation
spec_tr = importlib.util.spec_from_file_location(
    "task_registry", SCRIPTS / "task_registry.py"
)
task_registry = importlib.util.module_from_spec(spec_tr)
spec_tr.loader.exec_module(task_registry)

mb = load_module()
# ------------------------------------------------------------------ card IO

def card_path(task_id):
    for p in sorted(TASKS_DIR.glob("*.md")):
        m = re.match(r"^---\s*\n(.*?)\n---", p.read_text(), re.DOTALL)
        if m and re.search(rf"(?m)^id:\s*{re.escape(task_id)}\s*$", m.group(1)):
            return p
    return None


def split_card(path):
    text = path.read_text()
    m = re.match(r"^(---[ \t]*\n)(.*?)(\n---[ \t]*\n)(.*)$", text, re.DOTALL)
    assert m, f"no frontmatter: {path}"
    return m.group(1), m.group(2), m.group(3), m.group(4)


def fget(fm, key):
    m = re.search(rf"(?m)^{re.escape(key)}:\s*(.*)$", fm)
    return m.group(1).strip() if m else None


def subtask_span(fm, sub_id):
    """(start, end, indent) of one subtask block; end = next '  - id:' or a
    top-level key (column-0 word) or end of frontmatter."""
    start = re.search(rf"(?m)^([ \t]*)- id:\s*{re.escape(sub_id)}\s*$", fm)
    if not start:
        return None, None, None
    indent = start.group(1)
    nxt = re.search(r"(?m)^[ \t]*- id:", fm[start.end():])
    top = re.search(r"(?m)^[A-Za-z_][\w-]*:", fm[start.end():])
    cands = [x for x in (nxt, top) if x]
    end = start.end() + min(x.start() for x in cands) if cands else len(fm)
    return start.start(), end, indent


def subtask_block(fm, sub_id):
    s, e, _ = subtask_span(fm, sub_id)
    return (None, None, None) if s is None else (s, e, fm[s:e])


def set_line(block, key, value):
    """Set 'key: value' inside a block, preserving the key's existing indent."""
    if re.search(rf"(?m)^[ \t]*{re.escape(key)}:", block):
        return re.sub(rf"(?m)^([ \t]*){re.escape(key)}:.*$",
                      lambda m: f"{m.group(1)}{key}: {value}", block, count=1)
    indent = re.match(r"^([ \t]*)", block).group(1) + "  "
    return block.rstrip("\n") + f"\n{indent}{key}: {value}\n"


def list_items(block, key):
    m = re.search(rf"(?m)^[ \t]*{re.escape(key)}:\s*\n((?:[ \t]*-[ \t]*.*\n?)+)", block)
    if not m:
        m2 = re.search(rf"(?m)^[ \t]*{re.escape(key)}:\s*\[(.*)\]", block)
        if m2:
            return [x.strip().strip("'\"") for x in m2.group(1).split(",") if x.strip()]
        return []
    return [re.sub(r"^[ \t]*-[ \t]*", "", ln).strip().strip("'\"")
            for ln in m.group(1).splitlines() if ln.strip()]


def replace_list(fm, key, items, indent="  "):
    """Replace a block or inline list under key with a block list at indent."""
    # (?m) only - never (?ms): with DOTALL the item pattern's .* swallows
    # every later key in the card (observed: replace_list destroyed the keys
    # after assignees; the ORIG_KEYS write guard caught it).
    block_pat = rf"(?m)^([ \t]*){re.escape(key)}:\s*\n(?:[ \t]*-[ \t]*.*\n?)+"
    inline_pat = rf"(?m)^([ \t]*){re.escape(key)}:\s*\[.*\]"
    new = "".join(f"{indent}- {it}\n" for it in items)
    if re.search(block_pat, fm):
        return re.sub(block_pat, lambda m: f"{m.group(1)}{key}:\n{new}", fm, count=1)
    return re.sub(inline_pat, lambda m: f"{m.group(1)}{key}:\n{new}", fm, count=1)


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _atomic_write_locked(path, content):
    """Write content to path atomically with an exclusive fcntl lock.

    Opens the target file, takes fcntl.LOCK_EX, writes to a temp file in the
    same directory, then os.replace()s it into place — so a concurrent
    reader/writer (e.g. agent-cron's set_fields) never sees a partial write
    and never loses an update.
    """
    import os as _os
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with _os.fdopen(fd, "w") as fh:
            fh.write(content)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp, path)
    except Exception:
        try:
            _os.unlink(tmp)
        except OSError:
            pass
        raise

def touch(path, fm, body):
    fm = re.sub(r"(?m)^dateModified:.*$", f"dateModified: {iso_now()}", fm, count=1)
    guard_keys(fm)
    if not DRY:
        with open(path, "r+") as fh:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                _atomic_write_locked(path, f"---\n{fm}\n---\n{body}")
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        task_registry.invalidate_cache()
    return fm


def append_progress(path, fm, body, line):
    entry = f"- {iso_now()} | {line}"
    if "## Progress" in body:
        body = body.replace("## Progress", f"## Progress\n{entry}", 1)
    else:
        body = body.rstrip() + f"\n\n## Progress\n{entry}\n"
    guard_keys(fm)
    if not DRY:
        with open(path, "r+") as fh:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                _atomic_write_locked(path, f"---\n{fm}\n---\n{body}")
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        task_registry.invalidate_cache()
    return body

# ------------------------------------------------------------------ actions


def all_subtask_ids(fm):
    return re.findall(r"(?m)^[ \t]*- id:\s*(\S+)\s*$", fm)


def subtask_owner_of(fm, sub_id):
    _, _, block = subtask_block(fm, sub_id)
    return list_items(block, "assignees") if block else []


def subtask_status_of(fm, sub_id):
    _, _, block = subtask_block(fm, sub_id)
    if not block:
        return None
    m = re.search(r"(?m)^[ \t]*status:\s*(\S+)", block)
    return m.group(1) if m else None

# ------------------------------------------------------------------ actions

def act_done(path, fm, body, task_id, sender, arg, thread):
    sub_id = None
    m = re.search(r"\b(sub-\d+)\b", arg)
    if m:
        sub_id = m.group(1)
        arg = (arg[:m.start()] + arg[m.end():]).strip()
    evidence = arg.strip()
    if not evidence:
        mb.send_message("system", sender,
                        f"/done on {task_id} rejected: evidence required (frozen rule: "
                        f"never mark done without evidence). Re-post as "
                        f"`/done [sub-xxx] <evidence: paths/results>`.",
                        thread=thread, priority="high",
                        title=f"/done rejected: {task_id}")
        return fm, body, "rejected-no-evidence"
    if sub_id is None:
        subs = [s for s in all_subtask_ids(fm) if sender in subtask_owner_of(fm, s)]
        if len(subs) != 1:
            mb.send_message("system", sender,
                            f"/done on {task_id} needs an explicit subtask id: "
                            f"your subtasks here are {subs or 'none'}.",
                            thread=thread, title=f"/done ambiguous: {task_id}")
            return fm, body, "rejected-ambiguous"
        sub_id = subs[0]
    owners = subtask_owner_of(fm, sub_id)
    if sender not in owners:
        mb.send_message("system", sender,
                        f"/done on {task_id} rejected: {sender} is not an assignee of "
                        f"{sub_id} (assignees: {owners}).",
                        thread=thread, title=f"/done not-owner: {task_id}")
        return fm, body, "rejected-not-owner"
    if subtask_status_of(fm, sub_id) == "done":
        return fm, body, "already-done"
    s, e, block = subtask_block(fm, sub_id)
    fm = fm[:s] + set_line(block, "status", "done") + fm[e:]
    fm = touch(path, fm, body)
    body = append_progress(path, fm, body,
                           f"message-commands | {sub_id} done | /done by {sender} "
                           f"evidence: {evidence[:170]}")
    subs = all_subtask_ids(fm)
    if subs and all(subtask_status_of(fm, x) == "done" for x in subs):
        fm = re.sub(r"(?m)^status:.*$", "status: verification", fm, count=1)
        fm = replace_list(fm, "assignees", ["omp"])
        if mb.canonical_agent(fget(fm, "next_agent") or "") == "omp":
            fm = re.sub(r"(?m)^next_agent:.*$", "next_agent: Operator", fm, count=1)
        fm = touch(path, fm, body)
        body = append_progress(path, fm, body,
                               "message-commands | all subtasks done -> card verification, "
                               "assignees [omp] (verify) | next: Operator")
        mb.send_message("system", "omp",
                        f"ALL SUBTASKS DONE: {task_id} moved to verification with evidence "
                        f"({evidence[:120]}). OMP to verify against acceptance criteria.",
                        thread=thread, priority="high", title=f"VERIFY: {task_id}")
        return fm, body, "done+verification"
    mb.send_message("system", "omp",
                    f"/done accepted: {task_id} {sub_id} by {sender}. Evidence: {evidence[:170]}",
                    thread=thread, priority="normal", title=f"/done: {task_id} {sub_id}")
    return fm, body, "done"


def act_blocked(path, fm, body, task_id, sender, arg, thread):
    body = append_progress(path, fm, body,
                           f"message-commands | blocked | /blocked by {sender}: "
                           f"{arg[:200] or 'no reason given'}")
    fm = touch(path, fm, body)
    mb.send_message("system", "omp",
                    f"BLOCKED: {task_id} by {sender}: {arg or 'no reason given'}. "
                    f"Status unchanged; OMP to decide next action.",
                    thread=thread, priority="high", title=f"BLOCKED: {task_id}")
    return fm, body, "blocked"


def act_assign(path, fm, body, task_id, sender, arg, thread):
    m = re.search(r"@?(\S+)", arg)
    if not m:
        mb.send_message("system", sender, "/assign needs an agent name.",
                        thread=thread, title=f"/assign invalid: {task_id}")
        return fm, body, "rejected-no-agent"
    target = mb.canonical_agent(m.group(1))
    subs = [s for s in all_subtask_ids(fm) if sender in subtask_owner_of(fm, s)]
    if len(subs) != 1:
        mb.send_message("system", sender,
                        f"/assign needs exactly one of your subtasks here; found {subs or 'none'}.",
                        thread=thread, title=f"/assign ambiguous: {task_id}")
        return fm, body, "rejected-ambiguous"
    sub_id = subs[0]
    owners = subtask_owner_of(fm, sub_id)
    if target in owners:
        return fm, body, "rejected-same-assignee"
    s, e, block = subtask_block(fm, sub_id)
    nb = replace_list(block, "assignees", [target])
    nxt = re.search(r"(?m)^[ \t]*next_agent:\s*(\S+)", nb)
    if nxt and mb.canonical_agent(nxt.group(1)) == target:
        nb = re.sub(r"(?m)^([ \t]*)next_agent:.*$",
                    lambda mm: f"{mm.group(1)}next_agent: {sender}", nb, count=1)
    fm = fm[:s] + nb + fm[e:]
    fm = touch(path, fm, body)
    body = append_progress(path, fm, body,
                           f"message-commands | {sub_id} reassigned {owners} -> [{target}] "
                           f"(/assign by {sender}); next_agent differs from assignees")
    mb.send_message("system", target,
                    f"ASSIGNED: {task_id} {sub_id} -> {target} (was {owners}). "
                    f"Execute, then post /done with evidence in this thread.",
                    thread=thread, priority="high", title=f"ASSIGN: {task_id} {sub_id}")
    return fm, body, "assigned"


def act_status(path, fm, body, task_id, sender, arg, thread):
    new = arg.strip().lower()
    if new not in STATUSES:
        mb.send_message("system", sender,
                        f"/status rejected: '{new}' not in {STATUSES}.",
                        thread=thread, title=f"/status invalid: {task_id}")
        return fm, body, "rejected-invalid"
    if new == "done":
        mb.send_message("system", sender,
                        "/status rejected: 'done' is Operator-only (kanban-process 2.4).",
                        thread=thread, title=f"/status rejected: {task_id}")
        return fm, body, "rejected-done-forbidden"
    old = fget(fm, "status")
    fm = re.sub(r"(?m)^status:.*$", f"status: {new}", fm, count=1)
    fm = touch(path, fm, body)
    body = append_progress(path, fm, body,
                           f"message-commands | card status {old} -> {new} (/status by {sender})")
    return fm, body, f"status->{new}"

FM_BLOCK = ("id: t1\nstatus: in-progress\nassignees:\n  - Pi\nnext_agent: omp\n"
            "subtasks:\n  - id: sub-001\n    title: R\n    assignees:\n      - Pi\n"
            "    next_agent: omp\n    depends_on: []\n    criteria: c\n    status: pending\n"
            "  - id: sub-002\n    title: I\n    assignees:\n      - Pi-Bolt\n"
            "    next_agent: omp\n    depends_on: []\n    criteria: c\n    status: pending\n")
FM_PLAIN = ("id: t1\nstatus: final-confirmation\nassignees:\n- omp\nnext_agent: Operator\n"
            "subtasks:\n- id: sub-001\n  title: R\n  assignees:\n  - Pi\n"
            "  next_agent: omp\n  depends_on:\n  - x\n  criteria: c\n  status: done\n"
            "- id: sub-002\n  title: I\n  assignees:\n  - Pi-Bolt\n"
            "  next_agent: omp\n  depends_on: []\n  criteria: c\n  status: done\n")
def validate_dedupe(thread, from_agent, to_agent, content):
    """Return existing msg_id if duplicate within DEDUPE_WINDOW, else None."""
    try:
        import agent_message_board as mb
    except Exception:
        mb = load_module()
    rows = mb.get_messages(thread=thread, from_agent=from_agent, to_agent=to_agent)
    now = time.time()
    for row in rows:
        if row.get("content") == content and (now - row.get("created_at", 0)) < mb.DEDUPE_WINDOW:
            return row.get("id")
    return None

def post_handoff_notification(to_agent, task_id, thread, content):
    """Wrap send_message with canonical_agent normalization (Pi-Bolt remit)."""
    to_agent = mb.canonical_agent(to_agent)
    return mb.send_message("Pi-Bolt", to_agent, content, thread=thread, priority="normal",
                           title=f"Handoff: {task_id} -> {to_agent}")

def ack_message(message_id, agent):
    """Set status to read for recipient (Pi-Bolt remit)."""
    agent = mb.canonical_agent(agent)
    mb.mark_message_read(message_id, agent)


def self_test():

    ok = fail = 0

    def check(got, want, label):
        nonlocal ok, fail
        if got == want:
            ok += 1
        else:
            fail += 1
            print(f"FAIL {label}: got {got!r} want {want!r}")

    for text, want in [
        ("/done evidence: path/a.md", ("done", "evidence: path/a.md")),
        ("blah\n/done sub-002 EVIDENCE: x.md\nmore", ("done", "sub-002 EVIDENCE: x.md")),
        ("/blocked waiting on creds", ("blocked", "waiting on creds")),
        ("/assign @Pi-Bolt", ("assign", "@Pi-Bolt")),
        ("/status verification", ("status", "verification")),
        ("/search vector db", ("search", "vector db")),
        ("no command here", None),
        ("/unknown foo", None),
    ]:
        check(parse_command(text), want, f"parse {text!r}")
    for label, fm in (("block-style", FM_BLOCK), ("column0-style", FM_PLAIN)):
        check(all_subtask_ids(fm), ["sub-001", "sub-002"], f"{label} ids")
        check(subtask_owner_of(fm, "sub-001"), ["Pi"], f"{label} owner sub-001")
        check(subtask_owner_of(fm, "sub-002"), ["Pi-Bolt"], f"{label} owner sub-002")
        check(subtask_status_of(fm, "sub-002"), "pending" if label == "block-style" else "done",
              f"{label} status sub-002")
        s, e, blk = subtask_block(fm, "sub-001")
        check(bool(re.search(r"(?m)^[ \t]*status: done$", set_line(blk, "status", "done"))),
              True, f"{label} set_line")
        check(subtask_block(fm, "sub-009"), (None, None, None), f"{label} missing block")
        indented = re.match(r"^([ \t]*)", blk).group(1)
        check(set_line(blk, "status", "done").splitlines()[-1].startswith(indented) or
              bool(re.search(r"(?m)^" + re.escape(indented) + r"status: done", set_line(blk, "status", "done"))),
              True, f"{label} indent preserved")
    fm2 = replace_list(FM_PLAIN, "assignees", ["omp"])
    check(list_items(fm2, "assignees"), ["omp"], "replace_list column0")
    fm3 = replace_list(FM_BLOCK, "assignees", ["omp"])
    check(list_items(fm3, "assignees"), ["omp"], "replace_list block")
    check(list_items(FM_BLOCK, "depends_on"), [], "empty inline list")
    print(f"self-test: {ok} passed, {fail} failed")
    return 0 if fail == 0 else 1


def act_search(sender, arg, thread):
    """Handle /search command - query ChromaDB vector store."""
    # Parse: /search <query> [--collection NAME] [--top-k N]
    # Default: search all collections, top-5
    parts = arg.split()
    if not parts:
        usage = (
            "/search usage: /search <query> [--collection NAME] [--top-k N] [--tier 1|2|auto]\n"
            "Collections: task_cards, message_threads, reports, archive_docs (legacy names map to tier 1)\n"
            "Tier: 1 (fast, 384-dim), 2 (deep, 768-dim), auto (long queries -> tier 2)\n"
            "Examples: /search \"kanban process status transitions\"\n"
            "Example: /search \"vector database config\" --collection reports --top-k 3\n"
            "Example: /search \"...long query...\" --tier 2"
        )
        mb.send_message("system", sender,
                        usage,
                        thread=thread, title="/search usage")
        return
    query = ""
    collection = None
    top_k = 5
    tier = "auto"
    i = 0
    while i < len(parts):
        if parts[i] == "--collection" and i + 1 < len(parts):
            collection = parts[i + 1]
            i += 2
        elif parts[i] == "--top-k" and i + 1 < len(parts):
            try:
                top_k = int(parts[i + 1])
            except ValueError:
                pass
            i += 2
        elif parts[i] == "--tier" and i + 1 < len(parts):
            tier = parts[i + 1]
            i += 2
        else:
            if query:
                query += " "
            query += parts[i]
            i += 1
    if not query:
        mb.send_message("system", sender,
                        "/search requires a query term",
                        thread=thread, title="/search error")
        return
    if tier not in ("1", "2", "auto"):
        usage = (
            "/search usage: /search <query> [--collection NAME] [--top-k N] [--tier 1|2|auto]\n"
            "Tier must be 1, 2, or auto"
        )
        mb.send_message("system", sender,
                        usage,
                        thread=thread, title="/search usage")
        return
    if tier == "auto":
        from dual_tier_embedder import should_use_tier2
        tier = "2" if should_use_tier2(query) else "1"
    try:
        import chromadb
        from dual_tier_embedder import embed_with_tier
        client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        if tier == "2":
            query_embedding, _ = embed_with_tier(query, force_tier2=True)
        else:
            query_embedding, _ = embed_with_tier(query, force_tier2=False)
        # Resolve collection names: legacy names map to tier1 collections
        if collection:
            if collection in LEGACY_TO_TIER1:
                collection = LEGACY_TO_TIER1[collection]
            collections = [collection]
        else:
            base_names = ["task_cards", "message_threads", "reports", "archive_docs"]
            collections = [f"{b}_tier{tier}" for b in base_names]
        all_results = []
        for coll_name in collections:
            try:
                coll = client.get_collection(coll_name)
                res = coll.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k,
                    include=["documents", "metadatas", "distances"]
                )
                for idx in range(len(res["ids"][0])):
                    score = 1.0 - res["distances"][0][idx]  # Convert distance to similarity
                    all_results.append({
                        "collection": coll_name,
                        "id": res["ids"][0][idx],
                        "document": res["documents"][0][idx],
                        "metadata": res["metadatas"][0][idx],
                        "score": score
                    })
            except Exception as e:
                print(f"  search error in {coll_name}: {e}")
        # Sort by score descending
        all_results.sort(key=lambda x: x["score"], reverse=True)
        all_results = all_results[:top_k]
        if not all_results:
            mb.send_message("system", sender,
                            f'VECTOR SEARCH: "{query}"\nNo results found.',
                            thread=thread, title=f"Search: {query[:40]}")
            return
        lines = [f'VECTOR SEARCH RESULTS: "{query}"',
                 f'Collections: {", ".join(collections)} | Top-{top_k}']
        for i, r in enumerate(all_results, 1):
            meta = r["metadata"]
            preview = r["document"][:150].replace("\n", " ")
            base = re.sub(r"_tier\d+$", "", r["collection"])
            if base == "task_cards":
                title = meta.get("title", "unknown")
                status = meta.get("status", "")
                tags = meta.get("tags", "[]")
                lines.append(f"{i}. [{r['collection']}] {r['id']} (score: {r['score']:.2f})")
                lines.append(f"   Task: {title} | status: {status}")
                lines.append(f"   Tags: {tags}")
                lines.append(f"   Preview: {preview}...")
            elif base == "message_threads":
                agents = meta.get("agents", "")
                msg_count = meta.get("msg_count", 0)
                lines.append(f"{i}. [{r['collection']}] {r['id']} (score: {r['score']:.2f})")
                lines.append(f"   Thread: {meta.get('thread_id', 'unknown')} | Agents: {agents} | Messages: {msg_count}")
                lines.append(f"   Preview: {preview}...")
            elif base == "reports":
                lines.append(f"{i}. [{r['collection']}] {r['id']} (score: {r['score']:.2f})")
                lines.append(f"   Report: {meta.get('title', 'unknown')}")
                lines.append(f"   Preview: {preview}...")
            elif base == "archive_docs":
                lines.append(f"{i}. [{r['collection']}] {r['id']} (score: {r['score']:.2f})")
                lines.append(f"   Archive: {meta.get('title', 'unknown')} | File: {meta.get('file', 'unknown')}")
                lines.append(f"   Preview: {preview}...")
            lines.append("")
        content = "\n".join(lines)
        mb.send_message("system", sender,
                        content,
                        thread=thread,
                        title=f"Search: {query[:40]}")
    except Exception as e:
        mb.send_message("system", sender,
                        f"VECTOR SEARCH ERROR: {e}",
                        thread=thread,
                        priority="high",
                        title="/search error")

def parse_command(text):
    for raw in text.splitlines():
        m = re.match(r"^\s*/(done|blocked|assign|status|search)\b\s*(.*)$", raw.strip(), re.I)
        if m:
            return m.group(1).lower(), m.group(2).strip()
    return None

def process_thread(task_id, dry=False):
    global DRY, ORIG_KEYS
    DRY = DRY or dry
    path = card_path(task_id)
    if not path:
        print(f"no card for {task_id}")
        return []
    _, fm, _, body = split_card(path)
    ORIG_KEYS = top_level_keys(fm)
    rows = mb.get_thread_messages(task_id)
    results = []
    for row in rows:
        cmd = parse_command(row.get("content") or "")
        if not cmd:
            continue
        name, arg = cmd
        sender = mb.canonical_agent(row.get("from_agent") or "")
        print(f"  {row['id']}: /{name} by {sender}: {arg[:80]}")
        if name == "search":
            act_search(sender, arg, mb.canonical_thread(task_id))
            results.append((row["id"], name, "queued"))
        else:
            fn = {"done": act_done, "blocked": act_blocked,
                  "assign": act_assign, "status": act_status}[name]
            fm, body, r = fn(path, fm, body, task_id, sender, arg,
                             mb.canonical_thread(task_id))
            results.append((row["id"], name, r))
    print(f"{'[DRY] ' if DRY else ''}processed {len(results)} command(s) on {task_id}: {results}")
    return results

def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--thread" in argv:
        process_thread(argv[argv.index("--thread") + 1])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


def post_completion_feedback(task_id: str, thread: str, outcome: str) -> dict:
    """After a task reaches done, read its thread and card, extract lessons,
    and return a feedback summary the caller can persist to a skill doc."""
    path = card_path(task_id)
    if not path:
        return {'task_id': task_id, 'feedback': 'no card found'}
    _, fm, _, body = split_card(path)
    rows = mb.get_thread_messages(thread)
    msgs = [r for r in rows if (r.get('content') or '').strip()]
    lessons = []
    failures = []
    unclear = []
    for r in msgs:
        c = (r.get('content') or '').strip()
        fa = r.get('from_agent') or '?'
        if c.startswith('/done'):
            lessons.append(f'{fa} completed work with evidence: {c[:120]}')
        elif c.startswith('/blocked'):
            failures.append(f'{fa} blocked: {c[:120]}')
        elif 'rejected' in c.lower():
            failures.append(f'rejection: {c[:120]}')
        elif 'unclear' in c.lower() or 'ambiguous' in c.lower():
            unclear.append(f'{fa}: {c[:120]}')
    # Determine which skill this task touched from card tags/projects/title
    title = (fm.get('title') or '')
    tags = fm.get('tags') or []
    projects = fm.get('projects') or []
    hint = ' | '.join([title] + [str(t) for t in tags] + [str(p) for p in projects])
    skill = _infer_skill(hint)
    return {
        'task_id': task_id,
        'thread': thread,
        'outcome': outcome,
        'skill': skill,
        'lessons': lessons,
        'failures': failures,
        'unclear': unclear,
        'message_count': len(msgs),
    }

def _infer_skill(hint: str) -> str:
    h = hint.lower()
    if 'message-commands' in h or 'message board' in h or '/done' in h:
        return 'message-commands'
    if 'agent-cron' in h or 'cron' in h:
        return 'agent-cron'
    if 'vector' in h or 'embedding' in h:
        return 'vector-sync'
    if 'kanban' in h:
        return 'kanban'
    return 'general'

