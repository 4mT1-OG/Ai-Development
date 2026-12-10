# Workflow Guide

**Vault path:** `AiResearch/Notes/skills/pi-bolt/workflow-guide.md`
**Source:** `AiResearch/agent-memory/References/skills/pi-bolt/workflow-guide/SKILL.md`

## Purpose

Create, modify, review, or validate pi-workflow workflow definitions.

## Core rules

- Prefer a bundled workflow before inventing a new topology
- Public `schemaVersion: 1` specs use `artifactGraph.stages`
- Classify every model-backed stage with `profileRole`: planning, research-execution, synthesis, verification, or final-judgment
- Keep review/research workflows read-only unless documenting managed-worktree mutation
- Storage scope: project-private `.pi/workflows/`, project-shared `workflows/`, or user/global `~/.pi/agent/workflows/`
- Always run `/workflow validate <workflow>` before handing off or running

## Quality design patterns

1. Control small, analysis large
2. Split expensive-once from cheap-repeatable
3. Force evidence, not assertion — gate deterministically
4. Fan-in reduces use `sourcePolicy: "partial"`
5. Multi-pass verification for judgment work
6. Deterministic work belongs in code, not prompts
7. Prompt-inject defense in every worker prompt

## Related notes

- `pi-workflow-overview.md` — bundled workflows and usage
- `pi-workflow-blocked-run-postmortem.md` — blocked run fix
