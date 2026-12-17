# Brief: dot-o0t and dot-509 — A reminder to record asks in docket; a clearer refusal for an unresolvable commit target

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-askhook on feat/dot-o0t-recorded-asks-hook. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-o0t question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-o0t/report.md, not inside this worktree. Then run `hc send t1 "[dot-o0t report] /home/rpmessner/dev/dotfiles/builds/dot-o0t/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

Base commit: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (origin/master). Tickets: dot-o0t (main) and dot-509 (small); both ticket files are in this worktree, uncommitted: commit them first.

## Goal
Two changes to the Claude hooks in agents/claude-hooks (that folder is linked live into the owner's Claude config from the MAIN checkout; your worktree copy is not live, so you can edit and test freely).

1. dot-o0t: when a coordinator session's turn ends in a question for the owner and nothing in that turn recorded the ask in docket, a Stop hook reminds the agent once to record it. The owner found two coordinators doing this on 2026-12-13: one kept four asks in chat; the other asked in chat four times after a declined command while he looked at docket and saw nothing asking him anything.
2. dot-509: the lint-approval hook's refusal, when it cannot work out which directory a commit targets (for example `git -C $D/atlas commit`), says so in words instead of a raw file-not-found error.

## Read first
AGENTS.md (Claude shell hook, Claude commit hook sections); every file in agents/claude-hooks and its tests; how the existing hooks are registered with Claude Code (search the repo and the Claude config folder for where PreToolUse is declared; it is not obvious: find it and say where); the Claude Code hooks documentation for the Stop event: its input (transcript path, stop_hook_active), how a Stop hook returns a message to the agent, and how to avoid a loop. Do not guess the schema: read the docs through the claude-code-guide route or the published docs, and print a real Stop input in a scratch Claude session if you can do so without touching the owner's sessions; if you cannot, say what is unverified.

## Decisions already made
- Coordinator sessions only. Recognise one by the Herdr label role=coordinator on its terminal, or by being an agent session whose working folder is the main checkout of a repo in the docket config (the same two signals docket uses); never fire for build sessions (ticket label present, or a linked worktree), subagents, or ordinary chats elsewhere. If Herdr cannot be read, use the folder signal alone. Say exactly what you chose.
- An ask is: the final assistant message's last paragraph ends with a question mark and is addressed to the owner (not a rhetorical question inside a table or quote). Keep this rule simple and declared in one place; false reminders are cheap, missed ones are the failure.
- Recorded means: in the same turn, a `docket question new` command ran, or the owner-step verb once docket has one (docket ticket docket-ghb, in progress: accept a configurable list of verbs, default `question new`), or the final message cites an open docket question id for that repo.
- One reminder per turn: honour stop_hook_active so it never loops. The reminder says what to do in one or two lines: file it with docket question new, cite the id, do not wait in chat.
- Pure decision function (message text, turn commands, session facts -> remind or pass) with the transcript reading at the edge; tests through the hook entry point with fixture transcripts, including the planted case in the ticket and its cited-id twin, a build session, a non-coordinator chat, and the second stop of the same turn.
- Registration: add it wherever the other hooks are registered if that is a tracked file in this repo. If registration is outside the repo or you cannot find it, do NOT edit the owner's live Claude settings: write the exact entry in the report for the coordinator.
- dot-509: refusing stays; only the message changes: the commit's target directory could not be determined from the command; run it as a separate command with a literal path. Test through the hook.
- Update AGENTS.md hook notes for both. No change to what any existing hook allows.

## Skills
tdd; writing-for-agents for the reminder text; verify-before-claiming; code-review against the base: Standards, Spec, Risk (a Stop hook that loops or fires in builds would stall every session).

## Done when
Both tickets' acceptance holds; all hook test suites and `task ci:run` pass. Merge commits in this repo need a conventional message (chore: merge ...).

## Report back
At the standing-rules report path: what changed, where hooks are registered, the session-recognition rule, what is verified against a real Stop event and what is not, the exact registration entry if you could not add it, commit SHAs, gate tail. Then send the path.
