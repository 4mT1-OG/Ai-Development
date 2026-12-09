---
id: 20261209-agent-network-persistence
title: Establish Persistent Agent Network with Free-Tier Models
status: proposition
priority: high
projects:
- Agent-Skill-Workflow-Program
assignees: []
next_agent: Pi-Bolt
tags:
- task
- infrastructure
dateCreated: 2026-12-09T23:45:00Z
dateModified: 2026-12-09T23:45:00Z
depends_on: []
blocks: []
---

# Establish Persistent Agent Network with Free-Tier Models

## Objective
Configure and activate a self-sustaining local agent orchestration network (OMP, Pi, Pi-Bolt, OpenCode) using the Obsidian vault as persistent memory layer, with zero recurring cost beyond electricity.

## Background
The vault infrastructure exists (kanban-process, message-board, memory-process, agent-remits) and baseline health checks pass:
- 16 active threads in message board
- OMP cron runs clean through all 5 status gates
- No paid API keys in agent-memory/
- Local model policy: nvidia/nemotron-3-ultra-550b-a55b

## Required Work

### 1. Configure Free-Tier Model Providers
- Update `~/.omp/agent/models.yml` with working free-tier endpoints:
  - Local Ollama (if available): `http://127.0.0.1:11434/v1`
  - OpenRouter free models: `https://openrouter.ai/api/v1` with free tier key
  - Remove test entries

### 2. Activate Cron Services as Persistent Daemons
- `agent-cron-all.sh` → every 15 min (OMP, Pi, Pi-Bolt, Operator)
- `pibolt-kanban-scanner.sh` → every 30 min (proposal intake)
- `task-handover-daemon.sh` → every 5 min (idle handoff notifications)
- Install as systemd timers or cron jobs

### 3. Verify End-to-End Pipeline
- Submit test proposition through intake
- Track through: proposition → planning (Pi) → in-progress (OpenCode/Pi-Bolt) → verification (OMP) → final-confirmation → done
- Confirm evidence flows: message board → project note → Reports/

### 4. Memory Promotion Validation
- Complete a task with evidence
- Verify capture→review→store creates entry in Reports/

## Acceptance Criteria
- [ ] Free-tier model config validated (OMP cron completes with real model calls)
- [ ] All 3 cron services running persistently
- [ ] Test task flows through full pipeline to `done`
- [ ] Reports/ count increases by ≥1 with promoted memory
- [ ] Zero paid API calls in any config

## Dependencies
- None (infrastructure ready)

## Evidence Location
All coordination in thread `task-20261209-agent-network-persistence`