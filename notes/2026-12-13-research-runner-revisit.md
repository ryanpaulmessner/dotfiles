# Should a runner read the factory blueprint now?

**No. Finish coordinator startup and test dispatch in dotfiles first.** Docket already prints which approved tickets fit. The December 13 records show work that never reached the coordinator. They don't show a coordinator repeatedly leaving eligible work idle after a successful read. A runner would still need to handle two coordinators competing for the last build slot.

## What changed after the pilot

The owner approved one checklist trial in `dot-q-dcbcbf6b1353a99b`. After six disagreements, `dot-q-b6e3ab664ee7ea12` kept the corrected draft manual until wake-ups and limits existed. `dot-q-13e610654f9f7b71` approved PR #28 only. Both prerequisites now exist.

- The owner grants Go directly or through an ancestor epic. `docket ready --go --json` lists approved, ready work in priority order. A ticket's direct mark alone misses inherited permission. Worktrees share marks and the repo limit under the Git common directory's `docket/`. Another clone does not. The global limit lives in user config. See docket `docs/specs/docket.md`, decisions 31 to 33.
- The **Go** tab and `ready --unmarked` show the owner's choices, newest first, excluding **Not now**. They are never launch inputs. The installed CLI lists the flag in `ready --help`. The tab has scratch evidence in `docket-dnc.37.13/report*.md`, but the ticket was still open at inspection.
- `docket capacity --json` already returns `next` after counting live ticket labels against both limits. Zero pauses starts. With no limits, `remaining` is null. Missing live data also gives null, but no `next` candidates. This read reserves nothing. See `docket-dnc.30.4/report.md` and the docket README, “Keeping work moving”.
- The open window batches newly ready Go IDs. It prefers a live coordinator label in the main checkout, then a sole top-level foreground agent without a ticket, then configured addresses. Ambiguity stops delivery. A new coordinator gets one catch-up batch. Window startup with an existing recipient can be silent. Answers go first to the matching live asker, otherwise as a pointer to the coordinator. A saved answer survives failed delivery. See decisions 22b and 22c and `docket-dnc.40/report.md`.
- `sk-bmf` merged in skills PR #18. `dispatch` checks `next` before each start, labels the terminal, and checks again. Overlap means naming siblings in briefs, not waiting. `sk-d3m` and `sk-hvo` were in progress. The former adds `coordinator-start <repo path>`, reuse of a labelled coordinator, an initial `orient` and queue read, and instructions for wake-ups. The latter retires the duplicate stale-claim check while retaining diagnostics for blocked marks. See `sk-q-22acb866e8ad6ad0` and `skills/dispatch/SKILL.md`.

Two draft rules now need correction before anyone treats `builds/dot-dev/blueprint-draft.yaml` as instructions. Drop the file-overlap veto in `x-house.parallel` and `select`. For automatic selection, require effective Go even when a question defines scope. Keep `loop.md` as the stage record. The first report explains why Open Factory Spec 0.1 `when` text cannot enforce these rules.

## What went wrong on December 13

I searched docket `builds/*/report*.md` and checked the incidents against tickets, skills lessons, and Git history. Report references below omit `builds/`. The shared `docket-dnc.11/loop.md` lists terminals across repos, not outcomes. Two entries for a build name do not prove a duplicate start. Counts below use different units and should not be added.

| Observation | Evidence | Would a launch runner have prevented it? |
| --- | --- | --- |
| Four of five answer notices never arrived. All five answers persisted. | `docket-dnc.27` and its report. The old guard rejected `done`. A timeout alone doesn't prove loss or explain every miss. | No. A fresh question read can recover the answer. A loop watching only ready tickets cannot. |
| One dead coordinator address stranded five Go marks. | `docket-dnc.40` and `sk-d3m` describe the same incident. The scratch replay delivered one batch of five to a replacement. | An independent poller could have found the work, but a runner waiting for the same notice would not. Live routing and the opening read address this directly. |
| One stale claim hid one Go mark and suppressed its wake-up. | `sk-ol2` names `sk-9ro.3`. `docket-dnc.39/report.md` explains the old `open` filter. | No. Polling the old queue returned the same omission. With complete live data, docket now flags `stale_claim` when no labelled build exists. Check ownership before reuse. |
| Two branch allocations reused IDs. | In docket, `21c0d2a` and `d89f39a` used `.22`. `beb64ef` and `85da209` used `.30.5`. Repairs `50c3d82` and `570e4f6` moved three tickets, including the displaced `.30.6`. | No. These collisions precede selection. File tickets once in the main checkout. |
| Eight merges named `stack/tip`, including two updates from main. One documented regression followed conflict resolution. | `git log 82e57b6 --merges --oneline --grep='stack/tip'` in docket. `docket-dnc.26/report-r2.md` shows the reopen test failing after `e090cde`. | No. Eight integrations are not eight failures. Parallel starts still require conflict resolution and fresh checks on the combined branch. |

## Three options

| Option | What it takes and what the coordinator stops doing | Risk |
| --- | --- | --- |
| A. Keep the checklist | Finish `sk-d3m` and `sk-hvo`. Startup and discovery replace manual addressing. The coordinator still reads the queue, prepares briefs, and launches through Herdr. | A freed slot may go unnoticed if no ticket enters the queue. Check again at build retirement. |
| B. Print a decision once | A skills script could join `capacity.next` with readiness, ownership, and loop evidence. Print a candidate or a specific reason to wait. This removes manual comparison, not launch. | A new `docket next` that only lists IDs duplicates `capacity`. A printed plan can go stale before use. |
| C. Run selection in skills | A loop could read a pinned blueprint's `select`, `prepare`, and `build` route, reject unknown routes, and use named checks instead of interpreting prose. It would prepare and launch eligible builds without coordinator intervention. | Requires exclusive claims, shared slot accounting, revocation checks, and recovery after an uncertain launch. Two repos can both see the same free global slot. |

Putting C inside docket would violate decision 22b and the spec's factory runtime non-goal. The notice exceptions grant no launch authority. Herdr runs terminals, docket records decisions, and skills connect them. No runner may grant Go, start unmarked work, exceed either limit, publish, or merge. Review, try-it, and approval of the exact PR remain separate coordinator duties.

Before C, every launcher would need to share one admission protocol across repos. Serialize the final ownership, Go, and capacity checks with slot reservation and launch. Count pending starts until their labels appear. Stop on uncertain ownership or delivery and reconcile the terminal, branch, worktree, and loop before retrying. A repo lock alone cannot protect the global limit.

## First slice: five dispatch decisions in dotfiles

Try A after `sk-d3m` lands. Use one coordinator and existing owner-approved work. Record the trigger, `next`, live owner, decision, and any manual prompt in the existing loop. Read state at startup, on notices, and when a build retires. For answer or merge notices, verify the question or forge record first. Never treat a message as permission.

Use this decision table on each fresh read. It has no persistent runner state. First matching row wins.

| Condition | Coordinator action |
| --- | --- |
| Live data is incomplete, ownership is ambiguous, or another launcher may take the last slot | Hold and reconcile. Do not infer idle capacity. |
| No effective Go, a blocker, unresolved scope, or ID absent from `next` | Skip the ticket and record why. |
| A stale claim or prior round exists | Match labels, worktree, branch, and report. Recover existing work or confirm release before reconsidering. |
| Eligible and unowned | Prepare an isolated brief, recheck Go and capacity, launch once through dispatch, verify the label, and reread capacity. |

Replay a duplicate wake, a withdrawn mark, and a full limit only in scratch. Expect no duplicate, unauthorized, or over-limit starts. If the same comparison mistake recurs twice in five decisions, try B. If starts only stall when slots free up, fix that trigger instead. Keep the earlier report's threshold for C: ten scripted builds across two repos with continued unexplained waits, plus safe crash, competing-launcher, duplicate-wake, and reopened-approval tests. These are proposed checks, not trial results.
