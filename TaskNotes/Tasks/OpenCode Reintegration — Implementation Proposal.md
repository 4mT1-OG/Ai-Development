---
id: 2026-12-08-opencode-reintegration
title: OpenCode Reintegration — Implementation Proposal
status: in-progress
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees:
  - OpenCode
  - Pi
  - Pi-Bolt
next_agent: omp
tags:
  - task
  - proposition
dateCreated: 2026-12-08T22:58:46Z
dateModified: 2026-12-08T23:20:50Z

---

---
id: 2026-12-08-opencode-reintegration
title: OpenCode Reintegration — Implementation Proposal
status: in-progress
priority: high
projects:
  - [[Agent-Skill-Workflow-Program]]
assignees: []
next_agent: omp-Bolt
tags:
  - task
  - proposition
dateCreated: 2026-12-08T22:55:00Z
dateModified: 2026-12-08T23:20:50Z

---

# OpenCode Reintegration — Implementation Proposal

## Context

OpenCode supports project-level agent configuration, specialized agents, and per-agent permissions. The integration should use a dedicated implementer profile with narrowly scoped access.

This proposal covers the full integration lifecycle: contract definition, context assembly, agent configuration, invocation adapter, routing rules, handoff lifecycle, evidence output, recovery, testing, and pilot.

## Objective

Integrate OpenCode as a specialized implementer agent within the kanban pipeline so that code implementation and test subtasks are dispatched to OpenCode, evidence is captured for OMP verification, and handoffs follow the established lifecycle.

## Plan

### Phase 1: Foundation (Contract & Context)
1. **opencode-01-define-contract** — Define agent-manager ↔ OpenCode contract (task input, invocation/session IDs, response format, timeout/error behavior, evidence format)
2. **opencode-02-map-project-context** — Define context assembly: read project aim + task card; include only relevant requirements, dependencies, thread history; reject missing links/criteria

### Phase 2: Agent & Invocation
3. **opencode-03-configure-agent** — Add dedicated OpenCode implementer profile with purpose, instructions, permissions; block disallowed actions (changing ownership, self-verification)
4. **opencode-04-build-invocation-adapter** — Manager adapter: start OpenCode with task packet; capture run/session ID, output, exit/error state, timestamps; handle timeout/interruption/retry without duplicate work

### Phase 3: Routing & Lifecycle
5. **opencode-05-add-routing-rules** — Route eligible subtasks by explicit types/tags; Pi-agent = research/planning, Pi-Bolt = vault/files, OpenCode = code/tests
6. **opencode-06-add-handoff-lifecycle** — On dispatch: assign OpenCode, set in-progress. On evidence: set verification, assign OMP, different next_agent. Record handoffs/blockers/retries/evidence in thread

### Phase 4: Evidence & Recovery
7. **opencode-07-add-evidence-output** — Require structured completion evidence (changed artifacts, checks run/results, limitations, unmet criteria); bare completion message ≠ verification
8. **opencode-08-implement-recovery** — Heartbeat/idle monitoring, one status request per handoff, bounded retries, OMP escalation on no response/repeated failure; no reassignment solely due to idle

### Phase 5: Testing & Pilot
9. **opencode-09-test-integration** — End-to-end test: success, failed checks/rework, missing aim, unmet dependency, timeout, duplicate poll, invalid ownership/next_agent; verify OMP (not OpenCode) records independent verification
10. **opencode-10-pilot-and-tune** — Limited pilot on low-risk code subtasks; track completion time, retries, verification failures, duplicate handoffs, operator interventions; adjust routing from observed results; operator retains final acceptance

## Subtasks

| ID | Task | Depends On | Initial Owner → Next Agent |
|----|------|------------|----------------------------|
| opencode-01-define-contract | Define agent-manager ↔ OpenCode contract | — | OMP → Pi-agent |
| opencode-02-map-project-context | Define context assembly | opencode-01-define-contract | Pi-agent → OMP |
| opencode-03-configure-agent | Add dedicated OpenCode implementer profile | opencode-01-define-contract | OMP → OpenCode |
| opencode-04-build-invocation-adapter | Implement manager adapter | opencode-01-define-contract, opencode-03-configure-agent | OpenCode → OMP |
| opencode-05-add-routing-rules | Route eligible subtasks to OpenCode | opencode-01-define-contract, opencode-04-build-invocation-adapter | OMP → OpenCode |
| opencode-06-add-handoff-lifecycle | Connect task states and messaging | opencode-04-build-invocation-adapter, opencode-05-add-routing-rules | OMP → Pi-Bolt |
| opencode-07-add-evidence-output | Require structured completion evidence | opencode-01-define-contract, opencode-04-build-invocation-adapter | OpenCode → OMP |
| opencode-08-implement-recovery | Handle stuck and failed runs | opencode-06-add-handoff-lifecycle | OMP → Pi-Bolt |
| opencode-09-test-integration | Test routing and lifecycle end-to-end | opencode-02-map-project-context, opencode-05-add-routing-rules, opencode-06-add-handoff-lifecycle, opencode-07-add-evidence-output, opencode-08-implement-recovery | OpenCode → OMP |
| opencode-10-pilot-and-tune | Run limited pilot | opencode-09-test-integration | OMP → Operator |

## Handoff & Verification Rules

- **Planning**: Pi-agent drafts implementation plan; OMP checks scope, dependencies, acceptance criteria, fallbacks
- **Execution**: Agent-manager dispatches eligible subtasks to OpenCode. OpenCode may report evidence but cannot set its own work to verified or done
- **Verification**: OMP independently checks evidence against acceptance criteria. If work fails: record exact gap, set to in-progress, assign responsible implementer, set different next_agent
- **Completion**: Mark subtask done only after OMP verification passes. Move parent to final-confirmation only after all subtasks pass and integration coverage checked; operator gives final acceptance

## Next Steps

1. Pi-Bolt ingests this proposal → creates Kanban card with subtasks
2. Pi-agent drafts detailed implementation plan with atomic subtasks, acceptance criteria, dependencies
3. OMP validates plan before creating Kanban cards
4. Implementation begins only after orchestration language/runtime and OpenCode invocation method are confirmed


subtasks:
  - id: sub-001
    title: Research and design
    assignees: [Pi]
    next_agent: omp
    depends_on: []
    status: done
  - id: sub-002
    title: Implementation
    assignees: [Pi-Bolt, OpenCode]
    next_agent: omp
    depends_on: [sub-001]
    status: in-progress
  - id: sub-003
    title: Testing and verification
    assignees: [omp]
    next_agent: Operator
    depends_on: [sub-002]
    status: pending

---
*Proposed by: Operator via message board*
*Project: [[Agent-Skill-Workflow-Program]]*
