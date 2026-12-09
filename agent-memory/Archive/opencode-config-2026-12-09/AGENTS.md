# Global OpenCode Memory Pointers

Persistent memory/context for this environment lives in existing files. Read these before acting when relevant:

- `/home/amti/SHARED-MEMORY-CONVENTIONS.md` — shared memory conventions (draft; follow as guidance, confirm before treating as canonical policy)
- `/home/amti/ACTIVE-TASKS.md` — active tasks, tracking log, working preferences
- `/home/amti/AiResearch/` — Obsidian vault; single source of truth (notes, tasks, memory)
- `/home/amti/AiResearch/agent-memory/MEMORY.md` — durable memory notes (vault note)
- `/home/amti/AiResearch/agent-memory/USER.md` — user profile/preferences memory
- `/home/amti/AiResearch/agent-memory/Active/proposals/` — default agent proposal review queue
- `/home/amti/Hesa/` — retired legacy vault (kept for rollback; do not write new agent state here)

Role (2026-12-08): OpenCode is NOT the orchestrator. OMP is orchestrator/leader. OpenCode acts only as execution/review sub-agent on tasks explicitly assigned by OMP or Operator. OpenCode must not dispatch, prioritize, reassign, or start agent jobs; must not change task ownership/status except the assigned card.

Rules:
- Treat memory files as authoritative only where they are marked canonical; do not blindly overwrite.
- Do not store secrets/credentials in memory notes.
- Preserve unrelated content; make small, traceable updates with who/when/what/outcome when appropriate.
