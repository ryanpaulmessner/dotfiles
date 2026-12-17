# Brief: dot-xty — Claude Code runs the guard hooks again, from a tracked source

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-hookreg on fix/dot-xty-register-claude-hooks. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-xty question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-xty/report.md, not inside this worktree. Then run `hc send t1 "[dot-xty report] ~/dev/dotfiles/builds/dot-xty/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

Base commit: 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac (origin/master). The ticket file is in this worktree, uncommitted: commit it first.

## Goal
Every Claude Code session on this machine runs the guard scripts in agents/claude-hooks before shell commands and commits, as AGENTS.md says they do, and the registration lives in this repo so it cannot silently vanish again. Read `docket show dot-xty`.

## Facts
- ~/.claude/hooks is a link to agents/claude-hooks in the MAIN checkout (live). ~/.claude/settings.json is a plain untracked file. Until an hour ago it had no hooks key; it now has exactly one entry, a Stop hook for recorded-asks.py, added by the coordinator on the owner's pick. No PreToolUse registration exists anywhere for Claude Code.
- pi runs block-dangerous-shell.sh and block-sensitive-commit.sh through ~/dev/utils/skills/pi/house-guard/index.ts (read only; that is how each script expects its input).
- The owner's settings.json also holds his own keys (autoMode, theme, tui): never drop or reorder what you do not own.

## Read first
AGENTS.md here and ~/dev/AGENTS.md (what the hooks are said to block); every script and test in agents/claude-hooks, and what input each expects (tool name, tool_input.command, cwd) and how it refuses (exit code, stderr); taskfiles (dot:symlink, doctor, install, sync) for how other live config is installed; git log for any earlier tracked Claude settings or hook registration (search history for PreToolUse and settings.json) to answer when and why it was lost; the published Claude Code hooks reference for PreToolUse: matcher, input, how exit code 2 and stderr block, timeouts.

## Decisions already made
- Tracked source: a JSON fragment in this repo holding only the hooks section (PreToolUse entries per script with the right matcher, plus the existing Stop entry). A task, `task claude:hooks`, merges it into ~/.claude/settings.json: replaces the hooks key's entries that this repo owns, keeps every other key and any hook entry it does not own, writes atomically, is idempotent, and prints what changed. `task doctor` reports whether the live file matches the fragment. Hook it into install and sync like other installs.
- You do NOT run that task against the owner's live settings, and you do not edit ~/.claude/settings.json. Test it only with HOME or the settings path pointed at a scratch folder. The coordinator applies it after review.
- Which tools: Bash for the two shell scripts. If a script is meant to guard file edits too (check what docket-owner.py and branch-ticket.py and merge-approval.py expect, and how pi calls them), register the matching edit tools; if a script is only ever called from another script, do not register it separately. State the mapping in a small table.
- Prove firing in a real Claude session, in scratch only: you may start `claude -p` runs with a scratch HOME-independent settings file via the --settings flag (check `claude --help`) in a scratch git repo outside the owner's config, one refused and one allowed command per registered script, and read the result from the stream output. Keep each run to one short prompt. If you cannot do this without touching the owner's live settings, stop and tell the coordinator.
- Scripts must not change behaviour. If a script crashes on Claude's real input shape (as opposed to pi's), fix the input handling with a test and say so.
- AGENTS.md here: what runs where (Claude Code, pi). The dev-root AGENTS.md source is agents/dev-root/AGENTS.md: correct its hook sentence if it is inaccurate.

## Skills
diagnosing-bugs (find the loss first); tdd for the merge task (scratch settings files: empty, owner keys only, foreign hook entries, already current); verify-before-claiming; code-review against the base: Standards, Spec, Risk (a wrong PreToolUse hook blocks every command in every Claude session: fail open on a missing script path? decide and state, with the reason).

## Done when
Ticket acceptance holds except the live application; `task ci:run` passes. Merge commits here need a conventional message.

## Report back
At the standing-rules report path: when and why the registration was lost, the mapping table, the fragment, the merge task and its tests, the real-session proof per script, what is unverified, the exact command for the coordinator to apply, commit SHAs, gate tail. Then send the path.
