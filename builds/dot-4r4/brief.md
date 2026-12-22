# Brief: dot-4r4

## This build
- Ticket: dot-4r4
- Coordinator: Herdr terminal t4dv
- Worktree: ~/dev/dotfiles-read-only-scripts on fix/dot-4r4-read-only-scripts
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dotfiles-read-only-scripts
- Base: 50cdb466f592a9887253cefbb2a2845f1e581807
- Report: ~/dev/dotfiles/builds/dot-4r4/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The shell guard stops refusing a read-only `python3 -c` script just because its text names a docket record folder (for example `d.get("questions",[])`). Scripts that write into a record folder, or whose destination the guard can't tell, stay refused.


## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (the owner check, inline scripts and scratch edits paragraphs).
- Ticket dot-4r4: `docket show dot-4r4` in the main checkout (the bisect and code path are in Notes).
- `agents/claude-hooks/docket-owner.py`: `outputs()` (~line 906), `script_destinations()` (~596), `mentions_record()` (~640), `targets()` (~467), `json_lookups()` (~529). `docket guard paths --json` gives `checkout: ["questions","steps"]`.
- Tests: `agents/claude-hooks/test_dangerous_shell.py` (inline-script and record cases).


## Tickets
dot-4r4

## Skills
`tdd` at the hook's command-line seam (`block-dangerous-shell.sh` with a PreToolUse JSON event, cwd a docket checkout fixture that has `questions/` and `steps/`), red first:
1. Allowed: `python3 -c 'd={};d.get("questions",[])'`; a multi-line script reading `json.load(sys.stdin)` piped from `docket question ls --json` that calls `d.get("questions",[])`; one reading an absolute scratch JSON file with `open(path)` and doing the same.
2. Still refused: `open("questions/q.md","w")`, `Path("steps/x").write_text("y")`, `os.remove("questions/q.md")`, an `open()` whose mode isn't a literal, and `exec`/`eval` of anything.
3. Unchanged: every existing test in `test_dangerous_shell.py` and `test_git_limits.py`.


## Decisions already made
- The relief applies only when the script's AST proves it has no write-capable call; any doubt keeps today's refusal. Don't add string-concatenation or other evasions to tests as "allowed".
- Python only; other interpreters (`node -e`, `ruby -e`) stay as they are.


## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, `agents/claude-hooks/test_dangerous_shell.py`, and one sentence in `AGENTS.md` if the owner-check paragraph needs it.
- Off limits: skills, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- No sibling builds running in this repo.


## Browser checks
None


## Design
None: nothing a user sees changes.


## Done when
- Seam 1 tests failed before the change; seam 2 and 3 pass before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-4r4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dotfiles-read-only-scripts. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
