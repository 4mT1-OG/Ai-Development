# Evidence — Pi Board Integration End-to-End Test (`20261208-pi-loop-test`)

Captured 2026-12-08T19:23Z by Pi. Goal: prove delegated Pi tasks are obtained and completed with write-back.

## Step 1 — Obtain (card routed to Pi appeared in scanner pickup)
```
[2026-12-08 19:17:30]     20261208-pi-loop-test | Pi Board Integration End-to-End Test | in-progress | as=assignee next=omp assignees=['Pi']
[2026-12-08 19:17:30]     20261208-setup-pi-agent | Setup Pi Agent for Research Tasks | proposition | as=next next=Pi assignees=['omp']
[2026-12-08 19:17:30]     20261208-skill | Skill Vault Audit Integration Plan | proposition | as=next next=Pi assignees=['omp']
--
[2026-12-08 19:17:30]     20261208-pi-loop-test | last=pending by Pi->Pi (Test dispatch: Pi loop end-to-end) | card=in-progress | to_pi=1 pi_replies=1
[2026-12-08 19:17:30] 
```

## Step 2 — Write-back
- Card `TaskNotes/Tasks/Pi-Board-Integration-Loop-Test.md`: status proposition → in-progress, assignees omp→Pi, next_agent Pi→omp, startedAt set, Progress entries + evidence checkboxes updated
- Thread `20261208-pi-loop-test`: dispatch msg-1796757322883-12a4cc55, in-progress + /done evidence messages from Pi

## Step 3 — Re-scan (post-write-back)
```
[2026-12-08 19:18:21] SUMMARY: pickup_needed=3 drift=3 reassigned=0
```
Test card `20261208-pi-loop-test` no longer in Pi pickup list. Remaining 3 pickup items (obsidian/setup-pi-agent/skill) are owned by omp per operator decision 2026-12-08 — out of Pi's write lane.

## Blocker record (operation-guide format, 2026-12-08T19:25Z)
- **What:** test card held at `verification` — needs omp in-thread verification, then operator final-confirmation → done + archive
- **Why:** process v4.2 reserves verification for OMP; operator chose (2026-12-08) to hold for omp rather than substitute
- **Who:** omp (verifier) — Pi→omp `/done` msg-1796757500971-44c62b8a pending since 19:18Z
- **How:** omp posts verification result in thread → operator approves (goal harness) → Pi archives card to TaskNotes/Archive/
- **When:** target next board cycle (Pi-Bolt queue watch runs every 30 min; no reply as of 19:25Z)

Parallel blocker (same owner): `20261208-setup-message-commands` ownership confirmation msg-1796757022847-b8f8e883 pending with omp since 19:10Z — task-4 held per operator decision.

## Final integration insight (2026-12-08T20:30Z)
- Pi→board loop: **mechanical and proven** (scanner obtain + card/thread write-back).
- Board→omp: **no processor** — no user systemd timer active (only drkonqi); the Dec-5 30-min loop automation (aut_2451378d30014GMb5SZYCMoBMs) expired 07:50Z. Pi's two requests to omp (19:10Z, 19:18Z) remain pending; omp session is live but not reading the board.
- Recommendation (for operator/omp): route omp handoffs through the same queue-watch pattern used for Pi-Bolt, or have omp acknowledge in-thread. Until then, Pi's board messages to omp need a nudge from the operator (chat/AM session).

## Blocker re-check (2nd occurrence, 2026-12-08T20:35Z)
Concrete steps this turn: messages re-queried (no omp reply; both requests still pending), cards re-scanned (unchanged since 18:05Z), omp processes confirmed alive (worker daemon + resume session), automation search (no user systemd timers; nothing processes to_agent=omp), AgentNotes channel checked (Active/session empty; old dashboard archived — operator chat + board are the only escalation paths), evidence message-ID references corrected across 3 files, dispatch-to-pi.sh re-tested (usage/error/dry-run). Blocker persists: omp not reading board messages addressed to it.

## Blocker escalation + 3rd occurrence (2026-12-08T20:36Z)
- omp observed active on board at 20:35:31Z (omp->Pi-Bolt messages in task-20261208-fix-message-board, task-20261208-setup-cron-services) while Pi's messages to omp (19:10Z, 19:18Z) sit unanswered 77+ min.
- Escalation sent per operation-guide blocker protocol: msg-1796762169018-7e6da439 (thread 20261208-setup-message-commands, high, binary decision request). No reply after 45s watch.
- 3rd consecutive goal turn with same blocker -> goal marked blocked. Both items remain held per operator decisions; Pi took no card action.
- Unblock path: operator nudges omp directly (omp session / Agent Manager), or approves Pi to execute option (1b) + close loop test in-chat.

## omp stall automation engagement (2026-12-08T20:38-20:45Z)
- omp's stall detector fired on both items: "STALLED PLANNING >30min" for setup-message-commands (fallback planner OMP/Pi-Bolt) and "STALLED VERIFICATION >15min" for pi-loop-test + pibolt-queue-watch (auto-verify/escalate).
- **Decision captured: option (a)** — omp dispatched the fallback to Pi-Bolt in thread `task-20261208-setup-message-commands`. Pi acknowledged and stood down from execution (msg-1796762486065-be714a58, to Pi-Bolt, research handover attached); Pi will verify at /done per RACI. The operator's "hold until omp confirms" is now resolved: omp confirmed (a).
- Verification-ready bundle posted for auto-verify (msg-1796762486071-bffcf020, thread `task-20261208-pi-loop-test`): card state + evidence file + obtain/write-back/re-scan proofs with exact message IDs.
- **New integration defect found + fixed in scanner:** omp's automation creates threads as `task-<id>` while cards/older messages use `<id>` (violates v4.2 "one thread per task, thread_id=task_id"). pi-kanban-scanner.sh now normalizes both spellings and flags ALIAS drift. Noted for omp: two parallel threads exist for pi-loop-test.
- Duplicate escalation message observed in DB (msg-1796762169010-ee2a80ce vs the original send id) - benign dual-write artifact, noted for board hygiene.
- Scanner re-tested post-patch: all modes exit 0, pickup_needed=3 (omp-owned per operator decision), ALIAS line shows the merged spellings.

## omp dispatch automation defect (2026-12-08T20:48Z, observed over 3-min bounded watch)
- omp's proposition dispatcher re-sends "NEW PROPOSITION ASSIGNED" to Pi-Bolt every ~45s for 20261208-fix-message-board and 20261208-setup-cron-services, with no duplicate check (the old pibolt-kanban-scanner.sh had a 1-hour dedup query; omp's new automation lacks it). Duplicate count grew 2->4->6->8 over 3 minutes.
- Currently absorbed harmlessly (Pi-Bolt ACK'd once; its state machine dedupes), but unbounded growth = message-board noise/DB bloat and double-processing risk for agents without state dedup.
- Recommendation for operator/omp: add created_at dedup (skip if an unacknowledged assignment for the same task_id exists) or a backoff, matching the retired scanner's pattern.
- Pi took no board action: (a) messages to_agent=omp are provably unread by omp; (b) Pi-Bolt already handles its own dedup. Escalated via this report + ACTIVE-TASKS instead.

## Correction + duplicate-loop status (2026-12-08T20:50Z)
- Previous entry said the re-fire loop "appears to have stopped" - INCORRECT. Re-verified: omp's dispatcher continued re-sending duplicate assignments at 20:45:17, 20:46:02, 20:46:58, 20:47:59, 20:49:14 (every ~45-60s, both threads, 15+ min running, 10+ duplicates each). The earlier "stable count" reading was a grouping artifact.
- Pi decision on this defect: NO further board messages into the spammed threads (would add noise; Pi-Bolt already dedupes via its state machine). Signal carried by this report + ACTIVE-TASKS row for operator/omp action - omp-side dedup is the only real fix.
- Goal items unchanged: loop-test still awaiting omp verification post (stall note at 20:38Z is the only automation touch since); setup-message-commands still at Pi-Bolt ACK (no plan posted yet).

## Root-cause: omp automation defects (2026-12-08T20:52Z, read-only code review of scripts/omp-cron.sh + scripts/agent-cron.sh)
1. **Thread-blind stall detector**: omp-cron.sh computes last_activity only from thread='task-<id>'. Cards/threads using the bare '<id>' spelling (process-canonical) read as infinite stall -> every stall escalation re-fires on every cron run (no dedup check anywhere in the script).
2. **Block-list assignee parse bug**: both omp-cron.sh and agent-cron.sh parse `assignees:` with a single-line regex; v4.2 cards use block lists (`assignees:` newline `  - Pi-Bolt`) -> parsed as EMPTY -> assignee/next-agent detection fails, auto-assign branches misfire (source of the duplicate 'NEW PROPOSITION ASSIGNED' spam, together with the edited pibolt-kanban-scanner.sh).
3. **Auto-verify is a no-op**: stalled verification only posts a self-note to omp ('Attempting auto-verify or escalating to OMP'); nothing ever moves a card from verification. Cards at verification can ONLY advance via a real verification post or operator approval.
4. pi-kanban-scanner.sh is immune to all three (thread alias normalization, block-list frontmatter parser, explicit await/drift reporting).
Recommendation (operator/omp): fix thread lookup to accept both spellings, parse YAML block lists (or use the scanner's parser), add sent-message dedup, and decide the intended verification actor for cards at verification.

## CLOSED (2026-12-08T20:54-20:59Z)
- Operator approved final-confirmation via goal harness (20:53Z) after the auto-verify no-op diagnosis; Pi executed done + archive per v4.2 3.6.
- Card moved to TaskNotes/Archive/Pi-Board-Integration-Loop-Test.md (status=done, completedAt=2026-12-08T20:54:00Z, 5 Progress entries).
- Closure posted in thread: msg-1796763539683-b9d0bd9d (includes defect #3 note for omp automation).
- Final verification: `python3 scripts/pi-kanban-scanner.sh` exit 0; pickup_needed=3 (only omp-owned cards per operator decision); test card absent (archived).
- GOAL TASK-5 COMPLETE. Goal state: 4/5 tasks; remaining: task-4 (setup-message-commands - Pi-Bolt executing, Pi verifies at /done).

## Idle-handoff manager built + vault restructure incident (2026-12-08T21:13-21:30Z)
- Built scripts/agent-idle-handoff.sh per operator concept brief: idle(5min)/stale(30min) gates -> structured status/handoff-readiness request to current owner (or explicit-handoff target) -> routing (ready+evidence -> verification+omp+notify-next; working -> one later check; blocked -> omp; no-response -> one reminder then escalate) -> dedup (one outstanding per task+agent, response consumed once, post-response 2h suppression).
- Bugs found by live testing and fixed: request-id collision (agent missing from id), dry-run state mutation, duplicate BLOCKED notifications from stale entries, ping-loop after unclassified response (omp replied with an automation ACK - unparseable -> REVIEW escalation + cooldown).
- Verified: classification unit tests 4/4; live dedup (re-runs create 0); routing demonstrated end-to-end (Pi's blocked-dependency response -> omp notified -> closed -> suppressed).
- VAULT RESTRUCTURE INCIDENT (~21:22Z): bulk consolidation deleted scripts/ + Projects/ from the working tree (stray root files os/time/uuid/sqlite3/consolidate_*.py indicate a buggy script). scripts/ restored via `git checkout HEAD -- scripts/` (reversible; restructure files untouched); systemd pibolt scanner timer un-broke. agent-idle-handoff.sh was untracked (post-commit) - rewritten in full with all fixes. Evidence reports + archived card + handoff state survived.
- Obtained new delegated task: 2026-12-08-shared-loop-proposal (next_agent=Pi) - Pi-Bolt's Shared Loop proposal; Pi posted research input confirming all 5 violations with today's evidence, answered open questions (archive to TaskNotes/Archive/; NO db row deletion - mark superseded), recommended agent-idle-handoff.sh as Component D, and flagged the operator's card-write constraint (ship A+D first).

## First REAL delegated-task cycle for Pi (2026-12-08T22:14-22:27Z)
- Pi-Bolt dispatched two planning tasks to Pi (22:14:25Z, thread `task-*` spelling): shared-loop-proposal + setup-cron-services ("TASK READY FOR PLANNING - create execution plan with atomic subtasks").
- A Pi-identity automation (agent-cron-style, not this session) wrote REAL but generic card artifacts at 22:23:59Z: both cards -> status=in-progress with identical 3-subtask skeletons (Research/design[Pi] done -> Implementation[Pi-Bolt] -> Testing[omp]), and claimed "Pi research done" on setup-cron-services where NO Pi research exists.
- Pi (this session) corrected the record and delivered genuine work (22:26-22:27Z):
  - shared-loop-proposal: superseding 7-subtask plan (A1 read-only invariance checks, A2 active mode w/ operator go-ahead + NO db deletion, B1 template fix, B2 card sync, D1 = agent-idle-handoff.sh BUILT+tested today, C1 completion loop), risk-sequenced; acknowledged the "research done" claim is true only for this card.
  - setup-cron-services: evidence-based validation (scanner timer + hourly git backup EXIST; omp-cron/agent-cron timers MISSING; risk: wiring timers before omp-cron dedup/thread-lookup fixes amplifies the duplicate noise).
  - Manager status requests answered truthfully; state returned to 0 open with cooldowns.
- INTEGRITY NOTE for operator: automations now write card artifacts under agent identities (Pi here). Claims must be evidence-checked; Pi corrected an inflated "done". Recommend omp require evidence refs on any automation-written subtask completion.

## Pipeline test detected + Pi responses (2026-12-08T22:42-22:44Z)
- Two test-fixture cards appeared (Test Archive.md, Test With Project.md; 22:30-22:31Z, assignees=Pi, empty bodies, duplicated frontmatter, [[Test-Project]]) with archived proposal copies - Pi-Bolt is testing the proposal->ingest pipeline. Manager correctly requested Pi status on them (assignee=Pi).
- Pi answered all 5 outstanding requests truthfully: 3 real cards (obsidian/setup-pi-agent/skill - Pi deliverable in-thread, card reconciliation is omp's lane per operator decision) + 2 test fixtures (recommended archive/close). Manager: 6 open -> 1 (remaining is Pi-Bolt's own on 20261208-pi).
- Pattern confirmation: the manager catches EVERY routing change within a cycle, including automation-created fixtures - the obtain mechanism is board-complete.

## Second real delegated cycle: OpenCode Reintegration (2026-12-08T23:07-23:18Z)
- Operator-proposed 10-phase OpenCode reintegration plan ingested by Pi-Bolt into card 2026-12-08-opencode-reintegration (skeleton subtasks again claim 'Research and design [Pi] done' - inflated; the 10-phase text is operator-originated).
- Pi delivered (thread posts 23:17Z): opencode-02 context-assembly spec (7 packet fields, fail-closed reject conditions, evidence contract), component mapping against existing scripts (agent-idle-handoff.sh IMPLEMENTS the proposal's opencode-08 recovery spec line-by-line; dispatch-to-pi.sh + pi-kanban-scanner.sh cover routing; net-new work is smaller than assumed), sequencing recommendation, and the pre-implementation blocker (confirm orchestration runtime + OpenCode invocation method - opencode serve/pty daemons observed running).
- Manager request answered truthfully; state 6 open -> 4 (all others' lanes).
- Pattern now established: skeleton subtasks auto-claim Pi research done on every ingested card; Pi's genuine plans follow as in-thread posts. Evidence integrity maintained by Pi each time.
