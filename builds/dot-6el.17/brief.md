# Brief: dot-6el.17 — Research: enabled Neovim language packs for the owner to mark

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-langpacks on docs/dot-6el.17-language-packs. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-6el.17 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.17/report.md, not inside this worktree. Then run `hc send t1 "[dot-6el.17 report] ~/dev/dotfiles/builds/dot-6el.17/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

Base commit: 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac (origin/master). The ticket file tickets/dot-6el.17.md is in this worktree for you to read; commit nothing.

## Goal
Carry out the ticket exactly: it is the scope, it records the owner's pick, and it names the research report to read first. The repo now targets Omarchy and macOS only; nothing here can be verified on a Mac, so say what was not.

## Read first
AGENTS.md; the ticket; the research report it names (absolute path under ~/dev/dotfiles/builds/).


## Rules for this build
- Read-only research. Change no tracked file except committing nothing at all: your only output is the report in the main checkout's builds folder, written with your file tool (a safety hook misreads shell scripts that write files).
- Install nothing, start no services, run no install, sync or symlink task. Do not open personal files outside the development folder; counts and metadata only where the ticket says so.
- Every row needs evidence: the command and its output, or file and line.

## Report back
At the standing-rules report path: the table, then 'Choices for you' with a recommendation each, then 'What I could not verify'. Then send the path.
