# Review: dot-r2r

Head 63b6255. Ready to publish.

- `block-dangerous-shell.sh`: one clause in the candidate filter (`'[instruction ' in plain or 'instruct.py' in plain`), approved by the coordinator during the build. Without it, plain `docket note` never reached the role check.
- `role_commands.py`: `unwrap_command` is split out of `coordinator_command`, with the same results for `uv run` and `python -c/-m`. `instruction_write` matches `docket note <ticket> <text>` with the marker in the text, `docket update … --body` with the marker, and `instruct.py new|outcome|stop`, but not `--help`. It runs before the `HC_TERMINAL_ID` early return, so it also applies outside Herdr, through the configured-checkout rule.
- Allowed: owner chat, or an unscoped coordinator. Unknown identity gets the shared retry message. Wrong-checkout and scoped coordinators are refused (tested).
- Limits, as the report says: computed text (for example `$(cat file)`) and arbitrary programs aren't covered. AGENTS.md already says the guard is a deterrent.
- My checks: `test_roles`, `test_merge_approval` and `test_dangerous_shell` ran 123 tests, all OK. `task dot:leaks` found no leaks. The gates in `gates.json` at 63b6255 both exit 0.
