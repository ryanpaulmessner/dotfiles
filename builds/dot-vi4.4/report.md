# dot-vi4.4: Open Factory Spec and work sources

Sources were read on 2026-12-12. Spec repo HEAD was `a2e08ab586` (2026-12-10); examples repo HEAD was `3d3bc5df1f` (2026-12-12). Claims are tagged **[verified]** (read in the cited source) or **[inferred]**.

## Sources

- Spec: [SPEC.md](https://github.com/warpdotdev/open-factory-spec/blob/main/SPEC.md), [README](https://github.com/warpdotdev/open-factory-spec/blob/main/README.md), [schemas/](https://github.com/warpdotdev/open-factory-spec/tree/main/schemas) (`automation`, `webhook`, `runner`, `worker`, `factory`, `common`), and `docs/{factory,workers,automations,webhooks,runners}.md`.
- Examples: [warp-factory-examples](https://github.com/warpdotdev/warp-factory-examples) — README, every `automation.md`, and the `warp-default-blueprint`, `linear-to-pr`, `jira-to-pr`, `github-assigned-issue`, `blueprint-human-gate`, `blueprint-linear` and `self-hosted-worker` examples.
- Warp docs (append `.md` to any URL for markdown): [automations](https://docs.warp.dev/factories/automations/), [automation-triggers](https://docs.warp.dev/factories/automation-triggers/), [webhooks](https://docs.warp.dev/factories/webhooks/), [connect-your-factory](https://docs.warp.dev/factories/connect-your-factory/), [how-factories-work](https://docs.warp.dev/factories/how-factories-work/), [blueprints/gates](https://docs.warp.dev/factories/blueprints/gates/), [blueprints/stages](https://docs.warp.dev/factories/blueprints/stages/), [factory-api](https://docs.warp.dev/factories/factory-api/), [factory-mcp](https://docs.warp.dev/factories/factory-mcp/), [factory-home](https://docs.warp.dev/factories/factory-home/), [runners](https://docs.warp.dev/factories/runners/), [self-hosting](https://docs.warp.dev/factories/self-hosting/), [factory-as-code](https://docs.warp.dev/factories/factory-as-code/), and the [OpenAPI document](https://docs.warp.dev/openapi.json).
- Not read: Warp blog posts, the per-integration pages (`integrations/linear` and others), the examples' validation scripts, and the scorer/benchmark schemas.

## Caveat: the examples are not OFS 0.1

- **[verified]** The examples README says they "use Warp Factories schema version `v1alpha1` and are not directly interchangeable with Open Factory Spec `0.1` documents".
- **[verified]** Example files use `schemaVersion: v1alpha1`, `workerRole: FOREMAN`, `alias` and `workerDefaults.workerHost`. OFS 0.1 requires `schemaVersion` const `"0.1"`, lowercase `foreman`, and rejects unknown keys.
- **[verified]** Warp's published `v1alpha1/factory.schema.json` contains no `^x-` pattern. Its top-level keys include Warp-only ones such as `alias`, `hooks`, `experimental` and `selfImprovement`.
- **[inferred]** An OFS tree that uses `x-` keys may fail Warp validation. I checked only the factory document, not the other v1alpha1 schemas.

## 1. How a unit of work arrives

### What the spec states

- **[verified]** The only intake construct is `automations/<name>/automation.md`. Its frontmatter requires `triggers` (min 1). Optional keys are `displayName`, `enabled` (default true), `worker`, `stage`, `model`, `harness`, `runner`, `secrets`, `mcpServers`, `requiredRepos`. The Markdown body is "the run prompt dispatched when a trigger fires".
- **[verified]** Each trigger requires `provider` and `event`, with optional `filter` and `schedule`.
  - `provider` is any non-empty string; schema examples are `github`, `gitlab`, `linear`, `jira`, `slack`, `schedule`, `webhook`.
  - `event` is any non-empty string; schema examples are `pull_request_opened`, `issue_created`, `cron_fired`, `received`.
  - `filter` is an unconstrained object: "Provider- and event-specific filter predicates combined with logical AND. Absent keys act as wildcards."
- **[verified]** SPEC §5.4: "Specific provider/event names and filter keys are runtime-defined."
- **[verified]** Schedules: `provider: schedule` with `event: cron_fired` must declare `schedule.cron` (five-field UTC, or `@daily`, `@hourly`, `@every 1h`), with optional `schedule.name`. Non-schedule triggers must not declare `schedule`.
- **[verified]** Target: `worker` (defaults to the foreman) or `stage`, mutually exclusive. `stage` requires a blueprint and forbids per-run overrides. SPEC §5.3: "Disconnected stages are permitted and may be entered directly by stage-targeted automations or benchmarks."
- **[verified]** `webhooks/<name>.yaml` requires `secretName`. Optional keys: `authMode` (`token` default, `url-token`, `signature`), `signatureScheme` (examples `standard-webhooks`, `github`, `stripe`, `sentry`, `pagerduty`, `vercel`), `deliveryIdHeader`, `enabled`.
- **[verified]** `factory.yaml` has `integrations: [{type: <non-empty string>}]`, with examples `slack`, `linear`, `jira`, `microsoft-teams`. The spec gives it no semantics beyond "External integration providers attached to the Factory."
- **Silent.** The spec defines no manual or direct-prompt intake, although the README says "Work can arrive directly from Slack or an issue tracker". It also defines no event payload format, no way for a webhook to be referenced from a trigger, no delivery or dedupe semantics, and no way for an event's data to reach the worker.

### What Warp's runtime defines

All **[verified]** from [automation-triggers](https://docs.warp.dev/factories/automation-triggers/). Matchers are a plain list (shorthand for `in`) or `{in, not_in}`. Unknown events, keys and operators are rejected.

| Provider | Events | Filter keys |
| --- | --- | --- |
| `linear` | `issue_created`, `issue_labeled`, `issue_assigned`, `issue_state_changed`, `comment_created`, `agent_session_created` | `team_ids`, `project_ids`, `labels`, `state_ids`, `assignee_ids`, `mentioned_user_ids`, `creator_ids`, `issue_ids`, `keywords`; aliases `teams`, `projects`, `states`, `issues` |
| `github` | `issue_created`, `issue_labeled`, `issue_assigned`, `issue_commented`, `issue_mentioned`, `pull_request_{opened,ready,reopened,closed,merged,labeled,assigned,commented,mentioned,synchronized,enqueued,dequeued,review_requested,review_submitted}`, `push`, `check_suite_completed`, `workflow_run_completed`, `commit_status`, `check_run_rerequested`, `check_suite_rerequested` | `repos`, `labels`, `assignees`, `authors`, `mentioned`, `keywords`, `base_branches`, `branches`, `paths`, `pr_numbers`, `review_states`, `conclusions`, `workflows`, `skip_bots` |
| `jira` | `issue_created`, `issue_labeled`, `status_changed`, `agent_session_created`, `app_mentioned` | `project_keys`, `labels`, `status_ids`, `keywords`, `jql` |
| `slack` | `app_mention`, `message_dm`, `message_posted`, `reaction_added`, `member_joined_channel` | `channel_ids`, `user_ids`, `keywords`, `emojis`, `item_user_ids`; aliases `channels`, `users`, `itemUsers` |
| `gitlab` | `bot_mentioned`, `merge_request`, `push` | `repos`, `actions`, `base_branches`, `branches` |
| `azure_devops` | `pull_request_*`, `work_item_{created,assigned,labeled,mentioned}` | `repos`, `base_branches`, `work_item_types`, `labels`, `assignees`, `authors`, `mentioned` |
| `teams` | `app_mention`, `message_posted` | `team_ids`, `channel_ids`, `user_ids`, `keywords` |
| `factory` | `work_item_stage_changed` | `stages`: `TRIAGE`, `SPEC`, `IMPLEMENT`, `REVIEW`, `COMPLETE`, `CANCELLED` |
| `schedule` | `cron_fired` | none authored |
| `webhook` | `received` | `webhook_ids` (exactly one UID, not the file name), `payload` (JSON pattern with `in`, `not_in`, `exists`, `contains`) |

Other Warp intake paths, all **[verified]**:

- **Webhook delivery contract.** `POST` JSON of at most 256 KB to `https://app.warp.dev/webhooks/w/WEBHOOK_UID`. Accepted deliveries return `202` with `delivery_id`. Dedupe identity is the `deliveryIdHeader`, then the provider header, then `X-Warp-Delivery-Id`, then a body hash. "No ordering guarantee … and no reply or thread continuation."
- **Direct dispatch.** `POST /factory/{uid}/runs` takes `prompt` (required), `title`, `ticket_ref`, `ticket_url`, `branch`, `attachments`.
- **Factory MCP.** `send_task` (factory, title, note), plus `get_task`, `list_tasks`, `message_foreman`, `get_conversation`, `complete_task`.
- **Manual.** "Clicking **New** on the factory's Runs page"; "Direct requests go to the foreman."

### Trackers in the examples and how a ticket is referenced

- **[verified]** GitHub Issues appear in most examples (`issue_labeled` with `labels: [factory-ready]`, `issue_assigned`, `issue_mentioned`). Linear appears in `linear-to-pr`, `sdlc-issue-to-pr` and `warp-default-blueprint` via `agent_session_created` with `teams: [...]`. Jira appears in `jira-to-pr` via `agent_session_created` with `project_keys: [YOURKEY]`. Slack appears via `app_mention`, `message_dm`, `reaction_added`.
- **[verified]** No trigger carries a ticket reference. The automation body is static prose, such as "The session's issue is the work item" or "Review the triggering pull request"; the runtime attaches the event context.
- **[verified]** Worker prompts pass references onward as prose: "Dispatch the implementation agent with the issue identifier and URL" (Linear) and "with the work item key" (Jira, where the PR title must start with the key).
- **[verified]** Warp's API reference form is `ticket_ref` as `<source>:<id>` (for example `linear:PAY-123`, `jira:PROJ-456`), with an optional `ticket_url`. Omitting it mints an "adhoc reference".
- **[verified]** `get_task` resolves a task from "a task or run URL, a GitHub pull request, a Slack permalink, a Linear or Jira issue, or a branch name".

## 2. Data describing the work inside a run

- **[verified]** Stage `inputs` is `type: string`: "Prose description of context the stage expects from prior work." Stage `outputs` is `type: string`: "Prose description of results the stage must return for downstream edges."
- **[verified]** SPEC §5.3 gives the only passing rule: for a different-worker stage the scope's worker "dispatches it as a **child run**, passing `inputs` from context and reading `outputs` from the child's result". Same-worker stages run inline in one session.
- **[verified]** Warp confirms the typing: "Inputs and outputs are instructions, not typed schemas."
- **[verified]** Edge `when` is a "natural-language condition evaluated by the scope's worker".
- **[verified]** OFS has no ticket id, ticket URL, branch or status field in any schema. Branches and PRs appear only inside prose `outputs`, for example "The PR URL, head commit, changed files, and check results."
- **[verified]** Warp's runtime carries them outside the definition files. The `FactoryTask` object has `uid`, `title`, `description`, `ticket_source`, `ticket_id`, `conversation_id`, `blueprint_stage`, `outputs` (artifact kinds `PULL_REQUEST`, `EXTERNAL_REFERENCE`, `SCREENSHOT`, `FILE`) and `current_run`. `FactoryRunRequest.branch` selects a head. Webhook runs get "a platform envelope that names the webhook and delivery ID and attaches the full JSON body as `event-payload.json`".
- **[verified]** Tracker write-back is prompt and skill behaviour, not spec:
  - `linear-to-pr` README: "When Warp claims an agent session, an issue … may move automatically to the team's started state … The foreman makes no additional status transitions unless you add them to `workers/foreman/worker.md`."
  - `skills/linear/SKILL.md`: "prefer the issue's status to show implementation progress"; "Delegation and run completion alone do not advance or close an issue"; call `report_external_reference` with `reference_type: "linear_issue"`.
  - Jira foreman: "Do not change the work item's status or assignee unless the requester asked you to."
  - GitHub examples post progress as issue comments.
- **[verified]** Completion is explicit in Warp. The default foreman prompt says "Nothing else completes a task for you, so a task that you never complete stays open forever" (`complete_task`), and "Completing the Factory task does not require closing a linked issue."

## 3. Gates and "which stage is this work item at"

- **[verified]** A gate (`blueprintGate`) requires `prompt` ("Instructions for what to present to the human reviewer and what decision is needed") and `outputs` ("Expected response vocabulary that the stage's outgoing edges can reference"), with optional `when`. SPEC: "the stage pauses until a human response satisfies `outputs`. Outgoing `to` edges may reference gate answers by gate name."
- **Silent.** The spec does not say where the question is posted, who may answer, how the answer is delivered, or how a paused run is persisted or resumed.
- **[verified]** In Warp, gates are answered "in the original conversation with the foreman", meaning the Slack thread, Linear session or GitHub issue.
  - The foreman declares inbox attention kinds `spec_review`, `pr_review`, `question` (the API enum adds `answer_question`, `blocked`, `failed`), shown under Home's "Waiting on you".
  - Whether a reply counts is the agent's judgement: "A question or unrelated reply is not a choice."
  - Follow-up automations route replies back: "Continue the matching work item and pending blueprint stage. If a … gate is waiting, treat only an explicit choice as answering it."
- **[verified]** OFS records no stage position. It defines no run, task or state object. The README only says a blueprint lets you "visualize where work is in flight".
- **[verified]** Warp records it on the task: `blueprint_stage` is "The task's current stage in its Blueprint (for example, work/implement). Null if the task has no Blueprint, routing is unavailable, or the Blueprint has not started or has completed."
- **[verified]** The older `stage` enum (`TRIAGE`, `SPEC`, `IMPLEMENT`, `REVIEW`, `COMPLETE`, `CANCELLED`) is a "Legacy task lifecycle stage that does not track Blueprint progress", yet it is what the `factory` / `work_item_stage_changed` trigger filters on.
- **[verified]** "Existing work retains the blueprint selected when its run started, even after you apply a definition change."

## 4. Local runtime and runners

- **[verified]** The spec repo contains only docs and schemas; there is no reference runtime. The README names Warp Factories as the implementation and says "Teams and tool authors can build their own compatible runtimes". I found no announced or planned local runtime in the sources read; blog posts were not searched.
- **[verified]** Runner fields are `description`, `setupCommands`, `instanceShape.{vcpus,memoryGb}`, `capabilities.computerUse`, `platform.os` (`linux` default, `macos`, `windows`), `platform.arch` (`x86_64`, `aarch64`), `platform.linux.{dockerImage, registryCredentialSecretName}`, `platform.mac.version`.
- **[verified]** A Linux runner, including the default when `platform` is omitted, must declare `platform.linux.dockerImage`. There is no "local" or "host" runner type. `docs/runners.md` calls runners "cloud sandboxes"; the schema says only "Execution environment specification for runs".
- **[verified]** `runner` is optional on `workerDefaults` and workers, so a tree with no `runners/` directory is valid (`blueprint-human-gate` has none).
- **[inferred]** A local runtime can ignore runners, or read an `x-` key on the runner file (allowed by `patternProperties`) to mean "run on the host". macOS and Windows runners need no image.
- **[verified]** `harness.type` examples are `oz`, `claude-code`, `codex`, `gemini`, `pi`. `harness.auth.source: environment` means "ambient runtime environment variables".
- **[verified]** Warp's nearest thing to local is self-hosting: `oz-agent-worker` with Docker, Kubernetes, Direct ("Run tasks on the worker host") or Command backends, routed by `workerHost` (a v1alpha1 key, not in OFS 0.1). It "requires an Enterprise plan" and "Warp hosts the control plane". With Direct, the runner's `dockerImage` and `instanceShape` are "Ignored".
- **[verified]** Factory MCP's "Continue a task locally" is a hand-off into your own checkout and "doesn't claim, lock, or pause" the task. It is not a runtime.

## 5. What a local markdown tracker needs

The tracker's tickets have id, title, type, status, parent, blocked_by, labels.

### (a) Acting as a work source

What the spec allows, all **[verified]** as schema-valid:

1. **Custom provider.** `provider: <tracker>` with events of the tracker's choosing and any `filter` keys, since names are "runtime-defined". For example:
   ```yaml
   triggers:
     - provider: foreman        # any non-empty string
       event: ticket_ready      # any non-empty string
       filter: { types: [feature], labels: { in: [factory-ready] } }
   ```
2. **Webhook.** A `webhooks/<name>.yaml` (needs `secretName`; `deliveryIdHeader` for dedupe) plus `provider: webhook`, `event: received`.
3. **Schedule (pull).** `provider: schedule`, `event: cron_fired`, with a body that tells the foreman to query the tracker for ready tickets. This needs no extension at all.
4. **Stage-targeted entry.** `stage: <name>` in place of `worker`, to enter a blueprint mid-graph.
5. **Tracker tools for workers.** `mcpServers.<name>.command` (stdio, with `args`, `env`) or a `skills/<tracker>/SKILL.md`, and optionally `integrations: [{type: <tracker>}]`.

What the tracker would have to emit — **[inferred]**, since the spec is silent on payloads:

- A small set of events, each with a stable delivery id for dedupe. Modelled on Warp's catalogue: created, labeled, status-changed, commented.
- A ticket reference per event. Warp's precedent is `<source>:<id>` plus a URL; a local equivalent is the id plus the file path. The automation body is static, so the runtime must inject this.
- The fields filters match on: `type`, `labels`, `status`.
- A readiness decision. OFS has no dependency or parent concept, so `blocked_by` must be resolved on the tracker side (emit only unblocked tickets, or expose a "ready" query for option 3).
- `parent` has no OFS counterpart. Warp's guidance is "Prefer one coherent work item per request", and its default foreman prompt speaks of "independently owned subtask" issues.

What the tracker would have to accept — **[inferred]** from the examples' write-back behaviour:

- Read by id (title, body, comments, labels, status).
- Append a progress note or comment.
- Attach an external reference (PR URL, branch).
- Change status or labels, and close with a reason.
- Receive a human reply as a follow-up event so an open gate can be answered.

Spec silence here: payload-to-run delivery, dedupe, linking follow-ups to the owning run, manual dispatch, and any guarantee that one ticket maps to one run.

Portability **[verified]**: Warp rejects unknown event names, so option 1 is OFS-valid but not Warp-valid. To feed Warp, the tracker would POST to a webhook or call `POST /factory/{uid}/runs` with `ticket_ref`.

### (b) Recording a ticket's current blueprint stage

- **[verified]** The spec offers no place for this. The only stable keys are stage names: "Globally unique across the entire blueprint", no `/`, and not `start`, `end` or `foreman`.
- **[verified]** `x-` keys are allowed on `factory.yaml`, `blueprint`, each stage, each gate, each conditional edge, each trigger, and runner, worker and webhook documents. SPEC recommends one namespaced key, for example `x-warp: { ... }`.
- **[inferred]** That gives two workable pieces:
  1. *In the factory tree:* a per-stage mapping such as `x-<tracker>: { status: in_progress }` on `blueprint.stages.<name>`, and on gates something like `{ status: waiting }`, so the runtime knows what to write when it enters a stage or opens a gate.
  2. *In the ticket:* a field of the tracker's own (the ticket file is not an OFS document, so `x-` is only a naming courtesy) holding factory name, stage name or scope path (Warp's shape is `work/implement`), the open gate name if any, and a run or conversation id. A `stage:<name>` label is the low-tech alternative.
- **[inferred]** The runtime, not the spec, must write that field on every transition. Warp's precedent is a server-held `blueprint_stage` plus a `factory` / `work_item_stage_changed` event. A local equivalent is a runtime-defined event such as `provider: <tracker>`, `event: stage_changed`.
- **[inferred]** Pin the blueprint version with the stage, because Warp states work keeps "the blueprint selected when its run started".
- Spec silence: run identity, persistence of paused gates, who may answer a gate, terminal states (Warp's `COMPLETE` and `CANCELLED` are runtime concepts), and any mapping between blueprint stages and tracker statuses.
