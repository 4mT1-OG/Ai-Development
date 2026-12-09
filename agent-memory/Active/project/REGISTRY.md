# Project Registry

**Canonical location:** `agent-memory/Active/project/registry.md`
**Purpose:** Per `project-process.md` §2, registry tracks active projects with ID, status, owner, participants, parent/child relationships.
**Last Updated:** 2026-12-10

---

## Active Projects

| Project ID | Slug | Title | Status | Priority | Owner | Participants | Parent Project | Child Projects | Created | Target Completion |
|------------|------|-------|--------|----------|-------|--------------|----------------|----------------|---------|-------------------|
| `vectordb-integration` | `vectordb-integration` | Vector Database Integration Project | proposition | High | OMP | Pi, Pi-Bolt, OMP, Operator | `kanban-process` | — | 2026-12-10 | 2026-12-20 |
| `agent-teamwork` | `agent-teamwork` | Agent Teamwork Project | proposition | High | OMP | Pi, Pi-Bolt, OMP, Operator | `kanban-process` | — | 2026-12-10 | 2026-12-20 |

---

## Project Hierarchy

```
agent-skill-workflow-program (root)
└── kanban-process (Active)
    ├── vectordb-integration (proposition)
    └── agent-teamwork (proposition)
```

**Notes:**
- Both projects are children of `kanban-process` per the established hierarchy.
- `kanban-process` itself is a child of `agent-skill-workflow-program` (see `kanban-process.md` frontmatter).
- Projects start at `proposition` stage per `project-process.md` §6; they advance through gates: proposition → planning → in-progress → verification → final-confirmation → done.

---

## Status Legend

| Status | Meaning |
|--------|---------|
| `proposition` | Project note created; linked in task card `projects` field; awaiting planning |
| `planning` | Plan drafted with subtasks, assignees, dependencies; OMP validating |
| `in-progress` | Plan approved; subtasks assigned and being executed |
| `verification` | All subtasks complete; OMP verifying evidence against acceptance criteria |
| `final-confirmation` | Verification passed; awaiting Operator sign-off against project aim |
| `done` | Operator approved; project archived; task cards closed |
| `paused` | Work suspended; reason recorded in project note decisions |
| `archived` | Historical reference; no active work |

---

## Related Records

| Project | Project Note | Parent Task | Message Thread | Proposals |
|---------|-------------|-------------|----------------|-----------|
| vectordb-integration | `agent-memory/Active/project/vectordb-integration.md` | `2026-12-09-integrating-kanban-process` | `task-2026-12-09-integrating-kanban-process` | `2026-12-09-integrating-kanban-process` |
| agent-teamwork | `agent-memory/Active/project/agent-teamwork.md` | (to be created) | (to be created) | — |

---

## Maintenance

**Update Triggers:**
- Project status change → update `Status` column and `Last Updated` timestamp
- New project created → add row; update hierarchy diagram
- Project closed → move to Archived section (below)
- Parent/child relationship change → update hierarchy diagram and Parent/Child columns
- Owner/participant change → update Owner/Participants columns

**Archived Projects** (moved here when status = `done` or `archived`):

| Project ID | Title | Closed Date | Final Status | Archive Link |
|------------|-------|-------------|--------------|--------------|
| — | — | — | — | — |

---

## Validation Gates Summary (per project-process.md §9)

| Project | Proposition Gate | Planning Gate | In-Progress Gate | Verification Gate | Final-Confirmation Gate | Done Gate |
|---------|-----------------|---------------|------------------|-------------------|------------------------|-----------|
| vectordb-integration | ✅ Passed | ⏳ Pending | ⏳ Pending | ⏳ Pending | ⏳ Pending | ⏳ Pending |
| agent-teamwork | ✅ Passed | ⏳ Pending | ⏳ Pending | ⏳ Pending | ⏳ Pending | ⏳ Pending |

**Gate Status Legend:** ✅ Passed | ⏳ Pending | ❌ Failed | ⏸️ Blocked