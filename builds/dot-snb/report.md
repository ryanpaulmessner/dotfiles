# dot-snb build report

## What changed

The shell guard now checks executable Git arguments for hard resets, forced cleans, forced branch deletions and broad checkout or restore operations. The shared shfmt walk allows quoted examples in commit messages, Herdr messages and Docket notes. It follows the tested wrappers and command chains, refuses ambiguous Git words, and uses the original grep patterns when the walk fails. The four rules retain their original refusal text.

Local commit `c7859a9144288860d79faa028625d813d6af68e8` on `fix/dot-snb-git-rules`. The worktree is clean.

## Evidence

- The original hook failed all 15 quoted-message cases through inert PreToolUse JSON in disposable repositories. It also allowed 40 cases that the brief required to refuse, covering absolute Git paths, Git directory options, computed names, shell strings and unresolved arguments. The literal refusal, safe-neighbour and legacy fallback groups passed on the original hook.
- The updated hook passed all 37 tests in `PATH=/opt/homebrew/bin:$PATH nice -n 19 python3 -B agents/claude-hooks/test_dangerous_shell.py -v`. The tests exercise the original refusal text, shell and argument wrappers, command chains, unresolved words, malformed input, and both missing and failing shfmt.
- `PATH=/opt/homebrew/bin:$PATH nice -n 19 task ci:hooks` reported `Ran 261 tests in 453.593s` and `OK`.
- `PATH=/opt/homebrew/bin:$PATH nice -n 19 task -C 4 ci:run` reported `All CI checks passed` after a test-name spelling fix. The final run exercised the renamed test with the rest of the shell suite. Seven platform-specific service cases skipped on macOS.
- `git diff --check` and the committed diff check against `4ce987075fb3c0361f2af3a644c617929c5d3396` passed. The commit passed secret scanning, formatting, Docket validation, conventional-commit validation and the commit hook's CI run.
- `docket check` in the ticket checkout returned valid with two existing ticket warnings.

The first focused run overlapped an in-place edit and produced a shell syntax error. The fresh focused run passed. The first commit gate flagged the test name's spelling, which was corrected before the final gate and commit.

## Review notes

### Standards

Reviewed the committed diff against `4ce987075fb3c0361f2af3a644c617929c5d3396`. The rules reuse the shared Git subcommand parser and wrapper walk. Tests invoke the real hook with inert input. The test-name spelling finding was fixed. No open Standards findings.

### Spec

The test matrix covers the quoted-text allowances, refusals, safe neighbours and parser fallback from the brief. The original hook did not refuse every requested wrapper or computed form, as shown by the baseline run. The current hook refuses those cases and preserves the original messages. No open Spec findings.

### Risk

The main risk was losing enforcement when moving from raw text to parsed words. The baseline and updated-hook runs prove the intended difference for the tested inputs. The fallback preserves the legacy checks when shfmt is unavailable. Ambiguous arguments relevant to a matched rule can be refused until those words are literal. The tests verify the supported shell forms without executing the Git commands. No open Risk findings.

## Remaining work

Coordinator review and publication.
