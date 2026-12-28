---
id: dot-dlr
title: "Guard stops builds from pushing or editing the main checkout"
type: feature
status: in_progress
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-24
closed: null
close_reason: null
---

## For you

Build sessions are stopped by the guard, not only by their instructions, when they try to push, open or merge a pull request, close a ticket, start another build, or edit the main checkout. This covers Claude Code, Pi and Codex builds.

## Why now

Claude Code builds are about to start on this Mac. The rule that builds never push exists only as written instructions. The guard already limits the owner chat, but not builds.

## Touches

- Shell guard: for a session with a ticket label, refuse pushes, creating or merging pull requests, dispatch launch and close-out commands, and ticket status changes.
- File guard: refuse a build's edits in the ticket repo's main checkout, except its own `builds/<ticket>/` folder, where reports go.
- Tests for each role, and `AGENTS.md`.

## Leaves alone

- Coordinators, owner chats, scratch terminals and issue chats.
- A build's own worktree, its commits, its report, and ordinary ticket notes and questions.
- The owner's approval of every merge, which the guard already requires.

## How to check

- In a build session, `git push -u origin fix/<ticket>-x:fix/<ticket>-x` and an edit to a main checkout file are refused, and the message says to report to the coordinator.
- The same build can commit in its worktree and write its report.
- A coordinator can still publish and close out.

## Risk or cost

If a build's identity or folder is read wrongly, the build stops with a refusal. Writing the report must keep working, because the coordinator waits for it. Shell commands that write files are harder to cover than the edit tools, so that part may stay partial and must be documented.

## Visual change

No

## Details

Tested on 2026-12-24 with the guard from dot-fdn and a fake build session: the named feature push, `gh pr create`, `docket close`, `closeout.py publish` and `launch.py go` were all allowed. A bare `git push`, a push to main and an instruction note were refused. Upstream has no such rule at e363a1cf.

## Notes
- 2026-12-24 docket: Backlog: Created without an approved epic
- 2026-12-24 user: Written on top of dot-fdn, which changes the same file. Commit and tests wait for a quieter machine; the pull request waits for dot-fdn to merge.
- 2026-12-24 user: The full role and file guard tests pass. The commit waits for a one-line test fix in the skills repo: its house-guard test still expects a build session to be allowed to close a ticket. The fix passes with both the current and the new guard. Asked the skills coordinator for it. The pull request also waits for dot-fdn to merge.
- 2026-12-24 user: The skills test fix is merged, so that wait is over. The commit runs after dot-fdn has published and the dot-ron checks have ended.
- 2026-12-24 user: Now follows dot-ron and dot-fdn, in that order.
- 2026-12-24 user: The full hook run found 10 checks for linked repos that expected the old answer for builds. All were still refused except a build publishing from an unlinked repo, which this ticket is meant to stop. Expectations updated; the linked rule keeps its own coverage.
