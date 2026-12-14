# Brief: dot-6el.1 — Inventory: what every tracked thing is for and whether anything still uses it

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-prune-inventory on docs/dot-6el.1-prune-inventory. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-6el.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-6el.1/report.md, not inside this worktree. Then run `hc send t1 "[dot-6el.1 report] ~/dev/dotfiles/builds/dot-6el.1/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

## Goal
Read-only research for the owner's pruning of this repo (map: dot-6el; run `docket show dot-6el` and `docket show dot-6el.1`). He will pick, item by item, what stays. Your job is the evidence and a clean list of choices, not the choosing and not the removal. His words: 'prune things that are old and no longer needed or vestigial... research and wayfinder our way through things so I can pick and choose whether or not things will still be useful'. Platforms from now on are Omarchy and macOS only; WSL and Windows are gone; tmux stays but little used.

## Scope
Everything tracked at the top level and one level down (root dotfiles, each config/<tool>/, taskfiles, installer, scripts, bin, agents, docs, .github, hidden tool files). For each: what it is for, which platform it serves (Omarchy, macOS, WSL or Windows, any), what references it (symlink lists in taskfiles, sourcing in zshrc and friends, CI), whether the tool is installed and used on this machine (binary present, config linked, shell history or recent file times where that is cheap and not private), last meaningful commit date. End with three lists: clearly live, clearly dead (nothing references it), and unclear (needs the owner). Do not read CHANGELOG.md.

## Rules for this build
- Change nothing: no edits, no commits, no installs, no plugin updates, no symlink or task runs that modify the machine (`task doctor` and other read-only checks are fine). Your worktree is for reading. The only file you write is the report.
- Never open the owner's personal files, shell history contents, or anything under ~/.ssh; file names, sizes and times are enough. The repo is public: put no user name, host name, mount path or key path in the report.
- Every claim carries its evidence: file and line, command and output, or URL and date. Mark what you could not verify (macOS especially: there is no Mac at hand).
- Use the research skill's standards for outside facts (primary sources, dates).

## Report back
At the standing-rules report path, written for the owner to decide from: start with a short summary (five lines), then a table of items with columns Item, What it is, Evidence, Recommendation (keep, trim, remove, ask), Risk if removed; then the choices that need him, each as a question with a recommendation; then what you could not verify. Then send the path.
