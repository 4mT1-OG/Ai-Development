---
name: Vault Review, Compression & Extraction
description: Read and understand what is already in the vault (original task, owner, outcome), review it against evidence, then compress and extract durable takeaways into one canonical note. Use when tidying finished work, summarising notes, or merging overlapping context.
---

# Vault Review, Compression & Extraction

Never summarise or rewrite vault content before you understand what the original task and outcome were. Compress only after review, and keep **one canonical entry per context**.

## When to use
- Finished work left loose notes, logs, transcripts or a report.
- Folding ephemeral detail into one authoritative note.
- Two notes appear to cover the same context.

Do not use while canonical files are mid-edit or the task is still live.

## Steps (strict order)
1. **Reconstruct.** Read the note/artifact and identify the *original task*, *owner*, and *outcome*.
2. **State plainly.** Write task + outcome + key takeaways in plain language.
3. **Review against evidence.** Cross-check each claim against the task card (`owner`, `## Progress`), git history, and links. Do not compress before this.
4. **Compress.** Write the short summary (what was asked, what happened, what changed).
5. **Extract.** Move durable takeaways into the single canonical note for that context.
6. **Overlap check.** Search for an existing entry covering the same context. Found? Extend it. **Never** create a second entry.

## Definition of done
- Task and outcome are stated and match the evidence.
- One canonical note holds the takeaway.
- No new note was created for context that already existed.
- Sources are linked; nothing sensitive is copied.

## Failure cases
- Evidence contradicts the note (outcome not actually achieved) → keep the claim tentative.
- No task card / log / git trace → mark **unverified**, do not present as fact.
- Overlap found → stop; extend the existing entry.
- Review skipped to save time → abort; out-of-order is a skill violation.

## Worked example (real, 2026-12-05)
Task: "clear tasks on kanban". It was first misread as *archive*, then as *complete*; the operator corrected it twice.
- **Reconstruct:** the operator wanted the active tasks *finished*, not the cards deleted.
- **Review:** the two reversals are in the session log; no card was lost, so the outcome is verifiable.
- **Compress:** "clear" meant mark each task `done`.
- **Extract:** the durable rule ("never complete until fully delivered") already lived in the Program note; it was **extended, not duplicated**.
- **Overlap check:** no second "kanban policy" note was created.
Wrong move avoided: writing a new report that repeats an existing rule.

## Rollback
Canonical notes are append-only. To correct, add a dated amendment and supersede the old line; keep the original for the audit trail.
