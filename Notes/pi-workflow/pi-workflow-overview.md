# pi-workflow Overview

**Vault path:** `AiResearch/Notes/pi-workflow/pi-workflow-overview.md`

## What is pi-workflow?

`pi-workflow` (`@agwab/pi-workflow`) is a workflow orchestration package for Pi coding agents. It lets Pi run named, repeatable multi-step workflows: research, code review, spec conformance checks, impact review, and project-specific team routines.

Built on [`@agwab/pi-subagent`](https://github.com/AgwaB/pi-subagent), it coordinates Pi subagent workers across workflow steps, passes results between them, and records the run so it can be inspected, stopped, or resumed.

## Installation

```bash
pi install npm:@agwab/pi-workflow
```

Then reload Pi.

This installs:
- the `/workflow` extension
- the bundled `workflow-guide` skill
- the bundled `execution-router` skill

## Usage

Ask Pi to use a bundled or project workflow by name:

```
/workflow run deep-research "Research this repository and summarize the architecture tradeoffs."
/workflow run deep-review "Review the current diff from multiple perspectives."
/workflow run spec-review "Compare docs/API_SPEC.md against the implementation and tests."
/workflow run impact-review "Review the proposed change for contract, regression, and ship-readiness risks."
```

For deterministic manual control:

```
/workflow list
/workflow show deep-research
/workflow validate deep-research
/workflow profile deep-research
/workflow run deep-research "task"
```

For one-off adaptive execution:

```
/workflow dynamic "<task>"
/workflow auto "<task>"
```

## Bundled Workflows

| Workflow | Best for | What it does |
|---|---|---|
| `deep-research` | Deep, source-grounded research | Plans research questions by depth, fans out question-level research, normalizes and ranks claims, verifies selected claims against evidence, renders an evidence-qualified completion summary plus audited `final-report.md` |
| `deep-review` | Code or design review | Triage selects review lenses, reviewers produce findings, deduplication, devil's advocate challenge, deterministic verdict partition, result-only completion summary plus `final-report.md` |
| `spec-review` | Spec-to-implementation traceability | Extracts testable requirements, maps implementation and tests, verifies candidate gaps, preserves every final/dropped/needs-human disposition, conformance-focused report |
| `impact-review` | Side-effect and risk review | Maps change scope and affected surfaces, joins contract/regression/ship-readiness ledgers, risk-focused report |

## Where specs live

Bundled specs: `/home/amti/.pi/agent/npm/node_modules/@agwab/pi-workflow/workflows/<name>/spec.json`

Project-private workflows: `.pi/workflows/<name>/spec.json` (per project)
Project-shared workflows: `workflows/<name>/spec.json` (repo-committed)
User/global workflows: `~/.pi/agent/workflows/<name>/spec.json`

Name priority: project-shared → project-private → user/global → bundled package root.

## Command surface

Pi command: `/workflow`

Terminal CLI:
```
pi-workflow inspect <run-id-or-prefix> [--failures] [--results] [--json]
pi-workflow prune [--keep N] [--older-than DAYS] [--yes] [--json]
pi-workflow notices list [--json]
pi-workflow notices acknowledge <exact-run-id> --state <sha256> --reason <text>
pi-workflow notices clear <exact-run-id> [--json]
pi-workflow supervise <run-id-or-prefix> [--poll-ms N] [--max-runtime-ms N]
pi-workflow supervise --all [--poll-ms N] [--max-runtime-ms N]
```

## Related notes

- `pi-workflow-blocked-run-postmortem.md` — postmortem of the blocked deep-research run
- `skills/omp/execution-router.md` — OMP execution-router skill
- `skills/omp/omp-orchestration.md` — OMP orchestration skill
- `skills/omp/subagent-driven-development.md` — subagent-driven development skill
- `skills/omp/team-utilisation.md` — team utilisation skill
- `skills/omp/vault-review-extraction.md` — vault review/extraction skill
- `skills/omp/conflict-resolution.md` — conflict resolution skill
