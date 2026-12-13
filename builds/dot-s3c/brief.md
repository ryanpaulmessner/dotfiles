# Brief: dot-s3c — Claude hook refuses agent commands that act as the docket owner

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-ownerguard on feat/dot-s3c-owner-guard. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-s3c question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-s3c/report.md, not inside this worktree. Then run `hc send t1 "[dot-s3c report] /home/rpmessner/dev/dotfiles/builds/dot-s3c/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: ead0f251c26a08b6eb8a666f9fab33a811ff1c6f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout: your worktree copy is not live, so edit and test freely here. Read AGENTS.md and agents/ first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`. No sudo.

## Goal
An agent's shell command that would act as the docket owner is refused by the Claude command hook, with a message telling it to ask the owner through a docket question. The owner chose this (docket question docket-q-05daa6d7841d9180, option A) knowing it deters mistakes and is not proof.

## Read first
`docket show dot-s3c` (ticket file is in this worktree, uncommitted: commit it first); the research note in the docket repo: /home/rpmessner/dev/utils/docket/notes/2026-12-13-research-owner-identity.md (the command spellings, stores and window commands it lists are your case list); agents/claude-hooks (block-dangerous-shell.sh, merge-approval.py, branch-ticket.py and their tests: follow their structure, language and test style); `docket --help` and each verb's help for where the owner flag is accepted; the docket spec decision 33 for the store paths.

## Decisions already made
- Match the owner flag on any docket invocation, not a verb list, so later owner verbs are covered. Cover the spellings a hook can see: absolute path, env or command wrappers, `cargo run -p docket-cli -- ...`, mise exec, subshells and `sh -c` strings, `xargs`, and flag forms (`--owner`, `--owner=...` if accepted).
- Direct writes: refuse shell commands that create, edit, move or delete files in the go, build-limit, migrated (and any other owner store the spec names) folders under a real repo's git common dir docket folder, or that write answer fields into a questions/ record.
- Fixtures must keep working: docket's own tests and builds use the owner flag constantly inside scratch repos and scratch XDG dirs. Tell real from scratch by the repository the command would act on, not by the command text: allow when the working directory's repo (and any -C or --repo target) is outside the owner's configured docket repos and their linked worktrees; refuse when it is one of them or cannot be determined. Read the configured repos from docket's config file; state the rule and its failure mode in the report. If this cannot be made reliable, stop and ask the coordinator.
- Driving the window: refuse the remote commands the note lists that make a decision in the owner's running window; reads (`docket ui state`, `ui shot`) pass.
- Another build (dot-v8o, branch feat/dot-v8o-lint-config-hook) is adding a commit hook in the same folder now. Do not coordinate with it; keep your change in its own file with one registration line so the merge is small.
- Do not weaken or reorder existing hooks. Fail closed on parse errors of commands that mention docket and the owner flag.
- The pi side is the skills repo's: write the decision as one script both could call and say how.

## Skills
tdd through the real hook entry point; security-audit mindset for bypass spellings (list what you tried and what still gets through); verify-before-claiming; code-review against the base: Standards, Spec, Risk.

## Done when
Ticket acceptance holds; refused and allowed cases are tests; latency on an ordinary command is measured; AGENTS.md hook notes updated; `task ci:run` passes.

## Report back
What changed, the case table with results, bypasses that remain, the real-versus-scratch rule, latency, how pi should call it, commit SHAs, gate tail. Then send the path.
