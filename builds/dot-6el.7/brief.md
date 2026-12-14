# Brief: dot-6el.7 — tmux: trim to the owner's keys plus two plugins

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-tmuxtrim on refactor/dot-6el.7-tmux-trim. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-6el.7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.7/report.md, not inside this worktree. Then run `hc send t1 "[dot-6el.7 report] ~/dev/dotfiles/builds/dot-6el.7/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

Base commit: 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac (origin/master). The ticket file is in this worktree, uncommitted: commit it first; it is the scope.

## Goal
The owner keeps tmux as a little-used fallback (Herdr is his daily tool) and picked the trimmed shape: his own keys plus two plugins. Research with line references: ~/dev/dotfiles/builds/dot-6el.5/report.md (read it first; 'T' there is config/tmux/tmux.conf).

## Decisions already made
- The ticket's Keep, Keep as plugins and Remove lists are the scope. Do not add or drop anything else without asking.
- You own config/tmux/tmux.conf entirely, including removing its Windows clipboard branch. Another build (dot-6el.8) is removing WSL, Windows and WezTerm elsewhere at the same time: stay out of config/wezterm, the installer and OS detection in taskfiles; touch taskfiles/tmux.yml and tmux mentions in docs only.
- Explicit copy bindings (y, Enter, mouse drag end) must exist and be tested before the yank plugin is removed.
- Test only in a scratch tmux server: `tmux -L <your-own-socket-name> -f <worktree>/config/tmux/tmux.conf`, with TMUX_PLUGIN_MANAGER_PATH or the plugin directory pointed at a scratch folder so nothing is cloned into the owner's config. Never attach to, reload or kill the owner's default tmux server. Kill your scratch server when done.
- Check the clipboard through wl-paste after a scripted copy in the scratch server (send-keys in copy mode); restore whatever the clipboard held if you can read it without printing it, otherwise say you overwrote it.

## Rules for this build
- This repo is the owner's live configuration, public on GitHub. Your worktree is not live; the main checkout is. Never run `task dot:symlink`, `task install`, `task sync`, any package install, or anything that changes the machine outside your worktree. Read-only checks (`task --list`, `task doctor`, `task ci:run`) are fine.
- Put no user name, host name, mount path or key path in tracked files.
- Delete tracked files with `git rm`. Keep history folders (docs/sessions, tickets, builds, notes, CHANGELOG.md) untouched.
- Write your report with your file tool, not a shell script (a safety hook misreads scripts that write files).
- Commit in small steps with conventional messages; merge commits need one too (chore: merge ...).
- If something you are told to remove turns out to be used by Omarchy or macOS paths, stop and ask the coordinator.

## Skills
verify-before-claiming; code-review against the base: Standards, Spec (the ticket's lists), Risk (a live shell and terminal setup).

## Report back
At the standing-rules report path: what was removed and kept, the checks you ran with output, what could not be verified (macOS), a Try it block for the owner, commit SHAs, `task ci:run` tail. Then send the path.
