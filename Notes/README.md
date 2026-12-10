# Pi & pi-workflow Knowledge Base

This vault documents the pi-workflow agent development workflow, Pi skills, tools, plugins, and configuration. Organized for sharing via Obsidian.

## Notes

### pi-workflow
- pi-workflow/pi-workflow-overview.md — Overview, installation, usage, bundled workflows
- pi-workflow/pi-workflow-blocked-run-postmortem.md — Blocked deep-research run postmortem and fix

### Skills (OMP)
- skills/omp/execution-router.md — Routes work to one of 4 execution paths
- skills/omp/omp-orchestration.md — Drives omp lanes toward user goals
- skills/omp/subagent-driven-development.md — Fresh subagent per task + review
- skills/omp/team-utilisation.md — Execution support (not orchestrator)
- skills/omp/vault-review-extraction.md — Review, compress, extract takeaways
- skills/omp/conflict-resolution.md — Multi-agent conflict detection/resolution

### Skills (pi-bolt)
- skills/pi-bolt/obsidian-vault.md — Read/search/write/list notes in vault
- skills/pi-bolt/obsidian-cli.md — Obsidian CLI (requires desktop app)
- skills/pi-bolt/obsidian-headless.md — Obsidian Headless sync/publish
- skills/pi-bolt/ponytail.md — Lazy senior dev mode
- skills/pi-bolt/workflow-guide.md — pi-workflow workflow authoring guide

### Pi packages & config
- pi-packages/pi-packages-inventory.md — Installed packages, extensions, skills
- pi-config/pi-config.md — Pi configuration settings and fixes

## Key facts

- Vault root: /home/amti/AiResearch (vault ID 703d513bbfe9687d)
- pi-workflow: @agwab/pi-workflow@0.18.0
- Bundled workflows: deep-research, deep-review, spec-review, impact-review, goal-example
- Active deep-research run: workflow_mxh6nrci_45e4e7 (cwd /tmp/piadvgit)
- Blocked run (interrupted): workflow_mxh1qnsy_740f7e (cwd /home/amti, not a git repo — fixed)
- pi CLI fix: Removed duplicate pi-extensible-workflows entries from settings.json

## Using with Obsidian

Notes are standard Markdown in /home/amti/AiResearch/Notes/. Open the vault /home/amti/AiResearch in Obsidian Desktop, or use Obsidian Sync/Headless (ob) to share across devices. The obsidian-vault skill provides read-file, search-notes, write-note, and list-notes tools.
