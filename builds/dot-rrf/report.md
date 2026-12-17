# dot-rrf

## Summary

GitHub CI keeps all 11 jobs and only `workflow_dispatch`. Lefthook runs `task ci:push` before push. The final clean run added **5m23s** per push on this Mac, including 5m20s for guard tests. Commit checks remain separate. `task doctor` now checks all three executable hooks. README and AGENTS.md describe the split.

Commits on `chore/dot-rrf-local-checks`:

- `14c44721da6b0bf09cdb4f801f4e11ca70cd84e8` local checks, docs, doctor and the coordinator-requested Pi state ignore
- `09c78a0bab0dabe91d24d807398859564af92449` workflow triggers only
- `ce8542faba4a3d0edd7d9615dc0e76850d89dd89` Python preflight

The coordinator corrected the brief: the fingerprint rule applies to the `docket` prefix, not this repo. No refusal or fingerprint appeared. The coordinator authorized committing the staged workflow unchanged for review in the PR. No push, PR, settings change or manual CI run.

## Evidence

I planted and removed each fault in a disposable clone. No fault was committed. Task returned 201 for each failing task except `task --list`, which returned 109.

| Former CI job | Local command | When | Fault that failed |
| --- | --- | --- | --- |
| secrets | `task dot:leaks` | push, staged scan separately at commit | Changed one history baseline fingerprint. Gitleaks found one leak. |
| yaml-lint | `task ci:yaml:lint` | commit and push | Unclosed YAML sequence |
| lua-formatting | `task ci:lua:format` | push | `local x=   2` produced a StyLua diff |
| lua-diagnotics | `task ci:lua:lint` | commit and push | `local x = )` produced Neovim E5113. `loadfile` compiles files under `config/nvim/lua` without running plugins. It checks syntax, not runtime errors. |
| shell-lint | `task ci:shell:lint` | commit and push | Unquoted `$1` produced SC2086 in both a spaced filename and an extensionless script. |
| spelling | `task ci:codespell` | push, typos separately at commit | `teh` in README failed codespell with status 65. The same typo in a test file stopped Lefthook with exit 1. |
| brewfile-lint | `task ci:brewfile:lint` | push on macOS, explicit Linux skip | `brew (` failed Ruby parsing. No package installation or Brew DSL evaluation. |
| taskfile-lint | `task --list` | push | Malformed Taskfile sequence failed parsing. |
| guard-tests | `task ci:hooks` | push, subset at commit | Discovered a new failing unittest. 194 ran, only the planted failure failed. |
| installation-test | `task ci:installer:lint` | push | `if then` failed `bash -n` independently in setup.sh and an installer script. |
| editorconfig-lint | `task ci:editorconfig:lint` | standalone by coordinator decision | Bad indentation and missing final newline in setup.sh raised 439 existing errors to 441. |

[Run 50128635491](https://github.com/ryanpaulmessner/dotfiles/actions/runs/50128635491) logged successful yamllint, `stylua --check .` and codespell. ShellCheck did **not** scan: both find calls reported `paths must precede expression` after glob expansion, then the action exited 0. Local ShellCheck really runs. The EditorConfig action only installs the checker. Its only invocation in CI requires a previous failure. Standalone `uvx` checker 3.11.1 and upstream 4.0.2 both found 439 existing errors. No baseline or unrelated formatting changes. Homebrew StyLua 2.5.2 passed versus 2.0.2 in CI.

## Final gates

- With `/opt/homebrew/bin` first on PATH, `nice -n 19 task -C 4 ci:run` passed. Final commit-msg CI took 86.19s. Initial typos rejected the literal codespell exceptions, now isolated on the allowlist line. Initial dprint rejected generated Bifrost JSON. The requested `.gitignore` lines removed it from git status without formatting it.
- `nice -n 19 lefthook run pre-push --no-auto-install --colors off` on clean HEAD exited 0. `task ci:push` scanned 2,394 commits, `no leaks found`. `task ci:hooks`: `Ran 193 tests in 320.505s`, `OK`, no skips. `✓ full checks (322.98 seconds)`. Wall time 323.011s.
- Ruby YAML parse asserted only `workflow_dispatch` and 11 jobs. `git diff --check` against `2d7072f048925198c53799c88f15bb9717f4be4d` passed. Worktree clean. Docket check reported valid, with unrelated ticket warnings.
- Five of five fresh AGENTS.md lookup sessions identified the correct commit and push commands, manual CI and standalone EditorConfig. Stopped `t8q`, `t8r`, `t8s`, `t8t`, `t8v` with `hc kill`. Coordinator owns removal.

## Review notes

### Standards

No open finding. The full guard suite clears inherited `GIT_*` before unittest discovery, checks shfmt and jq, and uses the existing Python resolver. No extra hook runner. The allowlist line uses the repo's line-specific typos directive for the two intentional misspellings.

### Spec

Fixed an important skip in `lefthook.yml`: on a clone with no push diff, the initial job returned success without running. The job now supplies `Taskfile.dist.yml` as its input. The same clone blocked the planted spelling error. GitHub's master branch API reported `protected: false`, required checks empty, and no applicable rules. No open implementation finding under the revised brief.

### Risk and remaining verification

Lefthook syncs shared hooks by itself when a worktree's configuration changes. The workflow commit attempt printed `sync hooks: ✔️(pre-push, pre-commit, commit-msg)` and created the shared pre-push hook. I did not run `lefthook install`. The coordinator asked to leave the hooks alone.

With system Python 3.9 first on PATH, the first workflow commit attempt reached commit-msg, failed importing `tomllib` and parsing a modern f-string, and did not commit. The Homebrew-first retry passed. After the follow-up, both `ci:run` and `ci:push` immediately exited 201 on that old PATH with `Guard tests need Python 3.14 or newer. Put a compatible python3 first on PATH.`

Install `uv` if `uvx` is absent. Removing it from PATH produced an explicit `uvx` not found error, status 127. First use needs package access. No system packages installed. New checkouts need the repo's normal hook setup. Local gates depend on hooks being active and check the working tree, not a separate checkout of each pushed ref.

Omarchy, live doctor, actual PR event behavior, manual dispatch and Docket approval with no checks remain unverified here. The coordinator owns publication and those live checks. The manual workflow still has its existing ShellCheck and EditorConfig gaps and permissive Lua/Brewfile steps, as requested.
