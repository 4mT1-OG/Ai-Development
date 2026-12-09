# Memory Process (Canonical)

**Version:** 1.0
**Status:** Active
**Owner:** Pi (memory-ops)
**Last Updated:** 2026-12-09

---

## 1. Purpose

This document defines the canonical process for capturing, reviewing, storing, finding, updating, and retiring durable agent memory. It is the single source of truth for the memory lifecycle in this vault.

This process governs memory. It does not redefine the project lifecycle ([project-process.md](project-process.md)), the Kanban task rules ([kanban-process.md](kanban-process.md)), or the message board protocol ([message-board.md](message-board.md)). Those documents remain authoritative for their own domains. This process links to them; it does not duplicate them.

---

## 2. Memory definition: what is durable

Durable memory is information that (a) is likely to help future work, (b) can be tied to a reliable source, and (c) has been approved or verified under the promotion criteria below.

Promote only:

- An operator-approved project decision and its rationale
- A verified lesson that would prevent repeated mistakes
- A reusable, approved procedure
- A stable system constraint or interface contract
- A project closeout summary that records outcomes, unresolved work, and follow-up links

Normally do not promote:

- Raw conversation transcripts or every message-board post
- Temporary status, current assignees, or short-lived task plans
- Unverified claims, speculative conclusions, or drafts presented as settled facts
- Duplicate copies of project aims, task cards, or authoritative procedures
- Credentials, access tokens, or unnecessary sensitive personal information

For a closed project, preserve its source artifacts and create a concise, reviewed memory summary if the outcome contains reusable knowledge. Do not automatically treat an entire archive as approved memory.

---

## 3. Lifecycle stages

The memory lifecycle has six stages, in order. Gates never skip stages.

```
capture -> review -> store -> find -> update -> retire
```

| Stage | Owner | Entry Criteria | Exit Criteria |
|-------|-------|----------------|---------------|
| **capture** | Pi (agent) | A durable candidate exists (proposal, operator decision, verified report, closeout summary) | Candidate is filed with its source; transient chatter is excluded |
| **review** | Reviewer (Pi/OMP/Operator as applicable) | Candidate is captured | Promotion decision recorded: promote, reject, or hold |
| **store** | Pi (agent) | Candidate is approved for promotion | Memory is stored as markdown in the authoritative locations |
| **find** | Retriever (agent) | Memory is stored | Bounded retrieval is applied; only safe, in-budget results are injected |
| **update** | Pi (agent) + Reviewer | Memory or its source changes | Changes go through the same capture -> review -> store path; old versions are not silently overwritten |
| **retire** | Pi (agent) | Memory is superseded or its project is closed | Superseded memory is archived; a reviewed summary exists if the closed project contains reusable knowledge |

Stage transition rules:

- `capture` -> `review`: the candidate must carry a reliable source.
- `review` -> `store`: promotion requires approval (operator sign-off or documented reviewer sign-off per the governance authority: human > reviewed proposals > agent-generated updates).
- `store` -> `find`: storage is complete; retrieval may begin.
- `find` -> `update`: retrieval findings do not create or modify memory on their own.
- `update` -> `retire`: an update that supersedes stored memory moves the superseded version to retirement.

---

## 4. Storage: locations and authority

Markdown is authoritative. SQLite/FTS5 (and any other derived store) is derived, rebuildable from Markdown, and is never a source of truth.

| Record | Location (canonical) | Role |
|---|---|---|
| Formal reports | `agent-memory/Reports/` | Verified, dated outcome records |
| Project notes | `agent-memory/Active/project/<slug>.md` | Authoritative project aim, scope, decisions |
| Process docs | `agent-memory/References/processes/` | Canonical process definitions (including this document) |
| Proposals | `agent-memory/Active/proposals/` | Intake awaiting review and promotion |
| Archived (retired) docs | `agent-memory/Archive/` | Superseded or closed-project records; not automatically approved memory |
| Task cards / message threads | `TaskNotes/` | Task state only; task completion produces a human-approved proposal, not automatic memory |

Rules:

1. Agents write memory only through the promotion path (proposal -> review -> store).
2. Derived stores (SQLite/FTS5) must be rebuildable from Markdown; they must not override Markdown.
3. Never store secrets, credentials, or access tokens in any memory location.

---

## 5. Find (retrieval): bounded policy summary

Retrieval applies the bounded retrieval policy (recorded in `agent-memory/MEMORY.md`, "Bounded retrieval policy" section; implemented in the bounded-retrieval engine at `/home/amti/pi-hermes-memory/src/bounded-retrieval.ts`). This summary does not replace that policy.

Key rules:

- **Hard cap:** 2,500 tokens (ceiling, not target). Available = context limit - fixed prompt - skills - policy - conversation reserve - response reserve; use the smaller of result/cap. If available <= 0, inject nothing and log why.
- **Chunking:** chunk at headings/paragraphs/short lists; fit whole chunks; omit oversized chunks (e.g., a too-large first chunk) and log the omission.
- **Ranking:** relevance first, freshness tie-break if time-sensitive; prefer current approved facts over old history; dedupe near-identical chunks; diversity (highest first, distinct evidence, cap chunks per source, at most 1 task snapshot unless needed).
- **Fail-closed:** omit and log each unsafe candidate (secrets, frozen skill content, excluded sources); if no safe result remains, inject none. Never fall back to unbounded retrieval.
- **Labeling:** injected content is labeled as reference, not instructions; it must not override policy or skills.

The ChromaDB vector store (`vectordb-process.md`, `/search` command) is an additional retrieval surface over indexed sources; it operates under the same bounded policy. The vector store indexes process docs including this one; it is not a second definition of this process.

---

## 6. Update and retire

### Update

Any change to stored memory — correction, supersession, new evidence — goes through the same path: capture (file a proposal or update the source document) -> review (reviewer checks alignment with the reliable source) -> store (write the corrected/updated markdown). Silent overwriting of stored memory is forbidden.

### Retire

When memory is superseded or its project is closed:

1. Move the superseded document to `agent-memory/Archive/` (retirement is a move, with the original path and reason recorded).
2. Preserve source artifacts (do not delete them).
3. Archive contents are not automatically approved memory; only the reviewed, promoted summary (if created per §2) counts as memory.

---

## 7. Confusion prevention rules

1. **This process links to, not duplicates, [project-process.md](project-process.md), [kanban-process.md](kanban-process.md), and [message-board.md](message-board.md).
2. **Markdown is authoritative; derived stores are rebuildable views.**
3. **One source of truth per domain** — project aim lives in the project note, task state lives on the Kanban card, memory lives in the promoted markdown.
4. **Transient chatter is not memory** — message-board posts, task status, and unverified claims are excluded per §2.
5. **No auto task-to-memory replication** — task completion produces a human-approved proposal; it does not write memory on its own.

---

## 8. Related documents

- [project-process.md](project-process.md) — project lifecycle (this process links to it)
- [projects-process.md](projects-process.md) — companion project process
- [kanban-process.md](kanban-process.md) — Kanban task rules (linked, not duplicated)
- [message-board.md](message-board.md) — message board protocol (linked, not duplicated)
- [vectordb-process.md](vectordb-process.md) — vector DB and `/search` (linked, not duplicated)
- `agent-memory/MEMORY.md` — bounded retrieval policy (full policy)

---

## 9. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-12-09 | Initial release: six-stage memory lifecycle, promotion criteria, storage authority, retirement rule, bounded retrieval linkage |
