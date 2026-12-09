---
name: conflict-resolution
description: Conflict detection, classification, and resolution mechanisms for multi-agent teams — semantic/policy/capacity/authority conflicts resolved via hierarchy, voting, or market mechanisms with deadlines, evidence packets, and conflict ledger
---

# Conflict Resolution Mechanisms for Multi-Agent Teams

Multi-agent teams ship conflicting work. Two subagents edit the same entrypoint, three lanes pick different models for the same interface, a reviewer blocks a turn that the plan author already approved. Conflict is normal — the failure mode is letting it stall the workflow or resolve it by whoever shouts loudest.

This skill is the decision procedure: detect the conflict, classify it, pick the right mechanism (hierarchy / voting / market), time-box it, record it, and move on.

## 1. Where conflicts come from (4 categories)

Classify every conflict into exactly one bucket before you pick a mechanism. The bucket determines the remedy.

| Category | What it is | Example | Typical remedy |
|---|---|---|---|
| **Goal** | Agents disagree on *what* to build or *which* outcome counts as done. | Lane A optimizes for latency; Lane B optimizes for correctness; the plan says both are acceptance criteria. | Hierarchy — the plan owner or orchestrator decides the single objective. |
| **State** | Agents disagree on *current* repo/runtime state — which files exist, what an API returns, which commit is HEAD. | Subagent X imports `src/main.js` that was deleted in Lane B's turn; two lanes write different `package.json` scripts. | Evidence packet + re-sync; re-read sources of truth, then merge or rebase. |
| **Interpretation** | Agents agree on the facts but disagree on what they *mean* or which rule applies. | Two reviewers read the same RULES.md line oppositely ("no CDNs" vs. "fonts are exceptions"); a turn says "verify independently" and the builder treats a self-report as verification. | Adjudication by the authority that wrote the rule; document the precedent. |
| **Resource** | Agents compete for a finite, exclusive resource. | Two lanes want the same port, the same GPU slot, the same reviewer at the same time, one write lock. | Market mechanism (bid/queue) or scheduler arbitration; never let both proceed. |

**Rule:** a conflict can belong to only one category at decision time. If it looks like two, pick the one whose remedy you can execute *now* and log the rest as a ledger entry.

## 2. The first design rule: classify before adjudicating

Never skip straight to "who wins." The mechanism must match the category:

- **Goal conflict** → hierarchy (someone owns the goal).
- **State conflict** → evidence packet + shared source of truth (not a vote).
- **Interpretation conflict** → the authority that owns the rule (not a vote).
- **Resource conflict** → market / queue / scheduler (not hierarchy, unless the resource is owned by one person).

Voting is the *least* common answer — it works only when the group shares the goal and state and is choosing among equally-valid options. Using voting for a goal or resource conflict just formalizes a stall.

## 3. When hierarchy is the right answer

Hierarchy means one named person/agent has final say and the rest commit. Use it when:

- The conflict is a **goal** conflict (one objective must win).
- The clock is running and the cost of delay exceeds the cost of a suboptimal pick.
- There is a clear owner: plan author, lane owner, orchestrator, or the human who wrote the brief.
- Precedent already exists and someone is ignoring it.

**How to run it:** the authority states the decision, the *why*, and the deadline for compliance in one message; dissenters log a ledger entry ("appeal noted, decision stands") and re-align their work. No re-litigating in the same turn.

**Anti-pattern:** escalating everything to the human. If the human must rule on every micro-conflict, the team is not autonomous — it's a bottleneck with extra steps.

## 4. When voting works

Voting is appropriate only when:

- Goal and state are agreed (everyone is building the same thing, same repo state).
- The choice is among **equally-valid** options (tabs vs. spaces, test framework A vs. B, vendor X vs. Y with comparable cost).
- The group will genuinely commit to the result, including the losers.
- The decision is reversible or low-stakes enough that a wrong vote is cheap.

**How to run it:** odd number of voters to avoid ties, time-boxed (e.g. 24h or one standup), majority wins, losers document acceptance in the ledger. Record the vote and the rationale — it becomes precedent for interpretation conflicts later.

**Do not vote on:** security policy, production deploys, spending, ownership of a resource, or anything where one person is accountable for the outcome.

## 5. When market mechanisms are better

Use a market/queue mechanism when the conflict is over a **finite, exclusive resource** and no single owner should monopolize it:

- Ports, GPU slots, review bandwidth, headless browser instances, write locks on shared files.
- Competing subagents want the same lane or the same model lane at the same time.

**How to run it:** each agent bids (explicitly or implicitly by cost/urgency), a scheduler allocates, losers queue or re-time their work. Publish the allocation so nobody duplicates effort. A market works best when bids are cheap and the queue is visible — if agents have to guess whether the resource is free, they'll double-book.

**Alternative:** time-slicing — give each agent an exclusive window on the resource rather than concurrent access.

## 6. How to keep conflict from stalling the workflow

A running plan does not wait on a human for every disagreement. Use these controls:

1. **Time-box every conflict.** Set a deadline at detection (default: one turn / one standup). Past the deadline, escalate to hierarchy automatically — do not let it drift.
2. **Default to proceed.** If the conflict does not block the current turn, mark it "deferred, ledger entry" and keep building. Block only when the conflict touches code the current turn ships.
3. **One appeal only.** A decision can be appealed once, to one level up. After that, the decision stands and the appeal becomes a ledger entry. Prevents ping-pong.
4. **Written decisions only.** Every resolution goes in the conflict ledger (who, what, category, mechanism, outcome, deadline). Oral agreements do not exist.
5. **Precedent cuts repeat conflicts.** When the same interpretation conflict recurs, the earlier ledger entry is the binding answer — no re-adjudication.
6. **Salvage over restart.** If a turn dies mid-conflict (silent process death, provider error), check what landed, run checks, write the missing ledger checkpoint yourself labelled orchestrator-written, and relaunch only the missing essentials. Do not re-fight the conflict.

## 7. A production architecture that holds up (6 components)

A production conflict-resolution service keeps the team moving without a human in every loop. Six components:

### 7.1 Conflict detector
Watches for the conflict signals: parallel edits to the same file path, diverging interface contracts across lanes, reviewer disagreement on a turn, two agents acquiring the same resource lock, acceptance criteria that contradict each other. Emits a conflict event with the parties, the artifact, and the detected category hint.

### 7.2 Classifier
Takes the detector event and assigns one of the four categories (goal / state / interpretation / resource). Uses the evidence: is the disagreement about *what*, *current state*, *meaning of a rule*, or *who gets the resource*? The category routes to the mechanism.

### 7.3 Router
Sends the classified conflict to the right resolver:
- Goal → hierarchy resolver (named authority).
- State → evidence resolver (re-sync sources of truth).
- Interpretation → rule-owner resolver.
- Resource → market scheduler / queue.

If the classifier is unsure, route to hierarchy with a flag "needs human review" — never drop the event.

### 7.4 Evidence store
Collects the packet each resolver needs: the conflicting artifacts (file diffs, interface specs, log lines, RULES.md lines), the classifier's reasoning, and any prior ledger entries on the same topic. Resolvers read only from here — no re-litigating facts.

### 7.5 Ledger
Append-only record of every conflict: id, timestamp, parties, category, mechanism, evidence ref, decision, decision-maker, deadline, compliance status, appeal status. This is the team's conflict memory and precedent source. Queried by `conflict-id`, `artifact`, `category`, and `status`.

### 7.6 Timeout engine
Every conflict gets a TTL at detection. When it expires without resolution, the engine auto-escalates: hierarchy decision or default-to-proceed. Emits an escalation event so the team sees stalls before they become dead time.

**Data flow:** detector → classifier → router → resolver → ledger; evidence store feeds the resolver; timeout engine watches every open conflict and fires escalation events back into the router.

## 8. A practical rule set

These are the rules to run by, in order of precedence:

1. **Classify first.** Every conflict gets exactly one of the four categories before any remedy is discussed.
2. **Match mechanism to category.** Hierarchy for goals, evidence for state, rule-owner for interpretation, market/queue for resources. Voting only among equally-valid options with shared goal and state.
3. **Name the authority.** Every conflict has one named decider at detection time. If you can't name one, the orchestrator is the decider.
4. **Time-box.** Default deadline is one turn or one standup. Expired conflicts escalate to hierarchy automatically.
5. **Write it down.** Decision, category, mechanism, outcome, deadline all go in the conflict ledger. Oral agreements are not decisions.
6. **One appeal.** Appeal once, to one level up. After that, the decision stands.
7. **Precedent binds.** Repeat interpretation conflicts are answered by the earlier ledger entry — no re-adjudication.
8. **Default to proceed.** Non-blocking conflicts become deferred ledger entries; the turn keeps running.
9. **No double-booking.** A finite resource has one holder at a time, allocated by the market scheduler or time-slice windows.
10. **Salvage, don't restart.** A turn that dies mid-conflict keeps what landed, writes its own ledger checkpoint, and relaunches only missing essentials.

## 9. Further Reading

- The `subagent-driven-development` skill (Rulings, not stalls; preflight conflict scan; authority the plan argues from).
- The `work-handoff` skill (source-of-truth on conflict: task record > referenced artifact/path > chat; human control/approve/cancel/resolve conflicts).
- The `omp-orchestration` skill (multi-lane orchestration, spending gates, verification discipline — context in which these conflicts surface).
