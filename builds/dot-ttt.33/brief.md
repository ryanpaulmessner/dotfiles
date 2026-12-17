# Brief: dot-ttt.33 — Omarchy setup creates the Postgres role

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/dotfiles-pgrole on feat/dot-ttt.33-postgres-role. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-ttt.33 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/dotfiles/builds/dot-ttt.33/report.md, not inside this worktree. Then run `hc send t1 "[dot-ttt.33 report] /home/rpmessner/dev/dotfiles/builds/dot-ttt.33/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 5f20ebaa59dc2d959ee25144c15e50e65e576a1d (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: this is the dotfiles repo, public on GitHub and live on this machine (its files are symlinked into the home folder). Read its AGENTS.md first. Gate: `task ci:run`. Conventional commits. Never put a user name, host name, drive label, mount path, secret or key path in a tracked file: machine-specific values go in an untracked local file that the tracked code reads. Do not run `task dot:symlink`, `task install` or `task sync`. No sudo is available in an agent shell: anything needing it is written as a step for the owner's terminal.

## Goal
On Omarchy, platform setup leaves the login user with a Postgres role that can create databases, so `psql` and the app previews work without a hand-run command. Read `docket show dot-ttt.33`.

## Read first
AGENTS.md; the ticket; taskfiles/ (how Omarchy-only tasks are detected and how tasks that need sudo are written today, if any); `task doctor`.

## Decisions already made
- A task (name it after the existing convention) that, when Postgres is installed and running and the role is missing, creates a role named after the current login user with createdb. It reads the user at run time; nothing is written into a tracked file. A second run changes nothing and says so.
- It needs sudo to act as the postgres system user: the task must run in the owner's terminal. In an agent shell it detects no terminal for sudo and stops with the exact command for the owner. Do not try pkexec or any other way around.
- Included from the Omarchy part of install and sync only if that is how comparable steps are wired; otherwise standalone and named in AGENTS.md. `task doctor` reports a missing role as a warning with the task to run.
- The role already exists on this machine (the owner created it by hand today): verify the no-op path for real, and the create path with a test double for the two commands.

## Skills
tdd where the taskfile logic allows (a small shell script under test is fine); verify-before-claiming; code-review (Standards, Spec) against the base.

## Done when
Acceptance in the ticket; `task ci:run` passes.

## Report back
What changed, the command the owner would run on a fresh machine, the doctor output, commit SHAs, gate tail. Then send the report path.
