# dot-w76 — Claude plugin guard

Ready for coordinator verification on `feat/dot-w76-guard-claude-plugin-installs`. Ticket in progress. No push, deployment, settings edits or terminals started. Pre-existing untracked `.pi/` untouched.

- `0755ef9bdedd7b1a3c318a44edf4a53b0305c961` shared shfmt walk, hook tests, root Environment bullet and shell-hook note.
- `80a87a059e50728a4e7ae922d76c6408e3c6c508` distinguish help from option values and allow marketplace alias help.

Checked `claude --help`, `claude plugin --help` and `claude plugin marketplace --help`. Under `claude plugin` or `claude plugins`, refuse `install`/`i`, `enable`, `disable`, `update`, `uninstall`/`remove`, `init`/`new` (auto-loads next session), `prune`/`autoremove` (removes dependencies), and `marketplace add`, `marketplace remove`/`rm`, `marketplace update`. Candidate parse failures fail closed. Option management (`configure`, `restore-set-aside`) and development commands aren't changes to which plugins load.

## Try it

From the worktree run `python3 -B -m unittest discover -s agents/claude-hooks -p test_dangerous_shell.py -k ClaudePlugins` (3 tests, OK). This sends JSON to the hook, never executes the example commands. No browser or preview applies.

Initial red: install returned 0 rather than 2. Final hook probe for `claude plugin install demo` exited 2 with actual stderr:

```text
BLOCKED: leave Claude plugin installs to the owner, with no sessions open
Command: claude plugin install demo
```

`claude plugin list` and `hc send t42 "avoid claude plugin install demo"` both exited 0 with empty stderr as hook inputs. `rm file` still exited 2 with the bare removal warning.

## Standards

Reviewed against `464761d2ac6d4bff0c8ce106dc0e6b44253cf21e...HEAD`. No findings. Four authorized files only; no new parser or registration.

## Spec

Important, fixed: `check_plugins` initially mistook `--name --help` for a help request and the removal check blocked `marketplace help rm`. Both regression tests failed before the second commit's fix and pass now. No open findings. Tests cover wrappers, aliases, global flags, substitutions, malformed input, quoted text and inspection.

## Risk

No open critical or important findings. Literal command position matters: quoted messages pass while executable substitutions fail. Existing removal and merge suites pass. Like the shared walk, this does not resolve arbitrary computed commands; flag lists may need updates with CLI changes. No live plugin mutations, dialog reproduction, or live Claude/pi verification. Repo docs say pi house-guard uses the same script; check that integration separately before duplicating the rule. Coordinator owns publication and closure.

## Final gates

- `python3 -B -m unittest discover -s agents/claude-hooks`: Ran 106 tests in 58.043s, OK.
- `task ci:run`: ✅ All CI checks passed; commit hooks passed again.
- `git diff --check`: clean. Main `docket check`: valid, no errors; unrelated all-closed epic warnings dot-6el, dot-om7, dot-ttt. Worktree commit hook warned dot-7zo has no Go.
