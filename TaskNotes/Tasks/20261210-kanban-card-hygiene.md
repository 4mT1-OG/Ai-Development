---
id: 20261210-kanban-card-hygiene
title: Repair Kanban Task Card Hygiene (frontmatter, evidence, test cards)
status: in-progress
priority: high
projects:
  - kanban-process
assignees:
  - Pi-Bolt
  - Pi
next_agent: omp
tags:
  - task
  - infrastructure
  - kanban
dateCreated: 2026-12-10T08:30:00Z
dateModified: 2026-12-10T10:00:00Z
depends_on: []
blocks: []
subtasks:
  - id: sub-001
    title: Fix timestamp parsing (UTC not local) in agent-message-board.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: _parse_ts uses calendar.timegm not time.mktime; verified
    status: done
  - id: sub-002
    title: Fix dedupe rebroadcast in message-channel-server.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: [sub-001]
    criteria: Deduplicated messages not re-broadcast as fresh; verified end-to-end
    status: done
  - id: sub-003
    title: Harden bash allowlist in agent-cron.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: python3 removed from ALLOWED_COMMANDS; compile verified
    status: done
  - id: sub-004
    title: Unify REGISTRY_PATH between config.py and task_registry.py
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: task_registry imports REGISTRY_PATH from config; no duplicate constant
    status: done
  - id: sub-005
    title: Delete 13 *.bak-* clutter files from TaskNotes/Tasks
    assignees:
      - OMP
    next_agent: Pi-Bolt
    depends_on: []
    criteria: No *.bak-* files remain in TaskNotes/Tasks
    status: done
  - id: sub-006
    title: Validate process docs agree with writer rules
    assignees:
      - Pi-Bolt
      - Pi
    next_agent: omp
    depends_on: [sub-001, sub-002, sub-003, sub-004, sub-005]
    criteria: kanban-process.md, message-board.md, agent-message-board.py agree
    status: pending
  - id: sub-007
    title: Run normalize/export and verify health check
    assignees:
      - Pi-Bolt
      - Pi
    next_agent: omp
    depends_on: [sub-006]
    criteria: Health check passes with no assignment/schema errors
    status: pending
---
# Repair Kanban Task Card Hygiene (frontmatter, evidence, test cards)

## Objective
Repair the 20 existing kanban task cards in `TaskNotes/Tasks/` so the board is trustworthy: valid frontmatter, registered projects, evidence for every `done`, and no test cards in production.

## Background
Full review of all 20 cards on 2026-12-10 by Pi-Bolt (read-only). Findings, with counts:

1. **Broken `projects:` YAML — 12 cards.** They use the nested-list form (`projects:` then `- - - Agent-Skill-Workflow-Program`), which parses as a list-of-list-of-string, not a flat list. Affected: `Pi-Agent-Skills-Audit`, `Pi-Bolt task queue watch`, `Fix-Message-Board-Visibility-in-Obsidian`, `Obsidian Relevance Ownership`, `OpenCode Reintegration — Implementation Proposal`, `Setup-Pi-Agent-for-Research-Tasks`, `Skill-Vault-Audit-Integration-Plan`, `Agent Remits & Model Policy`, `Implement-Message-Board-Commands`, `Setup-Cron-Services-for-Automated-Queue-Processing`, `2026-12-08-shared-loop-proposal`, `20261209-pipeline-test`.
2. **Unregistered project values.** `Agent-Skill-Workflow-Program` appears on 12 cards but is not an active project in `agent-memory/Active/project/REGISTRY.md` (active: `vectordb-integration`, `agent-teamwork` only); `reasearch provided.md` uses a task id (`2026-12-08-shared-loop-proposal`) as its project. The kanban scanner logs a WARNING for each during its task scan.
3. **Missing `task` tag — 1 card.** `Integrating-Kanban-Process.md` has no `task` tag, so it is invisible on the kanban board (`kanban-workflow.base` filters `hasTag("task")`).
4. **`status: done` without evidence — 11 cards.** No `## Progress` entries at all: `2026-12-08-shared-loop-proposal`, `Agent Remits & Model Policy`, `Fix-Message-Board-Visibility-in-Obsidian`, `Obsidian Relevance Ownership`, `OpenCode Reintegration — Implementation Proposal`, `Pi-Agent-Skills-Audit`, `Pi-Bolt task queue watch`, `Setup-Pi-Agent-for-Research-Tasks`, `Skill-Vault-Audit-Integration-Plan`, `reasearch provided`, plus test card `20261209-pipeline-test`.
5. **Done with unchecked acceptance criteria — 4+ cards.** `Fix-Message-Board-Visibility-in-Obsidian` (3 open), `Pi-Agent-Skills-Audit` (3), `OpenCode Reintegration — Implementation Proposal` (3), `Skill-Vault-Audit-Integration-Plan` (3), `Setup-Cron-Services-for-Automated-Queue-Processing` (3). Violates the frozen rule "never mark done without evidence" (kanban-process 2.4).
6. **Malformed progress heading — 1 card.** `Integrating-Kanban-Process.md` has `## Progress` and its first entry concatenated on one line, so neither parses correctly.
7. **Test cards in production — 4 cards.** `Test Proposal with Valid Projects`, `20261209-test-pipeline`, `20261209-pipeline-test`, `reasearch provided` (also a typo filename). These should be archived, not shown as `done`.
8. **`next_agent` on completed cards points to `omp`** on 15 cards; per the process, `done` is Operator-only, so completed cards should show `next_agent: Operator`.
9. **Registry drift.** The project note was renamed `kanban-integration.md` → `kanban-workflow.md` (id `kanban-workflow`) but `REGISTRY.md` still lists the parent as `kanban-process`, and cards reference both spellings.

## Required Work

### 1. Frontmatter repair (Pi-Bolt)
- Flatten `projects:` to a plain list on the 12 malformed cards; set every card's project to a REGISTRY-active value (`agent-teamwork`, `vectordb-integration`) or a corrected registry entry.
- Fix `reasearch provided.md` project value.
- Add `task` tag to `Integrating-Kanban-Process.md`; fix its concatenated `## Progress` line.

### 2. Evidence reconciliation (omp decision, Pi/Pi-Bolt supply)
- For each of the 11 done-without-evidence cards: either attach the evidence that justifies `done` (artifact path + verifier) or move the card back to `verification`.
- Re-open cards whose acceptance criteria are unchecked.

### 3. Test card cleanup (Operator decision)
- Archive the 4 test cards to `TaskNotes/Archive/` and remove them from the board.

### 4. Registry + governance (omp)
- Update `REGISTRY.md` for the `kanban-workflow` rename; unify card project values.
- Add a hygiene check to the kanban scanner: reject/warn on flat-list violations, missing `task` tag, and `done` without a progress entry.

## Acceptance Criteria
- [ ] All 20 cards parse as valid flat YAML with REGISTRY-valid projects
- [ ] Every card has the `task` tag
- [ ] Every `done` card has at least one dated `## Progress` entry with evidence
- [ ] No test cards in `TaskNotes/Tasks/`
- [ ] Scanner flags frontmatter/tag/evidence violations on its next run

## Evidence Location
Coordination in thread `20261210-kanban-card-hygiene`; review performed 2026-12-10 by Pi-Bolt (read-only).

## Progress
- 2026-12-10T09:15:00Z | OMP | in-progress | Added subtasks sub-001 through sub-007 (OMP portions done: timestamp parsing, dedupe rebroadcast, bash allowlist, REGISTRY_PATH unification, *.bak deletion). Pi-Bolt/Pi now own sub-005 (validate process docs) and sub-006 (normalize/export health check). | next: Pi-Bolt
