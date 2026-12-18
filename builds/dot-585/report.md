# dot-585 report

Commit: `96c984ded47d9b695601419b26ad2706ec2d4d0b` (`fix/dot-585-push-text`)
Message: `fix(hooks): check only executed pushes in shell guard (dot-585)`

## What changed
- `agents/claude-hooks/block-dangerous-shell.sh`:
  - Moved the push-form check into the existing `shfmt` AST walker (`git_subcommand` and `check_push`), so only executed `git push` words are inspected and quoted message text (commit messages, `hc send`, `docket note`) is treated as data.
  - Reused `word(..., strict=True)` (`step_words`) when `pushes` is set so ANSI-C escapes, tilde, glob, brace, and parameter expansions in push words produce `\0` and are refused. Unparsable commands containing `git` and `push` fail closed (`could not parse shell command for push checks.`).
  - Kept the exact accepted form (`git push [-u|--set-upstream] <remote> <branch>:<branch>`, identical source and destination, never `main`, `master`, `HEAD`, `*/main`, or `*/master`) and the exact refusal texts.
  - Kept `check_push` ahead of `role_check`, `merge`, and `link_check`, matching the previous rule order.
  - Set `saw_push = True` when a real push passes `check_push` and exited with status `10` so bash runs `branch-ticket.py` only for real pushes.
  - Moved the legacy grep rule into `check_push_fallback()` and invoked it on `FileNotFoundError` for `shfmt` (exit `11` when only `pushes` triggered; exit `12` when another trigger also needed the walker, running `check_push_fallback` first and then blocking with `could not parse shell command for removal checks.`).
- `agents/claude-hooks/test_dangerous_shell.py`:
  - Added `PushCommands` covering quoted message text, allowed feature-branch pushes, refused push forms, mismatched/protected branches, wrappers and chaining (`env`, `nice`, `command`, `timeout`, `/usr/bin/git`, `sh -c`, `bash -c`, `eval`, `xargs`, `&&`, `;`, `|`, `git -C`), expansions/unparsable input, and the `shfmt`-missing fallback.

No edits were made to `link_guard.py`, `merge-approval.py`, `role_commands.py`, `recorded-asks.py`, `stalled-go.py`, `AGENTS.md`, live settings, or `~/.claude/hooks`.

## Evidence

### Red phase (before `block-dangerous-shell.sh` edits)
`cd agents/claude-hooks && PATH="/opt/homebrew/bin:$PATH" python3 -B -m unittest test_dangerous_shell.PushCommands`:
- Failed all 4 `test_message_text_is_data` subtests (exit 2 instead of 0).
- Also revealed 4 `test_refused_wrappers_and_chaining` subtests (`/usr/bin/git`, `sh -c`, `bash -c`, `eval`) were returning exit 0 under the old grep rule; the walker now refuses all of them.
- In `test_shfmt_missing_fallback`, `"git commit -m 'git push origin main'"` returned 0 because the old grep regex required whitespace/`[;&|]`/start-of-line before `git`; updated the fixture to `"git commit -m 'mention git push origin main'"` to accurately assert the legacy grep fallback.

### Green phase and gates
All run with `/opt/homebrew/bin` first on `PATH`:
- Focused tests (`test_dangerous_shell`, `test_branch_ticket`, `test_linked_guard`): `Ran 56 tests in 68.363s` — `OK`.
- `task ci:hooks` (full suite under `agents/claude-hooks`): `Ran 255 tests in 369.328s` — `OK`.
- `task -C 4 ci:run` (first run): caught spelling `unparseable` -> `unparsable` in `test_dangerous_shell.py:403` (`typos`). Fixed and re-ran.
- `task -C 4 ci:run && git diff --check` (second run): all 9 unittest batches passed (`OK`) and `✅ All CI checks passed`.
- `PATH="/opt/homebrew/bin:$PATH" git -C ~/dev/dotfiles-push-text commit -m 'fix(hooks): check only executed pushes in shell guard (dot-585)'`: lefthook pre-commit (gitleaks, dprint, `docket check`) and commit-msg (conventional commits, `ci:run`) all passed.

## Review notes (diff against `9b31f15df4b5cf32f9f6182fc2a9ffb71a1d2d58`)
- **Standards**: Clean and minimal. Matches the existing `step_words` / `check()` / `parse()` conventions and passes `typos`, dprint, gitleaks, and `task ci:run`. Fixed spelling of `unparsable` found by `ci:spelling:lint`.
- **Spec**: All ticket and brief criteria met — quoted message text passes, refused forms (including wrappers, chaining, absolute path, expansions, and unparsable input) are blocked with the existing refusal messages, `branch-ticket.py` runs for real pushes, `link_guard.py` is unchanged, and the `shfmt`-missing fallback keeps the legacy grep behavior.
- **Risk**: Shared shell guard logic (`block-dangerous-shell.sh`). `git -C "$REPO" push origin docs/guide:docs/guide` continues to pass when unlinked (matches `test_unknown_repo`) and is still refused when linked (`test_unknown_checkout_refused_when_links_exist`). When `shfmt` is missing and another trigger is also present, status `12` runs the grep fallback and still blocks for the unparsed other trigger.

## Remaining work / out of scope
- The grep-based rules for `git reset --hard`, `git clean -f`, `git branch -D`, and broad `git checkout`/`restore` have the same quoted-text false-positive problem; left untouched per brief scope.
- `AGENTS.md` was left unchanged because the brief's description of the push rule still holds.

## Round r1

Commit: `eea7534ddd8332eb7b0da71a2aa64275cba6bf55` (`fix/dot-585-push-text`)
Message: `fix(hooks): refuse pushes through a computed command name (dot-585)`

### Change
- `agents/claude-hooks/block-dangerous-shell.sh`: in `check()`, when `pushes` is set, refuse any call whose strict command name contains `\0` and has a later literal word `push` using `push_form_refusal`.
- `agents/claude-hooks/test_dangerous_shell.py`: added `$(echo git) push origin main:main` and `g=git; $g push origin main:main` to `test_refused_expansions_and_unparsable`.

### Evidence (with `/opt/homebrew/bin` first on `PATH`)
- Red phase: `python3 -B -m unittest test_dangerous_shell.PushCommands.test_refused_expansions_and_unparsable` — failed both new subtests (`0 != 2`).
- Focused tests (`test_dangerous_shell`, `test_branch_ticket`, `test_linked_guard`): `Ran 56 tests in 49.141s` — `OK`.
- `task -C 4 ci:run && git diff --check`: `✅ All CI checks passed`.
- Commit hooks (pre-commit + commit-msg): all passed.
