# dot-dev: let dispatch read the factory first

13 December 2026 · Decision draft · [Blueprint](blueprint-draft.yaml)

**Use the blueprint as a checklist for the coordinator on one approved ticket.** Wait until the docket window works in the pilot repo and that repo has switched its checks. Keep the existing Claude Code session. It reads the route, launches one interactive pi build in Herdr and records progress in docket. Ryan sees the current stage, evidence and pending decision. Nothing watches the queue yet.

The biggest choice is who may start work. `docket ready` answers which tickets have no blockers. It says nothing about permission to spend money, take a worktree or publish. A watcher that launches everything ready would remove a human decision that `dispatch` requires. [T, H, C]

## What the file means

I read Warp's published **Open Factory Spec 0.1**, not the Warp product example dialect. The [spec](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/SPEC.md) and [blueprint guide](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/docs/blueprints.md) describe the following contract.

- A factory is a directory rooted at `factory.yaml`. It declares `schemaVersion: "0.1"`, name, repositories and worker defaults. A blueprint is optional. Worker identity comes from `workers/<name>/worker.md`. Its frontmatter declares settings and its body gives instructions. Exactly one worker has role `foreman`. This is the orchestrator, unrelated to the old ticket CLI. Other roles include `triage`, `spec`, `implement`, `review`, `verify` and `custom`. A role does not grant permissions. [§§1–5.2, common schema]
- Defaults select one model or harness. Workers can override them. Worker skills take precedence over shared factory skills. A stage names a worker, not a model. With a blueprint the graph governs spawning, so omit `spawnableBy`. [§§4–5.3]
- The root worker is the foreman. `start.to` enters a sibling stage. Stages have globally unique names, a prompt or nested scope, and ordered transitions to siblings or `end`. Each scope needs a route to `end`. A stage with the scope's worker runs inline. A different worker gets a child run. `inputs`, `outputs` and `when` are text, not a typed API or executable predicates. Ordered named human gates pause for a response. A response can be a rejection. [§5.3, guide, factory schema]
- Automations can target workers or stages via triggers, including schedules. Event names and filters depend on the runtime. A stage target cannot override its model. OFS `runners` describe execution environments, not a queue consumer. Webhooks, scorers and benchmarks are optional. A scorer doesn't replace review or approval. [§§5.4–5.8]

There is no standard ticket, ready queue, dependency solver, lease, parallel fan-out, durable approval store, retry policy or Herdr protocol in those resources. The house must supply them where needed. `x-house` is a permitted extension, not portable enforcement. Don't infer OFS compatibility from a Warp `v1alpha1` example or assume Warp will run this draft.

## One project can produce many builds

The draft covers project work. It can start at `spec` or at `select` for approved tickets. After planning it takes **one** selected slice through close-out. Re-enter selection for the next slice. Keep the epic and dependency graph in docket rather than generating a new blueprint stage per ticket. No need to create an empty ticket to hold a spec interview. Small chat-only changes, exploratory `wayfinder` work and repos with their own build loop stay outside this route. [H]

The table describes a cut-over repo. `B/` means `builds/<primary-ticket>/` in the main checkout. Resolve rounds with `docket doc path … --next`. `Q` means a ticket-linked file under `questions/` there. Use `stage` for the current blueprint name only after selection and claim. Record the transition evidence and round in `B/loop.md`. Do not invent a ticket status per stage. [D8–15, C]

| Stage and entry | Who acts and what permits exit | Record and difference from OFS |
|---|---|---|
| `spec`: Ryan invokes `/tight-spec` for a project | Coordinator interviews Ryan, bounds scope, records checks, runs builder check. Draft goes to design, not implementation. | `docs/specs/<slug>.md`. No ticket or Q yet. User invocation and conversational decisions are outside the graph. |
| `design-pack`: bounded draft | Coordinator shows data, state, flows, UI or justified omissions. Wait for user-invoked checks where needed. Ryan approves the displayed pair or sends it back. Separately ask whether to split, unless explicitly invoked. | `docs/specs/<slug>.design.md` and `<slug>/` assets. Approval stays in conversation before ticketing. No inferred permission from approving an idea. |
| `tickets`, `file-tickets`: approved pair and permission to split | Coordinator proposes vertical slices, seams, checks and blockers. Ryan must approve the plan before creation. Verify epic, children and edges, run `docket check`, give rundown, pause for pushback and explicit implementation request. | `tickets/` and dependencies. Drafting and filing are separate so a completion gate cannot authorize an earlier write. OFS doesn't create the frontier. |
| `select`, `prepare`: implementation requested | Coordinator checks the full `ready` result. Omit live-only and decision-blocked work. Group shared files. Ryan approves named scope. Recheck, claim `in_progress`, isolate one writer on a feature branch, pin base, brief and model. | `B/loop.md`, round brief and reserved report path. A missing scan is not an empty queue. Use one primary `ticket` label and list any companions in the loop. Selection and exclusion are house rules. |
| `build`: approved isolated brief | Coordinator starts interactive pi. Builder follows `implement`, tests at agreed seams, self-reviews, verifies and sends the report path. Escalate questions through coordinator. Require current message **and** matching complete file. | `B/report*.md`, evidence, diff and any authorized commits. Q for Ryan where needed. Herdr `done` only ends a turn. OFS child output doesn't prove delivery. |
| `review`, `correct`: current report | Coordinator reruns the gate, checks actual diff against base, reviews Standards then Spec plus Risk where applicable. Check rendered UX and formal rules where relevant. Return serious findings with fresh paths. Verify or make authorized commit only after passing. | `B/review*.md`, loop, gate output and SHA. Builder self-review is separate. Review stays inline. Reuse the owned build for corrections, not a fresh child per edge. Count rounds under `dispatch`. |
| `try-it`: visible change at clean commit T | Coordinator checks preview owner `try-it-<ticket>`, seed, screenshots and recording. Ryan tries T. Failure or findings return to build and review. New code needs new acceptance. Non-visible changes skip this stage. | `B/walkthrough.json`, report, media evidence, Q naming T. Keep preview available. OFS gates don't bind a SHA or manage preview lifetime. |
| `publish`: verified SHA with any required acceptance | Coordinator checks authority, branch and target. Push feature branch only, open or inspect matching PR. Use `pr` for summary, proof and merge danger. No forge ends at authorized commit. | `B/pr.md` or loop with URL, base and full head. Builder never publishes. A gate isn't a Git guard. |
| `merge-approval`, `integrate`: matching PR | Coordinator asks a separate `confirm` with PR URL as evidence. Ryan accepts that PR. Recheck current answer and head just before acting. Respect human-only merge repos and verify actual merge. Decline leaves work open, changes restart review via build. | Q and loop with merge proof. Bind head as an extra house rule beyond D21. A reopened answer cannot authorize a merge. |
| `close-out`: publication policy satisfied | Coordinator records evidence, clears stage, closes satisfied tickets with reason, checks tracker and handles ticket commits under branch policy. Clean owned previews before terminal removal. Verify cleanup before recording loop closed. | Ticket, loop and evidence. A build can retire while merge waits separately. OFS `end` alone never closes a ticket or authorizes cleanup. |

Sources for the rows: [H] `flow`, `tight-spec` §§4–5, `design-pack` Steps, `to-tickets` §§0,4–6, `implement` Per-ticket loop, `dispatch` Prepare through Close out and Dispatch from ready, `code-review` §§1–4, `verify-before-claiming` Gate and `pr` Sections. [D] decisions 7–22b and [P] Question and Flows.

### Where the reader has to make a decision

The current skills use offline foreman, chat and an interim Herdr view. Foreman rejects `stage` and `questions/`. Do not dual-write. Wait for repo cutover. The installed CLI exposes `ui`, `stage` and questions, but help alone doesn't prove window readiness or hook installation. D12 describes labels in `hc ls`; `dispatch` warns that filtering works even when JSON omits labels. Confirm with `hc get`. `building` is a live view with an `in_progress` fallback, not a stage or a lock. [D9,12,21,22b; H; C]

Keep interviews conversational. Once a ticket exists, the coordinator owns Q and relays the answer to the child. Read `question show` after a wake-up. `open`, `set_aside` and timeout mean wait. `needs_evidence` means supply proof and wait again. Withdrawal stops the request. Only Ryan answers or reopens. An answered question still needs an affirmative answer to authorize action. Reject ambiguous prose, stale SHAs and reopened approvals. D20 and the design show notification after writing. Under later D22b, keep delivery in external glue. Recovery must work if the terminal disappears. [D16–22b, P, C]

Use the existing Claude Code model for every coordinator stage. The skills don't pin a coordinator model. Only `build` uses pi, normally `openai-codex/gpt-6-astra`. `dispatch` chooses `anthropic/claude-opus-5-5` for complex work and governs provider availability, holds, limits and escalation after three stuck fix rounds. Record the actual pin and transitions. Don't encode billing policy twice. The current skills also require permission for subagents. A blueprint edge cannot grant that permission, override a narrower brief or bypass a repo guard. [H]

## Who reads it?

| Reader | Prerequisites and cost | Failure to guard against and ownership |
|---|---|---|
| A. Coordinator via `dispatch` | Lowest. A trusted, versioned copy, cut-over repo, usable window, `ready`, `stage`, questions and document paths. Existing `hc` launch, label, status and recovery support. Add a short reading checklist. | Manual drift and missed transitions. Record blueprint revision, stage, evidence and next gate in the loop. Coordinator connects the tools. No change to either program. |
| B. External scripts | Moderate. Start with a read-only next-step report over validated YAML, docket JSON and `hc` inspection. Add explicit one-shot launch only after ownership checks, a per-repo claim protocol and crash tests. | Two coordinators could pick the same ticket. Refuse uncertain ownership. Never execute `when` strings. Use a small tested set of named checks, leave judgment to the coordinator and reject unknown routes. Scripts own the connection, not a second tracker. |
| C. `docket run` watching ready work | Highest. Needs approved scope, exclusive claims, capacity limits, wake-up and restart rules, evidence checks, approval invalidation and a stable Herdr launch/recovery contract. Reconcile existing `in_progress` work before taking new tickets. | A built-in interpreter violates the runtime non-goal and D22b. A persistent watch also changes D2 even without a daemon. Prefer a separately installed foreground adapter outside both tools. A literal docket command needs explicit spec approval even for a forwarding shim. Never require Herdr for ordinary docket commands. |

For C, watch docket file changes, rescan approved work and recheck each candidate under the claim. Write the ticket stage through the CLI. Use Herdr only for child stages, not a terminal per inline stage. Leave review and gates with the coordinator. On restart, match repo, ticket, worktree, branch, address and labels against the loop before resuming. Never relaunch on an uncertain send or crash. Without Herdr, stop launching and leave the record readable. A watcher must not turn Herdr statuses into durable ticket facts. [D2,8,22b; R]

`dot-ie2` can wait. One foreman **definition** does not require one live coordinator globally. Route by repo, initiative and primary ticket, then record the responsible coordinator address in the loop. Keep a single owner per build across initiatives. Herdr spaces group terminals, not claims. After takeover, verify ownership and announce the new address before forwarding questions. [T, H, R]

### First slice and when to move on

After the window and cutover check, pick one already approved user-facing ticket. Have `dispatch` read `start`, worker, prompt, required inputs, outputs, ordered gates and `to` before each handoff. Leave interviews, tests, billing, launch recovery and Git policy in the skills. Show Ryan a preview card for SHA T and later a separate merge card. Demonstrate that changing T stops publication and reopening the merge answer stops integration. Recover the next step from the loop, question and Herdr address without launching twice.

Keep the launch procedure in `dispatch`: interactive pi with the brief in argv, `--bg --outlive-parent`, coordinator parent, isolated cwd, `ticket` and `herdr.space` labels. Check native live plus working or turn ≥ 1 within 60 seconds. Inspect failures instead of retrying. [H, R]

Proposed threshold: after five builds, script any repeated transcription mistake or missed handoff. Consider a watcher only after ten more scripted builds across two repos, if approved tickets still wait for manual dispatch. First demonstrate recovery after a crash between claim and launch, duplicate notifications, two competing coordinators and a reopened approval. Require zero duplicate launches or unauthorized advances in those tests. These are proposed criteria, not observed results.

## Decisions for Ryan

1. Start with A on one cut-over repo after the window check, without automatic queue consumption?
2. Keep one selected build per pass and require approval for named dispatch, even when the ticket is ready?
3. Use separate recorded try-it and merge approvals tied to the exact head, invalidating both on code changes?
4. Keep the first watcher external and defer both a built-in `docket run` and separate initiative coordinators until the pilot shows a need?

## Validation and limits

On 2026-12-13 I read upstream `main` at `a2e08ab586c0c962b19a74cec89781c8bd6f88fa`, dated 2026-12-10. I parsed the draft with PyYAML SafeLoader plus duplicate-key rejection. I used Ajv's 2020-12 validator with `strict:false`, registered [common.schema.json](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/schemas/common.schema.json) under its relative name and validated the whole mapping against [factory.schema.json](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/schemas/factory.schema.json). It passed. A separate graph walk reached all 14 stages and `end` from `start` and found only the two intended workers. That proves structural reachability, not correct interpretation of prose.

This is a factory manifest draft, **not a runnable factory tree**. To package it, name it `factory.yaml`, select the target repository and add these `worker.md` files. The frontmatter mappings passed the [worker schema](https://github.com/warpdotdev/open-factory-spec/blob/a2e08ab586c0c962b19a74cec89781c8bd6f88fa/schemas/worker.schema.json) in memory. Each needs `---` fences and a body.

| Path | Frontmatter mapping | Body responsibility |
|---|---|---|
| `workers/coordinator/worker.md` | `{workerRole: foreman, model: session-coordinator}` | Resolve this local alias to the approved existing session model before use. Own dispatch, questions, verification and publication. |
| `workers/builder/worker.md` | `{workerRole: implement}` | Inherit the default for ordinary builds. Follow only the assigned brief and report to the coordinator. |

A portable deployment must bind real models and supply skills inside the factory root. The extension doesn't install them or implement session reuse. I did not verify provider availability, Warp import, the live window, hook enforcement, cutover, concurrent claims or end-to-end execution. No builds or ticket changes were part of this research.

### Local primary sources read 2026-12-13

- **T**: `foreman show dot-dev` and `foreman show dot-ie2` in `~/dev/dotfiles`. Ryan's direction dated 2026-12-12.
- **D, P**: `~/dev/utils/docket/docs/specs/docket.md` and `docket.design.md`, working checkout HEAD `57cfbf2`. D22b dated 2026-12-13 takes precedence over the earlier design sketches.
- **H**: `~/dev/utils/skills/skills/<skill>/SKILL.md`, working checkout HEAD `f83e157`. Skill names and sections above. `foreman` Documents for project paths.
- **C**: installed docket 0.1.0, `docket help`, `docket --skill`, help for `ready`, `doc path` and `question new`. No `run` command listed.
- **R**: `hc --skill` and `hc run --help`, especially delivery, status, parent lifetime and recovery.
