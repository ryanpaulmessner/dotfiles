# Review: dot-5ff

Head 77789c7.

## Verdict

Ready to publish.

## Checked

- The inventory covers all 11 hosted jobs. "Covered" claims match `taskfiles/ci.yml` (`ci:yaml:lint`, `ci:fmt:check` StyLua, `ci:lua:lint`, `ci:spelling:lint` typos, `ci:hooks`, `dot:leaks`).
- Drops are sound. The Brewfile job used `brew bundle check || true`, which can't fail. The EditorConfig job ran its checker only under `if: failure()`, so it never checked anything on a normal run.
- Moved: `ci:taskfile:lint` (`task --list`) and `ci:installer:lint` (`bash -n`, which fails on any script, not only the last). ShellCheck now also covers `config/carapace/bridge/bash/.bashrc`. Each was shown failing on a broken scratch copy, then reverted.
- `.github/` holds no files at HEAD. Branch protection: none, and rulesets: `[]` (coordinator's read).
- AGENTS.md no longer mentions hosted CI. The lint-approval line in the ticket was my error: `lint-approval.py` applies only to the docket repo.
- My own checks: `task ci:taskfile:lint ci:installer:lint ci:shell:lint` passed, and `task dot:leaks` found no leaks. The gates in `gates.json` at 77789c7 both exit 0.
