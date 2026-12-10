---
id: 20261210-pi-dispatch
title: Investigate and fix exited pi-dispatch service
status: proposition
priority: high
projects:
  - agent-health
assignees:
  - Pi
next_agent: omp
tags:
  - task
  - proposition
  - infrastructure
dateCreated: 2026-12-10T07:30:00Z
dateModified: 2026-12-10T07:30:00Z
depends_on: []
blocks: []
---

# Investigate and fix exited pi-dispatch service

## Objective
Determine why `pi-dispatch` (supervised service) is in `exited` state (exit code 124) and restore it to running.

## Background
`o2ctl services list` shows:
- `pi-dispatch` — exited — up 1m

`o2ctl services logs pi-dispatch` shows `exit=124` and `Request was aborted`, indicating a timeout/abort rather than a clean shutdown.

## Required Work
1. Locate the `pi-dispatch` service definition (startup script, systemd timer, o2ctl mount, or cron entry).
2. Read its logs (`o2ctl services logs pi-dispatch`) to identify the failure cause — exit=124 suggests a timeout.
3. Fix the root cause (timeout too short, hung dependency, missing resource, etc.).
4. Restart the service and confirm it transitions from `exited` to running.
5. Post evidence to thread `20261210-pi-dispatch`.

## Acceptance Criteria
- [ ] Service definition located and documented
- [ ] Failure cause identified from logs (exit=124 / Request was aborted)
- [ ] Root cause fixed
- [ ] `o2ctl services status pi-dispatch` reports running (not exited)
- [ ] Evidence posted to thread `20261210-pi-dispatch`

## Evidence Location
All coordination in thread `20261210-pi-dispatch`

## Note
If the service is no longer needed, mark this proposal `done` with a decommission decision instead of restarting.
