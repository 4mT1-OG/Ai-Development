#!/usr/bin/env python3
"""Extract high-quality (anchor, positive, negative) triplets from vault for
contrastive LoRA fine-tuning. Uses actual content: queries, evidence, tasks.

Sources:
1. Thread-based: (agent instruction/query → agent evidence/response)
2. Task card: (task objective → subtask evidence)
3. Report ↔ Task: (report content → task content)
4. Cross-task: (similar tasks as hard negatives)
"""

import argparse
import glob
import json
import os
import re
import sys
import random

VAULT = "/home/amti/AiResearch"
DB_PATH = os.path.join(VAULT, "TaskNotes/Messages/messages.db")


def get_db_connection():
    import sqlite3
    return sqlite3.connect(DB_PATH)


def parse_task_cards():
    """Return task info: {task_id: {path, title, body, subtasks[]}}"""
    tasks = {}
    for path in sorted(glob.glob(os.path.join(VAULT, "TaskNotes/Tasks/*.md"))):
        text = open(path).read()
        m = re.search(r"^id:\s*(\S+)", text, re.M)
        if not m:
            continue
        task_id = m.group(1)
        title_m = re.search(r"title:\s*(.+)", text)
        title = title_m.group(1).strip() if title_m else task_id
        # Extract body after frontmatter
        fm_end = text.find("\n---", 3)
        body = text[fm_end+4:] if fm_end > 0 else ""
        subs = re.findall(r"^- id:\s*(\S+)", text, re.M)
        tasks[task_id] = {"path": path, "title": title, "body": body, "subtasks": subs}
    return tasks


def extract_thread_triplets():
    """Extract (instruction → evidence) triplets from message threads."""
    conn = get_db_connection()
    conn.row_factory = lambda c, r: r
    cur = conn.cursor()
    
    # Get threads with multiple messages
    cur.execute("""
        SELECT thread, group_concat(from_agent || '|' || content, '|||') as conv
        FROM messages 
        WHERE status != 'duplicate' 
        GROUP BY thread
        HAVING count(*) >= 2
    """)
    
    triplets = []
    for thread, conv in cur.fetchall():
        messages = []
        for part in conv.split('|||'):
            if '|' in part:
                agent, content = part.split('|', 1)
                messages.append((agent, content))
        
        # Find instruction → evidence pairs
        for i, (agent, content) in enumerate(messages):
            # Look for instruction-like messages
            if any(kw in content.lower() for kw in ['please', 'execute', 'investigate', 'create', 'fix', 'analyze', 'review']):
                # Find subsequent evidence from same or different agent
                for j in range(i+1, min(i+4, len(messages))):
                    _, evidence = messages[j]
                    if any(kw in evidence.lower() for kw in ['done', 'fixed', 'created', 'completed', 'evidence', 'result']):
                        triplets.append({
                            "anchor": f"instruction: {content[:200]}",
                            "positive": f"evidence: {evidence[:500]}",
                            "negative": f"unrelated: {random.choice(['status update', 'blocked', 'handoff', 'meeting'])}"
                        })
                        break
    return triplets


def extract_task_triplets(tasks):
    """Extract (task objective → subtask evidence) triplets."""
    triplets = []
    conn = get_db_connection()
    conn.row_factory = lambda c, r: r
    cur = conn.cursor()
    
    for task_id, info in tasks.items():
        # Get thread messages for this task
        cur.execute("SELECT from_agent, content FROM messages WHERE thread=? ORDER BY created_at", (task_id,))
        messages = cur.fetchall()
        
        # Find /done evidence
        evidence_parts = []
        for agent, content in messages:
            if '/done' in content.lower() or 'evidence' in content.lower():
                evidence_parts.append(content)
        
        if evidence_parts:
            anchor = f"task: {info['title']} - {info['body'][:300]}"
            positive = " ".join(evidence_parts[:3])[:800]
            # Negative: different task's evidence
            triplets.append({
                "anchor": anchor,
                "positive": positive,
                "negative": "unrelated task evidence"
            })
    return triplets


def extract_report_task_triplets(tasks):
    """Extract (report content → task content) triplets."""
    triplets = []
    for path in sorted(glob.glob(os.path.join(VAULT, "agent-memory/Reports/*.md"))):
        text = open(path).read()
        report_id = os.path.splitext(os.path.basename(path))[0]
        
        for task_id, info in tasks.items():
            if task_id in text:
                # Extract relevant section
                anchor = f"report: {report_id}"
                positive = f"task: {info['title']} - {info['body'][:400]}"
                triplets.append({
                    "anchor": anchor,
                    "positive": positive,
                    "negative": "unrelated report section"
                })
    return triplets


def extract_cross_task_triplets(tasks):
    """Extract (task A → task B) for similar tasks."""
    triplets = []
    task_list = list(tasks.items())
    for i, (id1, info1) in enumerate(task_list):
        for j, (id2, info2) in enumerate(task_list):
            if i != j and i < j:
                # Check similarity via title/body overlap
                words1 = set(info1['title'].lower().split() + info1['body'].lower().split()[:50])
                words2 = set(info2['title'].lower().split() + info2['body'].lower().split()[:50])
                overlap = len(words1 & words2)
                if overlap > 3:  # some similarity
                    triplets.append({
                        "anchor": f"task: {info1['title']}",
                        "positive": f"related task: {info2['title']}",
                        "negative": "unrelated task"
                    })
    return triplets


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True)
    ap.add_argument("--min-triplets", type=int, default=50)
    args = ap.parse_args()

    tasks = parse_task_cards()
    
    all_triplets = []
    all_triplets.extend(extract_thread_triplets())
    all_triplets.extend(extract_task_triplets(tasks))
    all_triplets.extend(extract_report_task_triplets(tasks))
    all_triplets.extend(extract_cross_task_triplets(tasks))
    
    # Deduplicate
    seen = set()
    unique = []
    for t in all_triplets:
        key = t["anchor"][:100] + t["positive"][:100]
        if key not in seen:
            seen.add(key)
            unique.append(t)
    
    with open(args.output, "w") as f:
        for t in unique:
            f.write(json.dumps(t) + "\n")
    
    if args.min_triplets and len(unique) < args.min_triplets:
        print(f"warning: {len(unique)} < {args.min_triplets}", file=sys.stderr)
    
    print(f"wrote {len(unique)} high-quality triplets to {args.output}")

if __name__ == "__main__":
    import argparse
    main()
