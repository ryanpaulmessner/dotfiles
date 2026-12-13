# dot-s3c — shell guard

Branch `feat/dot-s3c-owner-guard`, base `ead0f251c26a08b6eb8a666f9fab33a811ff1c6f`.

- `73024d75c8e8853c0b7ab38d57e613507572edc0` ticket first.
- `ff3fc6fd80e433ad1a71d408835fba24548806dd` guard, one shell registration line, entry-point tests, CI task and AGENTS.md.

No publication, deployment, live decisions or window launches. The worktree has only the harness's pre-existing untracked `.pi/`. Ticket left open for the coordinator.

## Verification

All shell examples were inert hook inputs. Tests create isolated Git repos, a real linked worktree and a disposable HOME. Before registration the configured and linked owner tests both failed (allowed); later red cases included command substitutions and fixture config writes. Final `python3 agents/claude-hooks/test_docket_owner.py` via `task ci:run`: 10 test methods passed.

| Cases tested through block-dangerous-shell.sh | Result |
| --- | --- |
| answer, reopen, go, go --migrate, check --clean-go, triage, build-limit, future verb, deprecated owner alias, inline flag (conservatively, even though current CLI rejects inline boolean values) | 2, ask the owner through a docket question |
| absolute executable, env, command, mise, cargo run, xargs, split quotes, continuation, subshell, backticks, substitution, shell -c, pipe, newline, broken quotes | 2 |
| configured or linked cwd, cd to real, explicit real -C/--repo, cwd outside Git, unknown directory, broken or missing config | 2 |
| unrelated Git repo, cd into it, repo build limit there, isolated global limit and runtime there | 0 |
| ui send answer including reopen, go, ungo, even in another repo with shared runtime | 2 |
| direct redirects, tee, mkdir, touch, cp, mv, explicit rm, sed -i, recognizable Python writes, git-common-dir idiom, linked and absolute targets, questions, legacy ticket go field and global config edit | 2 |
| ready, question new/ls/evidence/withdraw, ui state/shot/select, store reads, copying out, normal ticket edits, fixture writes, ordinary output in a directory named docket | 0 |

`task ci:run` and the commit-msg rerun ended with `Ran 10 tests ... OK` and `✅ All CI checks passed` (41 tests across four suites). Pre-commit gitleaks, formatting, docket check and conventional commit checks passed. `docket check` reports existing stale go warnings on dot-oqs and dot-oj7; no cleanup attempted. `git diff --check` against base clean.

31 fresh subprocess calls per measurement for `git status --short`, milliseconds median/p95: helper 18.6/24.0, whole shell hook 45.5/49.3; a slower repeat after commit gave 37.8/65.3 and 100.7/189.8. Whole-hook timings include the existing enabled merge check. No Git/config lookups needed for ordinary commands.

## Rule and integration

Use the hook process's absolute XDG_CONFIG_HOME or ~/.config, not assignments in the submitted command. Parse docket/config.toml `repos` via Python 3.11+ tomllib. Expand home, compare canonical Git common dirs with inherited GIT_* stripped. For owner invocations require an unregistered Git cwd and unregistered explicit directory targets; literal cd changes context. For direct writes classify the destination by its nearest existing parent. Not a /tmp allowlist. Unknown repo, unavailable registration, empty/malformed config and owner parse errors refuse. Stale configured paths can therefore block fixture tests. Global build limits and remote window decisions additionally require distinct literal per-command XDG config or runtime directories respectively; cwd alone cannot select a window. Build-limit --repo is a boolean.

Pi can keep calling the full shell hook (exit 2) or call `python3 -I ~/.claude/hooks/docket-owner.py` directly with stdin JSON `{"cwd":"/absolute/working/directory","tool_input":{"command":"..."}}` (`cmd` also accepted). Resolve the script path before spawning without a shell. Zero allows, nonzero refuses; relay stderr or tell the agent to ask the owner through a docket question. Use the trusted harness environment. No file-tool protocol added.

## Review against base

Standards: separate stdlib helper, one registration, prior hook order intact, tests in CI. Spec: literal owner flags, known remote actions, visible shell writes, fixture distinction and documentation covered. Risk: mistake deterrence only. Shell tokenization is not execution. Dynamic aliases/variables, scripts, arbitrary interpreter or patch bodies, indirect paths, complex shell control flow, non-shell file tools, socket clients and changes to the shared config or hook can escape inspection. Literal writes to question records are conservatively refused even for non-answer fields; quoted examples can look like commands. Legacy ticket and global config edits are heuristic, not content validation. No authentication, live-window automation or end-to-end Pi test claimed.
