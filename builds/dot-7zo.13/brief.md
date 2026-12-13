# Brief: dot-7zo.13 — Track Herdr's user-owned config in dotfiles

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-herdrcfg on feat/dot-7zo.13-herdr-config. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-7zo.13 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-7zo.13/report.md, not inside this worktree. Then run `hc send t1 "[dot-7zo.13 report] /home/rpmessner/dev/dotfiles/builds/dot-7zo.13/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: a2b2fe65af0d4ff65c44d3083fd0247e5187fe42 (master plus the open hook fix, pull request 29; you are already on the branch in this worktree; the owner's go mark on your ticket is an uncommitted edit in tickets/dot-7zo.13.md: commit it with your first commit). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.

Repo notes that replace anything above that is docket-specific: this is the dotfiles repo, whose files are LIVE (linked into the home directory). Gate: `task ci:run` (also run by the commit-msg hook); commits are conventional (`cog verify`). No scripts/gate.sh, no scratch window, no Rust. Report path: /home/rpmessner/dev/dotfiles/builds/dot-7zo.13/report.md.

## Goal
Herdr's user-owned config becomes part of dotfiles, linked like every other tool. Read `docket show dot-7zo.13` and docs/specs/herdr-workspace.md (decisions 1 to 6, 8 and the dotfiles half of 22): they are the contract.

## Hard limit: the coordinator and every build are running inside Herdr right now
- Do NOT move, replace, link or edit the live config folders of the Herdr app, herdr-core or the multiplexer under ~/.config, and do not run `task dot:symlink`, `task install` or `task sync` against the real home. Never stop or restart herdr-core or quit Herdr. Reading the live folders is fine.
- Build and prove everything against a scratch HOME (a temp folder you populate with copies of the live folders' file names and harmless stand-in contents). The live cutover is a separate step the owner runs or approves with the coordinator: your deliverable includes the exact command for it and what it will move.
- The live folders may hold tokens or machine identifiers: do not copy their contents into the repo blindly. Track only the files the spec names; for each, read it and say in the report what it holds; anything that looks like a secret, a token, a machine id or a path to a key stays untracked and is reported. `keys.json` stays untracked (decision 3).

## Read first
AGENTS.md (live files, the per-platform symlink lists, Omarchy section, .gitignore rule for tool state); the spec; taskfiles for dot:symlink and its FILES and directory lists; an existing config/<tool>/ that uses an allow-list ignore file if one exists; the three live folders (names from the spec and from `ls ~/.config | rg -i herdr`), read only; `herdr-app --skill` and `hc --skill` for what each product reads and rewrites at runtime.

## Decisions already made
- Mechanism as the spec says: three config/<tool>/ directories, each with an allow-list ignore file (ignore everything, un-ignore the tracked files) so runtime state written through the link never shows up in git.
- On Omarchy the three names join the list of directories dot:symlink replaces (original moved to a timestamped .bak, as that task already does).
- Tracked settings keep telemetry off and the theme following the system theme (decision 8). Take the owner's current values for everything else from the live file, minus anything machine-specific or secret.
- Create AGENTS.local.md with the owner's standing notes for agents that customise Herdr (decision 6): take them from the spec and from ~/dev/AGENTS.md's Herdr lines; do not invent preferences.
- Add the short Herdr section to dotfiles AGENTS.md (two products, which is primary, tracked files, the app's own manual as the authority). Brevity: a few lines.
- The dotfiles repo is pushed to GitHub: nothing personal, no hostnames, no absolute home paths in tracked files.

## Skills
tdd where the taskfile logic can be exercised in a scratch HOME (a script or task test that runs the symlink step there and asserts the result, including the .bak move and that runtime files stay ignored); verify-before-claiming; code-review (Standards, Spec, Risk: live config) against the base.

## Done when
In a scratch HOME the symlink step moves existing contents into place, links the three folders, leaves tracked files identical and ignores runtime state; `task ci:run` and `task dot:leaks` pass; `git status` in the repo is clean after a simulated runtime write; the live home is untouched (show `ls -la` of the three live folders before and after).

## Report back
What is tracked and what each file holds, what was left out and why, the exact cutover command and what it will do on this machine, what could go wrong when it runs under a live Herdr and how to undo it, commit SHAs, gate tail. Then send the report path.
