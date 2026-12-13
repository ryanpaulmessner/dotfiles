# dot-v8o — refusal guidance, round 2

The usual refusal now starts `BLOCKED: This commit changes docket lint configuration: clippy.toml, guard/lints.floor.toml. That needs owner approval through a docket question.` Verification faults retain the diagnostic wording.

The suggested command uses `--ticket TICKET` and `--evidence TICKET`. It tells the agent to replace both with the current ticket and explain what changes and why in plain words before filing. The shell-quoted ask lists the protected paths, then the explanation line, then `Fingerprint: <digest>`. The approval predicate is unchanged. Updated AGENTS.md and the real hook tests, including an apostrophe in a path, an unrelated source file, and a malformed docket response.

Verification: watched the new message test fail on the original wording, then pass. `task ci:run` passed (19 hook tests). `git diff --check` clean. `docket check` valid, with unrelated stale go-mark warnings for dot-oqs and dot-oj7; no marks touched. In a disposable checkout, ran the emitted command with the placeholders filled using installed docket. The resulting open confirm preserved the multiline ask exactly, with the selected ticket as evidence. No real question or answer changes.

Committed `3707779b927d2f53aebeed913fb791e5e9da5013` after the coordinator finished the merge (`d2487ff`). Only AGENTS.md, agents/claude-hooks/lint-approval.py and agents/claude-hooks/test_lint_approval.py changed. Both commit hooks passed; CI tail: `Ran 19 tests in 10.859s`, `OK`, `All CI checks passed`. Tracked working tree clean; pre-existing untracked `.pi/` untouched. No push.
