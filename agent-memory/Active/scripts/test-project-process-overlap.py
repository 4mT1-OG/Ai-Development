#!/usr/bin/env python3
"""test-project-process-overlap.py - Test for overlap between the canonical
project process (agent-memory/References/processes/project-process.md) and
the legacy operational process (agent-memory/Active/projects/PROCESS.md).

Checks:
1. Stage sequence consistency (transition order).
2. Overlapping stage names (names present in both).
3. Project note location consistency.
4. Overlapping required terms (keywords defined in both docs).

Usage:
  python3 test-project-process-overlap.py
  python3 test-project-process-overlap.py --json
"""

import re
import sys
import json

CANONICAL = "/home/amti/AiResearch/agent-memory/References/processes/project-process.md"
LEGACY = "/home/amti/AiResearch/agent-memory/Active/projects/PROCESS.md"

STAGE_WORDS = {"proposition", "planning", "in-progress", "verification",
               "final-confirmation", "done", "completed"}

ARROW_CHAIN_RE = re.compile(r"\b([a-z][a-z-]*(?:\s*[→]\s*[a-z][a-z-]*)+)\b")
STAGE_ROW_RE = re.compile(r"\|\s*\*\*([A-Za-z][A-Za-z/-]*)\*\*")
LOC_RE = re.compile(r"agent-memory/[A-Za-z0-9_./<>-]+")
BULLET_REQ_RE = re.compile(r"^-+\s+(?:\*\*)?`?([A-Za-z_]+)`?\*?:", re.M)


def read(p):
    with open(p) as f:
        return f.read()


def norm_stage(name):
    return re.sub(r"[^a-z-]", "", name.strip().lower())


def norm_stage_label(label):
    """Normalize a stage label like 'Done/Archived' or 'In-Progress'."""
    return norm_stage(label.replace("/", "-"))


def extract_stage_sequences(text):
    """Return list of stage-name sequences found in arrow chains."""
    seqs = []
    for m in ARROW_CHAIN_RE.finditer(text):
        toks = [norm_stage(t) for t in re.split(r"\s*[→]\s*", m.group(1))]
        if all(t in STAGE_WORDS for t in toks):
            seqs.append(toks)
    return seqs


def extract_stage_names(text):
    """Stage names from **Stage** table rows and from arrow chain tokens."""
    names = set()
    for m in STAGE_ROW_RE.finditer(text):
        n = norm_stage_label(m.group(1))
        if n:
            names.add(n)
    for seq in extract_stage_sequences(text):
        names.update(seq)
    return names


def extract_locations(text):
    """Extract project-note location paths (under Active/project or Active/projects)."""
    locs = set()
    pattern = r"`?(agent-memory/(?:Active/(?:project|projects)/[A-Za-z0-9_./<>-]+))`?"
    for m in re.finditer(pattern, text):
        locs.add(m.group(1))
    return locs


def extract_required_keywords(text):
    kws = set()
    for m in BULLET_REQ_RE.finditer(text):
        kws.add(m.group(1).lower())
    return kws


def compare():
    c_text = read(CANONICAL)
    l_text = read(LEGACY)

    c_seqs = extract_stage_sequences(c_text)
    l_seqs = extract_stage_sequences(l_text)

    c_names = extract_stage_names(c_text)
    l_names = extract_stage_names(l_text)

    c_locs = extract_locations(c_text)
    l_locs = extract_locations(l_text)

    c_kw = extract_required_keywords(c_text)
    l_kw = extract_required_keywords(l_text)

    return {
        "stage_sequences": {
            "canonical": c_seqs,
            "legacy": l_seqs,
            "match": c_seqs == l_seqs,
        },
        "stage_names": {
            "canonical_only": sorted(c_names - l_names),
            "legacy_only": sorted(l_names - c_names),
            "overlap": sorted(c_names & l_names),
        },
        "locations": {
            "canonical": sorted(c_locs),
            "legacy": sorted(l_locs),
        },
        "required_keywords": {
            "canonical": sorted(c_kw),
            "legacy": sorted(l_kw),
            "overlap": sorted(c_kw & l_kw),
        },
    }


def print_results(r):
    print("=== Overlap Test: project-process.md vs agent-memory/Active/projects/PROCESS.md ===")
    print()
    print("1. Stage sequence:")
    for label in ("canonical", "legacy"):
        seqs = r["stage_sequences"][label]
        print(f"   {label}: {seqs if seqs else '(none)'}")
    print(f"   match: {r['stage_sequences']['match']}")
    print()
    print("2. Stage name overlap:")
    print(f"   canonical only: {r['stage_names']['canonical_only'] or '(none)'}")
    print(f"   legacy only: {r['stage_names']['legacy_only'] or '(none)'}")
    print(f"   overlap: {r['stage_names']['overlap'] or '(none)'}")
    print()
    print("3. Location conflict:")
    print(f"   canonical: {r['locations']['canonical'] or '(none)'}")
    print(f"   legacy: {r['locations']['legacy'] or '(none)'}")
    print(f"   (conflict = symmetric difference)")
    print(f"   conflict: {sorted(set(r['locations']['canonical']) ^ set(r['locations']['legacy'])) or '(none)'}")
    print()
    print("4. Required keyword overlap:")
    print(f"   overlap: {r['required_keywords']['overlap'] or '(none)'}")
    print(f"   canonical-only: {r['required_keywords']['canonical'] or '(none)'}")
    print(f"   legacy-only: {r['required_keywords']['legacy'] or '(none)'}")

def main():
    args = sys.argv[1:]
    r = compare()
    if "--json" in args:
        print(json.dumps(r, indent=2))
    else:
        print_results(r)
    return 0

if __name__ == "__main__":
    sys.exit(main())
