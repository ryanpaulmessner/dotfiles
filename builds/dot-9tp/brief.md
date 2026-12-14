# Brief: dot-9tp — The owner guard stops mistaking prose for a write destination

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in ~/dev/dotfiles-guarddest on fix/dot-9tp-guard-write-destinations. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- This repo uses docket for ticket and document commands (see AGENTS.md). Never run foreman service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[dot-9tp question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to ~/dev/dotfiles/builds/dot-9tp/report.md, not inside this worktree. Then run `hc send t1 "[dot-9tp report] ~/dev/dotfiles/builds/dot-9tp/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

Never run `hc` with XDG_RUNTIME_DIR changed. Base: 9972ba0f5eac94b54cf7c5cb70df378807bb8e3f (dotfiles master; you are already on the branch in this worktree). Scratch windows: AGENTS.md, workspace 15, silent, closed and verified before reporting. Never ask, answer or mark anything in Ryan's real repos; use scratch repos.
- Repo notes: dotfiles is public and live. The hooks under agents/claude-hooks are linked into the owner's Claude configuration from the MAIN checkout; your worktree copy is not live. Gate: `task ci:run`. Conventional commits. One commit per shell command (the live hook refuses more). Never put a user name, host name, secret or key path in a tracked file. Do not run `task dot:symlink`, `task install` or `task sync`.

Base commit: 7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac (origin/master). The ticket file is in this worktree, uncommitted: commit it first.

## Goal
A build can generate a report or any file with a script whose text mentions tickets, questions or the owner flag, without the owner guard refusing it, while a real write to a docket record is still refused. Read `docket show dot-9tp` if the main checkout is readable to you; otherwise the ticket file in this worktree.

## Evidence, 2026-12-13
- Two research builds ran one Python command that wrote their report under builds/<id>/report.md; the report text mentioned paths such as tickets/dot-oqs.md and questions folders. Refused: 'Owner action or unclear target: ask the owner through a docket question'.
- Earlier the same day: an edit to a source file under crates/.../src/questions/ was refused (fixed, dot-sm9), and a scratch setup line using a shell variable in a path was refused (correct, fail closed).
- agents/claude-hooks/docket-owner.py: `destinations()` yields every quoted string of a Python or inline script that also matches write|unlink|rename|open mode, and `writes()` treats any of them containing a questions path, a go store path or the config path as a destination.

## Read first
AGENTS.md (Claude shell hook); docket-owner.py in full and test_docket_owner.py; how pi calls it (~/dev/utils/skills/pi/house-guard/index.ts, read only) including for pi's own write and edit tools; block-dangerous-shell.sh.

## Decisions already made
- Reproduce first through the hook entry point with the evidence case.
- For Python and other inline scripts, a destination is only a string that is syntactically the target of a write: the first argument of open(...) with a write, append or exclusive mode; Path(...) receivers of write_text, write_bytes, unlink, rename, replace, touch, mkdir; os.remove, os.unlink, os.rename, shutil.copy, copyfile, move targets. Use Python's ast for Python source where it parses; if it does not parse, or a target is not a literal, treat the script as having an undetermined destination ONLY if the script text also names a protected location (questions folder at a checkout top, the go, hold or build-limit store, the docket config, steps folder): then refuse with the clear message below. A script with no protected name anywhere passes as today.
- Add the top-level steps/ folder of a configured repo to the protected record locations (a new record type merging in docket, docket-ghb): same rule as questions/.
- Refusal text when the destination cannot be determined: say that the guard could not tell where this script writes, and to write the file with the file tool or split the command so the destination is a literal path. Keep the existing wording for real record writes.
- Fail closed stays: anything that really targets a record, or cannot be shown not to while naming one, is refused.
- Tests through the hook: the evidence case passes; a real open('questions/q.md','w') is refused; Path('questions/q.md').write_text refused; a variable destination with a protected name in the text refused with the new message; a variable destination with no protected name passes; steps/ protected; every existing test unchanged.
- Another build (dot-xty) is adding a hooks registration fragment and tasks in this repo; it should not touch docket-owner.py. If you must touch a file outside agents/claude-hooks/docket-owner.py, its test and AGENTS.md, tell the coordinator first.

## Skills
diagnosing-bugs; tdd; verify-before-claiming; code-review against the base: Standards, Spec, Risk (this is a safety guard: every loosening needs a test that the real case is still refused).

## Done when
Acceptance holds; all hook suites and `task ci:run` pass. Merge commits here need a conventional message.

## Report back
At the standing-rules report path (write it with your file tool): the reproduction, the destination rules as a table, tests, what is still refused, commit SHAs, gate tail. Then send the path.
