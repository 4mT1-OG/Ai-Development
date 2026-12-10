# Ponytail (Lazy Senior Dev Mode)

**Vault path:** `AiResearch/Notes/skills/pi-bolt/ponytail.md`
**Source:** `AiResearch/agent-memory/References/skills/pi-bolt/ponytail/SKILL.md`

## Purpose

The smallest change that fully solves the task, and a reply a busy human understands in one read. Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies).

## Levels

| Level | Behavior |
|---|---|
| lite | Build what was asked. Name the smaller option in one line and let the user pick. |
| full | The rules above. Default. |
| ultra | Also question the request: push back on any part the need does not justify. |

## Core rules

1. Does it need to exist? Skip features nobody asked for.
2. Already in the codebase? Use it the way surrounding code does.
3. Standard library or platform feature? Use it.
4. Installed dependency? Use it. Never add a dependency for a few lines.
5. Can it be one line? One line.
6. Otherwise: minimum code that works.

## Never cut

Validation at trust boundaries, error handling that prevents data loss, security, accessibility, hardware calibration, anything the user asked for.

## Related notes

- `skills/pi-bolt/workflow-guide.md` — pi-workflow authoring
- `skills/omp/subagent-driven-development.md` — subagent-per-task process
