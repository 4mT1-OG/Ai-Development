# Skill: Vault Review, Compression & Extraction

> Durable, single-copy memory hygiene: review scattered evidence, compress it, and
> extract one canonical note. Never duplicate an entry.

## When to use
- After research/ops work, when loose notes, logs, or transcripts exist.
- To fold ephemeral detail into one authoritative canonical note.
- Do NOT use for live work or while canonical files are mid-edit.

## Steps (strict order — do not reorder)
1. **Reconstruct.** Read a note and infer the *original task*, *owner*, and *outcome*.
2. **State plainly.** Write task + outcome + key takeaways in plain, jargon-free language.
3. **Review against evidence.** Cross-check each claim against the task card, Progress log,
   git history, and any linked sources. Do not compress before this step.
4. **Compress & extract (only after review).** Write a short summary; extract durable
   takeaways and merge them into the single canonical note for this context.
5. **Overlap check.** Search for any existing entry covering the same context. If found,
   extend/append it. **Never** create a second entry for the same context.

## Worked example
- **Note:** `2026-12-04-retry-note.md` — "API kept failing, retried with backoff, worked."
- **Reconstruct:** Task = fix flaky API call; Owner = agent-on-call; Outcome = resolved.
- **Review:** Task card (open bug), Progress log (3 retries), git (fix commit c1a2b), link (API docs).
- **Compress:** "Retry with exponential backoff resolved the intermittent 503s."
- **Extract:** Append the takeaway to `.../Notes/canonical-api-stability.md` (existing entry
  found in step 5 → extended, not duplicated).

## Failure cases
- Evidence contradicts the note (e.g., outcome not yet achieved) → keep claim tentative.
- No task card / log / git trace exists → cannot verify; mark as *unverified*.
- Overlap check finds a matching entry → **stop**; extend it. Do not write a new note.
- Review skipped to save time → abort compression; out-of-order = skill violation.

## Rollback
- Canonical notes are append-only: never edit in place. To correct, add an amended dated
  entry and supersede the old one. Keep the original line intact for the audit trail.
