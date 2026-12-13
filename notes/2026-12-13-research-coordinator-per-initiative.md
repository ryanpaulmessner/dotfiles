# One coordinator per active repo, not per epic

Keep one coordinator responsible for each active repo. Give it a Herdr space and run approved tickets in parallel as child builds. If an epic needs sustained design or integration work, try one short-lived lead build before adding another coordinator.

[dot-ie2](../tickets/dot-ie2.md) asks whether each initiative needs its own coordinator. If an initiative means a new repo, [dot-7zo.17](../tickets/dot-7zo.17.md) already covers onboarding and the decision to assign a coordinator. The remaining question is whether two epics in **one repo** need independent authority to launch and publish work.

## What runs today

On 2026-12-13, `hc ls` and `hc get` showed three different parents for builds in docket, skills, and form-engine. The docket parent also owned dotfiles builds, including this one. Only the skills parent had `role=coordinator`. The docket parent's foreground folder was outside the checkout. Local docket config named it as the global fallback and specified separate addresses for skills and form-engine. These observations establish who ran builds, not who received each notice.

Docket merged PR #74 on 2026-12-13 at `82e57b6`. The installed CLI rejected `docket coordinator --json` as an unknown command during this check. The routing below describes the merged source, not a delivery test of the running window.

- Docket matches the main checkout's exact path against the foreground folder, or the launch folder if unavailable. It prefers `role=coordinator`, then a single foreground agent without a parent or `ticket` label. A tie at the winning step stops delivery. Only zero candidates permits the per-repo fallback, then the global one. A space name never enters the choice. See docket `crates/docket-core/src/coordinator.rs` and `docs/specs/docket.md`, decision 22c.
- A Go mark can cover an epic. The open window notifies the repo coordinator when tickets become ready and catches up a new coordinator with one list. It also reports PR merges and closures. A notice does not launch a build. See docket `README.md`, including "Start a coordinator", and `crates/docket-window/src/wake.rs`.
- A build sends questions and report paths to the address in its brief. The coordinator asks the owner and relays the answer. For docket questions, the CLI and window save the answer first. They notify the original live asker if its name still matches and the agent is in front. Otherwise the coordinator gets a pointer without answer text. Failed delivery leaves the answer available for manual resend. See docket decision 22b and skills `8706bd5`, `skills/dispatch/SKILL.md`.

## Option 1: Keep one coordinator per repo

No new docket route or Herdr feature is needed. Skills ticket `sk-d3m` remains open, but the owner accepted defaults in `sk-q-22acb866e8ad6ad0`. The proposed `coordinator-start` script opens a named repo space in the main checkout, labels the coordinator, and starts `orient` before handling Go. It focuses an existing labelled coordinator instead of starting another. I would also check for a sole unlabelled incumbent before launch so a new label cannot silently take over.

Keep `dispatch`'s separate worktree and space per build. On a wake, check `go-state.py` for hidden marks and `docket ready --go` for approved work. Launch only a ticket in `docket capacity --json`'s `next`, label it `ticket=<id>`, then check capacity again. The coordinator owns review, publication, and cleanup. See `dispatch`, "Dispatch from ready" and its close-out steps.

If visual grouping matters, `herdr.space=<id>` can put builds in the coordinator's space. Without `herdr.tab`, each gets a new tab. That would require changing `dispatch` to verify removal of the build's tab instead of expecting its space to disappear. Closing a space ends the terminals in it. Closing the app window or using `app.restart` leaves terminals running. See `herdr-app --skill`, "Show something when asked".

`hc --skill` describes templates as commands plus instructions. `hc templates` returned none. `dispatch` chooses the model per build and starts children with `--outlive-parent`. This protects a separate build when its parent exits, not when its own pane closes. After loss, `hc keep` can resume a supported program or return a shell. Do not assume the agent resumed. `orient` checks live addresses and ticket labels against loop records, branches, and worktrees. `dispatch` re-announces the replacement address to confirmed builds and requests outstanding questions and reports again. See both skills' recovery steps and `hc --skill`, "Status, recovery, and cleanup".

## Option 2: Give each epic a coordinator

Separate spaces would isolate conversations. Two `role=coordinator` terminals in one checkout would stop repo notices under decision 22c. Moving one into a linked worktree would exclude it from discovery. Neither approach splits the queue.

This option would need new rules:

- Herdr would expose an epic label alongside the role. Docket would resolve each ready ticket to its nearest assigned ancestor and split catch-up lists and delivery receipts by destination. A repo coordinator would still handle tickets without a parent, missing assignments, and PRs without a reliable ticket. Decision 22c treats inferred PR tickets as hints. Duplicate assignments should stop delivery for that epic.
- Keep direct answers with the asker. Route fallback pointers by the question's ticket when possible, otherwise to the repo coordinator. Apply the same rule to resend. Change `orient` and `dispatch` to scope recovery and stale-claim repairs to the assigned tickets. Two coordinators could otherwise reclaim the same build or read the same free slot before either launches. Serialize claims and capacity checks through one dispatcher or add reservations.
- Keep one writer for main-checkout records and post-merge sync. Docket ticket `docket-dnc.38` records a lost Go mark on `docket-dnc.12` and uncommitted records blocking fast-forwards. Two writers could copy different versions into separate branches or replace a sibling's pending edits during sync. The [push hook](../agents/claude-hooks/branch-ticket.py) checks the destination branch for a repo-prefixed ticket pattern, not epic ownership. Two competing publishers could both pass. Keep publication with the repo writer or add separate ownership checks.

## Option 3: Assign a temporary lead build

For a large epic, give one approved child ticket a bounded task such as integrating sibling changes. Use a normal build slot, worktree, ticket label, and space. No docket or Herdr changes are needed. The brief should name the sibling tickets and require one integration report. The lead neither launches children nor writes repo records. The repo coordinator still handles Go, questions, and publication. This adds a handoff and consumes capacity, but ends with the ticket. See `dispatch`'s standing rules and launch checks.

## When to reconsider

For the same builds, N coordinators add N minus one copies of shared startup context and repo scans. At skills `8706bd5`, `wc -w skills/{orient,dispatch}/SKILL.md` totals 4,904 words. Three sessions reading both files in full would read 9,808 extra words. That illustrates repeated input, not a token bill. `orient` requires only part of `dispatch`, and actual token costs depend on the model and caching. Each fresh assessment also inspects live terminals and worktrees. Separate epic sessions could read less unrelated discussion, but the owner would have more places to reconcile decisions.

Revisit epic routing if approved tickets repeatedly wait for coordinator attention despite free build slots. First distinguish that delay from blocked dependencies, capacity limits, and owner decisions. A second coordinator cannot resolve those by taking another copy of the queue.
