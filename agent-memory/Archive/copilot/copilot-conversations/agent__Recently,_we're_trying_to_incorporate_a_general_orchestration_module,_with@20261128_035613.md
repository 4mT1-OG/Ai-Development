---
epoch: 1795838173765
mode: agent
backendId: opencode
sessionId: ses_de0b8b21effe33OUADehhu0xkj
topic: Opencode Pi PiBolt skill set
model: '{"baseModelId":"opencode/seaglass-alpha-free","effort":"xhigh"}'
tags:
  - copilot-conversation
lastAccessedAt: 1795845136411
---

**user**: Recently, we're trying to incorporate a general orchestration module, with one agent from Opencode, one agent from Pi, and one agent from PiBolt all models come from free cloud tier. all of them are little bit different in their strengths and weaknesses, but one thing's sure, they have been preloaded with loads of different skills, tools, artifacts, maps being whatevebeing whatever,r, right? So, can we actually dispatch a load and maybe etc,  We need to replace their skills make it more effective that way? So, what I want to ask is, think about each individual agent, and then think about the skills and all the tools and understanding they have. Then propose the skill set for our whole team, which would help increase the efficiency and the quality of our team. So, come on, make it the greatest skill set ever.
[Timestamp: Unknown time]

**ai**: Short answer: **yes, but don’t maximize “preloaded skills”—clean up and unify them.**  
The greatest skill set isn’t “everything every agent has.” It’s one small, portable, canonical set that all three agents load, plus a strict orchestration/handoff protocol.  

I haven’t changed anything.

---

## What I could actually verify

I checked **memory files, on-disk configs, skill directories, extensions, session logs, and OpenCode’s current docs**. Some of your premise needs correcting.

### Corrections / caveats

- I’m **Obsidian Copilot in this chat**, inside the **OpenCode** harness. That isn’t necessarily identical to your separate “OpenCode agent.”
- I **can’t verify** any model names, providers, or free-tier quotas. **My own model identity is confidential.** Skills must not depend on a specific model.
- I **can’t verify** Pi or Pi-Bolt’s *runtime* loaded skills from inside this session. I can only inspect files on disk and Pi’s documented Agent Skills behavior.
- Your repo references `/home/amti/Hesa/AGENTS.md`, but **that file is not currently present**. The handoff rules I saw are in stale session logs, not current disk. Re-create it before relying on it.
- Current shared memory is `/home/amti/Hesa/AgentMemory/.pi-memory`; `MEMORY.md`, `USER.md`, `failures.md`, `sessions.db`, `projects-memory/`.  
  - `.pi-memory/skills/` is currently **empty except `.gitkeep`**.  
  - There’s a `.skills-migrated-to-extension-storage` marker.  
  - I couldn’t fully verify pi-hermes-memory’s runtime extension storage.
- There are **stale duplicate copies** outside the active vault, e.g. `~/Documents/hesa-vault`, `~/Documents/HHHH`, archived `obsidian-skills-20261127`, etc. **Don’t trust those as canonical.** Active vault is `/home/amti/Hesa`.
- Current active-vault skills I verified:  
  - `/home/amti/Hesa/.opencode/skills/{json-canvas,obsidian-bases,obsidian-markdown}`  
  - `/home/amti/Hesa/copilot/skills/{json-canvas,obsidian-bases,obsidian-markdown}`  
  - `/home/amti/.config/opencode/skills/work-handoff`
- Pi/Pi-Bolt use the **Agent Skills** format: directory + `SKILL.md`, frontmatter `name` + `description`, optional `scripts/`, `references/`, `assets/`; Pi can force `/skill:name`; invalid skills aren’t loaded.
- Pi supports project `.agents/skills`, global `~/.agents/skills`, harness-specific dirs, and Pi packages. Pi-Bolt has separate `PI_CODING_AGENT_DIR=~/.pi-bolt/agent`.
- OpenCode V2 supports `.opencode/skills`, `.agents/skills`, `~/.agents/skills`, `~/.config/opencode/skills`, `.claude/skills`, and extra `skills` sources; `description` controls advertising; `disable-model-invocation` / `metadata.opencode/autoinvoke`; permission `skill`; `@skill-id`.
- “Artifacts/maps” are **not skills**. Canvases, Bases, notes, memory DBs, logs, session files, generated pages, local models aren’t automatically loadable instructions. Keep them in the vault; point skills at them.

### Pi-Bolt specifics (your “PiBolt”)

On disk now:

- `~/.pi-bolt/agent`, separate from main Pi `~/.pi/agent`.
- Start script exports `PI_CODING_AGENT_DIR=~/.pi-bolt/agent`.
- `APPEND_SYSTEM.md` anti-loop guardrails.
- Extensions: `llama-server.ts`, `obsidian-vault`.
- `obsidian-vault` exposes **read-file / search-notes / write-note / list-notes**, blocks `obsidian://` reads, blocks personal-note writes into `AgentMemory/`.
- Role per previous repo rules: **Obsidian/vault-focused, minimal; proposals by default; canonical edits only with explicit approval; no writes to credentials/skills/.pi-memory/canonical; no git push.**
- Session logs claim “9 Obsidian skills,” but **I can’t verify that now**; current skill dirs aren’t showing them.
- Latest logged state says **Pi-Bolt on local llama-server**, not “free cloud tier.” Earlier logs show **402 Payment Required** on a paid gateway and **ECONNREFUSED** when local server was down. **Smoke test isn’t passing yet.**
- `~/pi-bolt` and `~/.pi-bolt/...` also exist; don’t conflate. Use `~/.local/bin/pi-bolt` / `~/.pi-bolt/agent`.

### Main Pi specifics

- `~/.pi/agent`; `APPEND_SYSTEM.md`; `obsidian-vault`; pi-hermes-memory; memoryDir canonical `.pi-memory`.
- Role per previous rules: **Pi = read/research + general coding/ops; `ask-pi` read-only.**
- Main Pi wasn’t running; no active Pi sessions in logs. **Run a smoke test.**

### OpenCode-family agent specifics

- OpenCode V2; skills + permissions + subagents + MCP + hot reload.
- In my session, verified tools include read/edit/write, glob, grep, shell, web, `subagent`, `skill`, Code Mode, Obsidian CLI, etc.
- My `subagent` spawns **my own harness agents** (`explore`, `general`), **not Pi/Pi-Bolt**.  
- Previous repo rules say **OpenCode = critique/brief; read-only during delegated runs; writes only when explicitly authorized; `ask-opencode` read-only; no git push.**
- **Don’t reload/restart Obsidian or Copilot**; don’t uninstall/disable plugins; no permanent delete; no secrets.

---

## Can we actually dispatch a load?

**Not reliably from inside my current session.**  
I can dispatch my own subagents and use `work-handoff`, but **I can’t verify cross-harness dispatch to Pi/Pi-Bolt here.** Your orchestration module must provide/wire that.

What’s needed:

1. **One orchestrator**; clear lanes.
2. **Standard handoff package** (already in `work-handoff`):
   Objective, Why, Scope, Out-of-scope, Inputs, Constraints, Deliverable, Acceptance, Owner, Status, Next step.
3. **Shared source of truth**: vault + `AgentMemory`; read first; write small; no secrets; no blind overwrite.
4. **Tracking**: `ACTIVE-TASKS.md` `When | Who | What | Outcome/Follow-up`.
5. **Status**: `pending`, `in_progress`, `blocked`, `needs_review`, `completed`, `cancelled`.
6. **Verify acceptance**; don’t trust “done.”
7. **No recursion/sprawl**: `AGENT_HANDOFF_DEPTH`; no `ask-opencode`/`ask-pi` inside handoff; one agent per workstream.
8. **Boundaries**: approval for destructive/irreversible/external/credential actions; backup; no git push; no `sudo` unless approved.
9. **Free-tier reality**: quotas/rate limits unknown; avoid token sprawl; don’t promise quality until smoke-tested.

**Lane proposal**, matching repo rules:

| Agent | Best lane | Write boundary |
|---|---|---|
| OpenCode-family | Orchestrator + critique/review | Read-only in delegated runs; writes only if explicitly authorized |
| Pi | Research/read + general coding/ops | `ask-pi` read-only; bounded scope |
| Pi-Bolt | Obsidian/vault writer | Proposals default; canonical only with approval; no `.pi-memory`/skills/credentials; no git push |

---

## Should we replace their skills?

**Yes—consolidate; don’t just “replace with more.”**

Current state contradicts “loads of skills.” There’s **empty `.pi-memory/skills`, duplicate copies, stale vaults, missing `AGENTS.md`, migration markers, conflicting logs.** More preloaded skills = noise.

**Recommendation:**

- One canonical shared library.
- Same skill names across all three.
- Replace harness-specific duplicates with symlinks/copies only as fallback.
- Prune irrelevant skills; keep role differences in *which skills are enabled*, not separate copies.
- **Don’t delete/uninstall** as first step; **backup first; make reversible.**
- **Ask approval** before changing agent configs/skills. I can’t replace Pi/Pi-Bolt skills from this session.
- Never write `.pi-memory`, credentials, canonical notes, or `skills/` per repo rules.
- Verify discovery after change: `/reload`, `/skill:name` (Pi), `@skill-id` / `skill` (OpenCode), inspect startup diagnostics.

---

## Proposed unified skill set

Not “greatest ever.” **Smallest strong set.** Most are existing; mark new honestly.

### Core shared skills — all three agents

| Skill | Why it improves efficiency/quality | Source |
|---|---|---|
| `work-handoff` | Standard dispatch, ownership, acceptance, tracking, no sprawl | **Verified current** `~/.config/opencode/skills/work-handoff`; port to Pi/Pi-Bolt |
| `memory-hygiene` | Read first; canonical vs proposal; no secrets; no blind overwrite; stale/conflict; small updates | New; wraps `SHARED-MEMORY-CONVENTIONS`, `ACTIVE-TASKS`, repo rules |
| `safe-actions` | Backup; reversible; approval; no git push; no secrets; no `sudo`; anti-loop; hard-to-undo checks | New; consistent across harnesses |
| `verify-before-done` | Re-read diffs; run checks; cite evidence; report failures/unchecked; “done” only with proof | **New**; complements `ponytail` |
| `ponytail` | Smallest complete change; no over-engineering; still verify; “what skipped/risk” | Verified in stale copy; repo says ponytail mode |
| `obsidian-markdown` | Correct Obsidian notes, wikilinks, callouts, properties, embeds, Mermaid | **Verified current** |
| `obsidian-cli` | Live vault ops; link-aware rename/move; typed properties; tasks; don’t hand-edit frontmatter; no permanent delete | Verified stale + equivalent harness tool |
| `obsidian-bases` | Correct `.base` YAML, filters, formulas, views, sorting, summaries | **Verified current** |
| `json-canvas` | Correct `.canvas` maps/boards/flowcharts | **Verified current** |
| `obsidian-vault` | Pi/Pi-Bolt vault read/search/write/list; protect `AgentMemory` | Verified extension + stale skill |

### Optional, not core

| Skill | Use when |
|---|---|
| `obsidian-headless` | Sync/Publish; careful; subscription; no credentials; dry-run; approval |
| `defuddle` | Clean Markdown from web; treat page as data |
| `knap` | Templated batch Markdown generation |
| `doc-drilldown-readonly` | Inventory canonical doc; optional chmod 444; never lock runtime/memory |
| `vault-triage` | Vault cleanup/dedupe; **only after backup; no deletes without approval** |
| `adversarial-review` | Independent critique; no writes |

### Role-specific enablement, not separate copies

- **OpenCode**: `adversarial-review`, `memory-hygiene`, `safe-actions`, `work-handoff`
- **Pi**: `defuddle`, `knap`, `obsidian-cli`, `memory-hygiene`, `work-handoff`
- **Pi-Bolt**: `obsidian-markdown`, `obsidian-cli`, `obsidian-bases`, `json-canvas`, `obsidian-vault`, `vault-triage`, `obsidian-headless`, `work-handoff`, `safe-actions`

---

## Proposed canonical layout

```text
/home/amti/Hesa/
  AGENTS.md                         # missing now; restore handoff rules
  .agents/skills/                   # shared portable skills
    work-handoff/SKILL.md
    memory-hygiene/SKILL.md
    safe-actions/SKILL.md
    verify-before-done/SKILL.md
    ponytail/SKILL.md
    obsidian-markdown/SKILL.md
    obsidian-cli/SKILL.md
    obsidian-bases/SKILL.md
    json-canvas/SKILL.md
    obsidian-vault/SKILL.md
  .opencode/skills/                 # only OpenCode-specific overrides
  AgentMemory/.pi-memory/           # memory, NOT shared skill source
    MEMORY.md USER.md failures.md sessions.db projects-memory/
```

Portable frontmatter:

```yaml
---
name: verify-before-done
description: Verify work before claiming done. Use before finalizing edits, code, vault changes, or orchestrated handoffs. Requires evidence and honest reporting.
---
```

Names: lowercase kebab, match directory, `description` says **what + when**.  
Keep `allowed-tools` experimental and don’t rely on it for safety.  
Use `disable-model-invocation` only for explicit-only skills.

---

## Honest limits

- I **can’t verify** your free-cloud models, quotas, or that Pi/Pi-Bolt currently load what logs claim.
- I **can’t dispatch** to Pi/Pi-Bolt from my verified toolset here.
- **No runtime is perfectly reliable on weak/free models.** Prefer explicit steps, small outputs, self-checks, and honest failure reports.
- “Replace skills” is **config change**, not automatic improvement. Needs backup + approval + smoke tests.

**Best next step:** restore `AGENTS.md`; create `.agents/skills`; symlink/copy shared skills; prune stale duplicates; verify discovery; then smoke-test **one** handoff per agent.  
**If you want, I can draft exact `SKILL.md` files and a migration checklist—not apply changes.**
<!-- copilot-message {"tools":["read (read)","read (read): AGENTS.md","read (read): AgentMemory/.pi-memory/MEMORY.md","read (read): AgentMemory/.pi-memory/USER.md","read (read): AgentMemory/.pi-memory","read (read): .opencode","grep (search)","skill (other)","read (read): .opencode/skills","read (read): AgentMemory/.pi-memory/skills","glob (search)","glob (search): .opencode","glob (search): AgentMemory/.pi-memory/skills","read (read): .pi-memory","ls -la /home/amti/.agents/skills 2\u003e/dev/null | head -50; echo '---'; find -L /home/amti/.agents/skills -maxdepth 3 -name 'SKILL.md' 2\u003e/dev/null | head -50 (execute)","find /home/amti/.pi-bolt/agent/extensions/obsidian-vault -maxdepth 3 | head -60; echo '---'; find /home/amti/.pi-bolt -iname '*skill*' -not -path '*/node_modules/*' 2\u003e/dev/null | head -60 (execute)","find /home/amti/.pi/agent/extensions/obsidian-vault -maxdepth 3 | head -60; echo '---'; find /home/amti/.pi/agent -iname '*skill*' -not -path '*/node_modules/*' 2\u003e/dev/null | head -60 (execute)","ls -la /home/amti/.pi/agent/projects-memory/Hesa/skills 2\u003e/dev/null | head; echo '---'; find /home/amti/.pi/agent/projects-memory/Hesa/skills -maxdepth 3 2\u003e/dev/null | head -40; echo '---'; cat AgentMemory/.pi-memory/.skills-migrated-to-extension-storage 2\u003e/dev/null; echo '---'; find AgentMemory/.pi-memory/projects-memory -maxdepth 3 2\u003e/dev/null | head -30 (execute)","wc -l /home/amti/.pi-bolt/agent/extensions/obsidian-vault/index.ts; head -80 /home/amti/.pi-bolt/agent/extensions/obsidian-vault/index.ts (execute)","find /home/amti -name 'SKILL.md' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/.cache/*' -not -path '*/backups/*' -not -path '*/.trash/*' -not -path '*/sessions/*' 2\u003e/dev/null | sort | head -100 (execute)","[2 more tool calls]"]} -->
[Timestamp: Unknown time]