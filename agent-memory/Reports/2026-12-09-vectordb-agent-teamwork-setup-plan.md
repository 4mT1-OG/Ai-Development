# Plan: Setup 2 Projects Referencing project-process.md

**Date:** 2026-12-09
**Status:** Approved for Implementation
**Owner:** OMP

## Context
Create 2 project notes in `agent-memory/Active/project/` that follow the `project-process.md` framework:
1. **vectordb-integration** — Vector Database Integration Project (already exists in References/processes/kanban-process.md as child of kanban-process)
2. **agent-teamwork** — Agent Teamwork Project (new project for team coordination)

Both projects must reference `project-process.md` as their canonical lifecycle framework without modifying it. Per project-process.md §2, project notes go in `agent-memory/Active/project/<project-slug>.md`.

## Approach

### Step 1: Create vectordb-integration project note
- **Target**: `agent-memory/Active/project/vectordb-integration.md`
- **Reference**: Uses `project-process.md` as lifecycle framework
- **Parent**: `kanban-process` (per existing hierarchy)
- **Content**: Full project note per §3 of project-process.md (12 required fields)
- **Source content**: Adapt from `References/processes/kanban-process.md` (which contains vectordb integration as subtasks) and `References/processes/vectordb-process.md`

### Step 2: Create agent-teamwork project note
- **Target**: `agent-memory/Active/project/agent-teamwork.md`
- **Reference**: Uses `project-process.md` as lifecycle framework
- **Parent**: None (top-level) or `kanban-process` — decide based on hierarchy
- **Content**: Full project note per §3 of project-process.md (12 required fields)
- **Scope**: Define agent coordination, handoff protocols, team health monitoring, onboarding

### Step 3: Create registry.md
- **Target**: `agent-memory/Active/project/registry.md`
- **Content**: List both projects with ID, status, owner, participants, parent/child relationships
- **Purpose**: Per project-process.md §2, registry tracks active projects

### Step 4: Validate Proposition Gate for both
- Per project-process.md §9 (Proposition Gate): verify project note exists, aim populated, scope defined, acceptance criteria measurable, task card projects field includes slug

## Critical Files & Anchors

| File | Region | Reason |
|------|--------|--------|
| `agent-memory/References/processes/project-process.md` | §3 (Project note required content) | Template for required 12 fields |
| `agent-memory/References/processes/project-process.md` | §9 (Validation gates) | Gate checklists to satisfy |
| `agent-memory/References/processes/kanban-process.md` | §1, §5, §6 | Source for vectordb-integration content |
| `agent-memory/References/processes/vectordb-process.md` | All | Technical content for vectordb-integration |
| `agent-memory/Active/project/` | Directory | Target location for project notes |

## Verification

### End-to-end proof:
1. Both `agent-memory/Active/project/vectordb-integration.md` and `agent-memory/Active/project/agent-teamwork.md` exist
2. Both contain all 12 required fields from project-process.md §3
3. Both reference `project-process.md` as their lifecycle framework
4. `agent-memory/Active/project/registry.md` lists both projects with correct metadata
5. Run drift-audit to confirm no stale paths

### Commands:
```bash
# Verify files exist
ls -la /home/amti/AiResearch/agent-memory/Active/project/

# Check required fields present
grep -E "(title|id|slug|status|aim|scope|success criteria|constraints|owner|priorities|decisions|proposals|lifecycle)" /home/amti/AiResearch/agent-memory/Active/project/vectordb-integration.md
grep -E "(title|id|slug|status|aim|scope|success criteria|constraints|owner|priorities|decisions|proposals|lifecycle)" /home/amti/AiResearch/agent-memory/Active/project/agent-teamwork.md

# Verify registry
cat /home/amti/AiResearch/agent-memory/Active/project/registry.md

# Run drift audit
bash /home/amti/AiResearch/agent-memory/References/processes/drift-audit.md
```

## Assumptions & Contingencies

- **Assumption**: `agent-teamwork` parent is `kanban-process` (consistent with hierarchy). If Operator decides otherwise, adjust `parent_project` field.
- **Assumption**: No existing proposals for these projects; they start at `proposition` stage per project-process.md §6.
- **Contingency**: If `Active/project/` doesn't exist, create it (it's empty currently).
- **Contingency**: If vectordb-integration already has partial content in kanban-process.md, extract and adapt — don't duplicate.
- **Contingency**: Operator may require additional ADRs for agent-teamwork; leave ADR section empty with placeholder rows.

## Non-Goals
- Do NOT modify `project-process.md`
- Do NOT create proposals in `Active/proposals/` (projects start at proposition stage with project note)
- Do NOT create task cards in `TaskNotes/Tasks/` (that happens after planning gate)
- Do NOT modify any References/processes/ files