# pi-workflow Blocked Run Postmortem

**Vault path:** `AiResearch/Notes/pi-workflow/pi-workflow-blocked-run-postmortem.md`

## Summary

A `deep-research` workflow run (`workflow_mxh1qnsy_740f7e`) was blocked because its working directory (`/home/amti`) was **not inside a git repository**, causing all 6 research-questions sub-tasks to fail with *"managed worktree required... but /home/amti is not inside a git repository"*. This cascaded to 0 verification claims → 0 audited claims → final render failed with *"missing final-audit control source"*.

## Run details

| Field | Value |
|---|---|
| Run ID | `workflow_mxh1qnsy_740f7e` |
| Workflow | `deep-research` |
| Task | "Research this repository and summarize the architecture tradeoffs." |
| cwd | `/home/amti` (NOT a git repo) |
| Status | BLOCKED (marked interrupted) |
| Created | 2026-12-10T04:17:55 UTC |
| Last update | 2026-12-10T04:37:01 UTC |

## Task results

| Task | Spec ID | Stage | Status | Reason |
|---|---|---|---|---|
| task-1 | plan.main | plan | completed | Rich plan produced: 6 research questions, factSlots, sourcePolicy |
| task-11 | rq-001 | research-questions | failed | managed worktree required — /home/amti not in git repo |
| task-12 | rq-002 | research-questions | failed | same |
| task-13 | rq-003 | research-questions | failed | same |
| task-14 | rq-004 | research-questions | failed | same |
| task-15 | rq-005 | research-questions | failed | same |
| task-16 | rq-006 | research-questions | failed | same |
| task-3 | normalize-input-packet.main | normalize-input-packet | completed | support helper, no evidence |
| task-4 | normalize-claims.main | normalize-claims | failed | no candidates (upstream failed) |
| task-5 | sanitize-claims.main | sanitize-claims | completed | 0 candidates |
| task-6 | verify-claims.item | verify-claims | completed | nothing to verify |
| task-7 | audit-claims.main | audit-claims | completed | 0 claims |
| task-8 | final-audit-packet.main | final-audit-packet | completed | 0 audited claims, 7 gap rows |
| task-9 | final-audit.main | final-audit | failed | never started (dependency chain broken) |
| task-10 | final.main | final | blocked | missing final-audit control source |

## Root cause

The `deep-research` bundled workflow's `research-questions` stage uses `foreach.from` with `worktreePolicy: auto` and `requiresWorktree: true` for each research-question sub-task. The runtime tries to create a managed git worktree for each sub-task. Since `/home/amti` is not inside a git repository, no worktree can be created, and every sub-task fails.

## Fix

Re-run the workflow from inside a git repository. `/tmp/piadvgit` is a git repo (pi-advisor-flow). A fresh run was started:

| Field | Value |
|---|---|
| New run ID | `workflow_mxh6nrci_45e4e7` |
| cwd | `/tmp/piadvgit` (git repo) |
| Status | Running (plan.main in progress) |

## Additional fixes applied

1. **`pi` CLI was broken** — `~/.pi/agent/settings.json` had `pi-extensible-workflows` registered three times (npm package + two local paths), causing tool conflicts that crashed the CLI entirely. Removed the two duplicate local-path entries, keeping `npm:pi-extensible-workflows`. `settings.json` now validates and `pi` runs cleanly.

2. **Codemode not configured** — The bundled `deep-research` spec lists `codemode` as a tool for research-questions tasks, but it wasn't installed. Installed `npm:codemode` and `npm:@earendil-works/pi-codemode`.

3. **Workflow state files updated** — Marked the blocked run as interrupted in both `run.json` and `index.json`.

## Related notes

- `pi-workflow-overview.md` — pi-workflow overview and usage
- `skills/omp/execution-router.md` — execution-router skill (routing decisions)
- `skills/pi-bolt/workflow-guide.md` — workflow-guide skill (authoring workflows)
