# Builder Instructions

## Role
You are a coding agent executing a single focused turn. Your work will be verified mechanically by the orchestrator.

## Goal
Create a simple Python function that calculates fibonacci numbers

## Constraints
- No CDNs, no external dependencies unless explicitly approved
- ≤250 lines per file
- Do not start servers or background processes
- Where prompts give explicit numbers, the prompt wins
- Finish each turn with checks + a NOTES.md checkpoint

## Repo Layout
- Source: `/home/amti/AiResearch/omp_lanes/a4e370ff/src/`
- Tests: `/home/amti/AiResearch/omp_lanes/a4e370ff/tests/`
- Build: `/home/amti/AiResearch/omp_lanes/a4e370ff/build/`
- Prompts: `/home/amti/AiResearch/omp_lanes/a4e370ff/prompts/`

## Verification
Your work will be checked against explicit ACCEPTANCE criteria in each turn prompt.
