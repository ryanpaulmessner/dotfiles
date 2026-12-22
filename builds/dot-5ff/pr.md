## Summary

dotfiles stops running checks on GitHub-hosted runners. Every check they ran either already runs locally or now does, apart from two dropped jobs that never failed.

```diff
- .github/workflows/ci.yml   11 hosted jobs on push to master and on pull requests
+ task ci:run                (commit-msg hook) adds Taskfile loading and installer syntax
  task ci:hooks              full guard suite, already local
  task dot:leaks             full-history gitleaks, already local
```

| Hosted job | Now |
| --- | --- |
| Scan: Secrets | `task dot:leaks` (same config and baseline). lefthook also scans staged changes |
| Lint: Yaml | `ci:yaml:lint` (same config, `--strict`) |
| Format: Lua | `ci:fmt:check` (StyLua through dprint) |
| Diagnostics: Lua | `ci:lua:lint` (same command, advisory as before) |
| Lint: Shell | `ci:shell:lint`, now also checking `config/carapace/bridge/bash/.bashrc` |
| Lint: Spelling | `ci:spelling:lint` (typos). The second scanner (codespell) is dropped |
| Lint: Brewfile | dropped: `brew bundle check \|\| true` could never fail |
| Lint: Taskfile | new `ci:taskfile:lint` (`task --list`) |
| Test: Claude guards | `task ci:hooks` |
| Test: Installation Scripts | new `ci:installer:lint` (`bash -n` on `setup.sh` and every installer script) |
| Lint: EditorConfig | dropped: the checker ran only under `if: failure()`, so it never checked anything on a normal run |

Tickets: dot-5ff

## Evidence

- **Before:** PR 154's hosted jobs were refused for GitHub billing ("recent account payments have failed…"), and docket sent it back.
- **After:** no file under `.github/` at HEAD. The new tasks pass on this branch. On broken scratch copies they fail: malformed YAML in an included Taskfile (exit 109), a bad `(` in one installer script (exit 201), and SC2086 in the carapace `.bashrc` (exit 201).
- Gates at 77789c7: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0. `task dot:leaks`: no leaks found.
- GitHub: master has no branch protection (HTTP 404, "Branch not protected"), and the rulesets list is `[]`, so no required check names change.

## Merge Danger

**Door:** two-way. Restoring `.github/workflows/ci.yml` brings the hosted jobs back.

**Blast Radius:** checks. Nothing runs on GitHub any more: a commit that skips lefthook (`--no-verify`) is now checked only at publish gates. Installed dotfiles don't change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
