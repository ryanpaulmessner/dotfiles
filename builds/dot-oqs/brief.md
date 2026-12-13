# Brief: dot-oqs — Port the listed changes from the work fork

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-workport on feat/dot-oqs-work-fork-port. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-oqs question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-oqs/report.md, not inside this worktree. Then run `hc send t1 "[dot-oqs report] /home/rpmessner/dev/dotfiles/builds/dot-oqs/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: fa6e5e8f3c5da786b57aa7616a01f5741f2e2624 (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine (the main checkout's files are symlinked into the home folder; your worktree is not live). Read its AGENTS.md first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, employer name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`, and do not touch the Herdr config folders. No sudo in an agent shell. Test shell, tmux and editor changes in isolation (a scratch HOME, a separate tmux socket): never reload the owner's live shell, tmux server or editor.

## Goal
Bring over the specific changes the ticket lists from the work fork, and nothing else. Read `docket show dot-oqs` in full.

## Read first
AGENTS.md; the ticket; `git log --oneline e01b0f6..refs/remotes/work/master` and each listed commit's diff (if that remote ref is absent in this clone, stop and tell the coordinator; do not add remotes or fetch from anywhere new); taskfiles/dotfiles.yml as it is now (it has changed a lot since: Omarchy lists, Herdr folders, the rule that a real directory on neither list is left alone). First check whether any listed item has already been done on master since the ticket was written (it is weeks old) and say which.

## Decisions already made
- Port logic, not commits: re-implement each listed change against today's files. The symlink data-loss fix (a file missing from the repo must be skipped, never cause deletion of the home file) comes first and gets a test in a scratch HOME covering: missing repo file, existing real file in home, existing correct link, wrong link.
- The work fork may contain employer-specific names, hosts or paths: none of that enters this repo. If a listed change cannot be separated from such content, leave it out and say so.
- WezTerm removal: remove only what the ticket lists; check nothing else references it (taskfiles, README, KEYBINDINGS.md, the Omarchy skip list) and update those.
- Ghostty tmux features: tmux options only, verified on a private socket.
- Never run the real `task dot:symlink`; exercise the task logic with HOME pointed at a scratch folder and say exactly how.
- Anything in the fork beyond the ticket's list: report it as a candidate, do not port it.

## Skills
tdd for the symlink fix; verify-before-claiming; code-review (Standards, Spec, Risk: data loss in the home folder) against the base.

## Done when
Each listed item is ported, already present, or explicitly left out with the reason; `task ci:run` passes.

## Report back
Per item: ported or not and why, tests, what the owner should check after merge, other fork changes seen, commit SHAs, gate tail. Then send the report path.
