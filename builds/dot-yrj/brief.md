# Brief: dot-yrj

## This build
- Ticket: dot-yrj
- Coordinator: Herdr terminal t4dv
- Worktree: ~/dev/dot-yrj on fix/dot-yrj-backtick-recursion
- Main checkout (ticket repo): ~/dev/dotfiles
- Build name (launch owner): dot-yrj
- Base: fa5b57468faa9cf992f5cc87f47346bb3cde62c0
- Report: ~/dev/dotfiles/builds/dot-yrj/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The shell guard stops refusing commands whose quoted text has a backtick right after `<` or `>` (e.g. an rg pattern holding archive/<branch> wrapped in backticks). Today `check()` in `docket-owner.py` recurses on such a token forever, and the RecursionError surfaces as "Owner action or unclear target". Real command substitutions and record writes stay refused.



## Read first
- `AGENTS.md` (this repo): "Claude shell hook" (owner check paragraphs).
- Ticket dot-yrj: `docket show dot-yrj` in the main checkout (cause and repro).
- `agents/claude-hooks/docket-owner.py`: `check()` (~line 1112). The lexer uses `punctuation_chars=';&|()\n`<>'`; a token like `>` + backtick is not a full match of `[;&|()\n`]+`, so it is treated as a word, and because it contains a backtick `check(token, cwd, original)` re-lexes it to the same token, forever.
- Full failing command: skills' `builds/sk-xr6.33/report.md` under "Review findings" (in `~/dev/utils/skills`).
- Tests: `agents/claude-hooks/test_dangerous_shell.py`.



## Tickets
dot-yrj

## Skills
`tdd` at the hook's command-line seam (`block-dangerous-shell.sh` with a PreToolUse JSON event, as the existing tests do), red first:
1. Allowed: an `rg -n` whose single-quoted pattern holds archives + backtick + archive/<branch> + backtick; one whose pattern holds then + backtick + python3 "$D/launch.py" go <ticket> + backtick; the full sk-xr6.33 command.
2. Still refused: existing command-substitution and owner-record cases, including a backtick substitution that writes a record, and a redirect into a record path.
3. Unchanged: every existing test in `test_dangerous_shell.py` and `test_git_limits.py`.



## Decisions already made
- Fix the recursion at its cause: a token that re-lexes to itself must never be re-checked. Whether to split mixed punctuation tokens (redirection chars plus separators) or check progress before recursing is the builder's call; explain it in the report.
- Don't catch RecursionError as "allowed". Unexpected errors stay fail-closed.
- No string-concatenation or other evasions in tests as "allowed".



## Scope and boundaries
- Allowed: `agents/claude-hooks/docket-owner.py`, `agents/claude-hooks/test_dangerous_shell.py`, and one sentence in `AGENTS.md` only if needed.
- Off limits: skills, docket, live settings, `task claude:hooks`, `task dot:symlink`/`install`/`sync`.
- No sibling builds running in this repo.



## Browser checks
None



## Design
None: nothing a user sees changes.



## Done when
- Seam 1 tests failed before the change; seams 2 and 3 pass before and after.
- Gates, in order, from the worktree root:
  1. `nice -n 19 task --concurrency 4 ci:hooks` → OK (includes the house-guard test)
  2. `nice -n 19 task --concurrency 4 ci:run` → `All CI checks passed`
- `git status --short` clean after commit.
- After the final commit, record the listed gates: `(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-yrj --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/dotfiles" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-yrj --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/dot-yrj. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
