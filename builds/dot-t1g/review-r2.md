# Review r2: dot-t1g

Head 7b42ea5 (fix 8d4dacb, then a merge of master at d80263d).

## Verdict

Ready to publish.

## Findings from r1

- **Important (fixed):** `scratch=1` terminals were treated as builds. `check_build_kill` now returns early for `labels.get('scratch') == '1'`, next to the issue-chat exemption. A new test kills a `ticket=demo-1, scratch=1` terminal with no report and passes.
- **Minor (accepted as intended):** machine-qualified addresses fail closed before the stop-event check. The report records this.
- **Minor (resolved):** the overlap with dot-apt. The merge keeps the role check unchanged: owner chat, conflict and unknown identity are still refused for ticket-labelled or unreadable targets, and unknown identity gets dot-apt's retry message. After that check, `hc kill` from any role, including the coordinator, runs `check_build_kill`.

## Checks run by the coordinator

- `python3 -m unittest test_roles test_merge_approval` in `agents/claude-hooks`: 71 tests OK.
- Gates recorded in `gates.json` at 7b42ea5: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0.
- Worktree clean.
