## Summary

Commit `c0f94b372f6813c7b804d1843254e2b6049161d4` on `fix/dot-36z-message-text-in-chains` changes `agents/claude-hooks/docket-owner.py` and `test_docket_owner.py` only.

Confirmed cause: `message_data` read arguments only on top-level commands, so a `BinaryCmd` or group left the literal body exposed to recursive shell checks that interpreted its backticks and `>` as executable syntax.

The guard now follows both sides of `&&`, `||` and pipes, and statements inside braces and subshells. Semicolon-separated statements already worked. No extra process, inventory query or parse per command. The existing fast path is unchanged; matching commands visit the additional statement nodes and inspect their arguments in memory. Timing was not benchmarked.

## Evidence

Replayed the saved command as PreToolUse JSON through this checkout's `block-dangerous-shell.sh`, never as shell code. Before: cd only, pipe only and both each returned 2 with the refusal below. Standalone, without backticks, or without `>` returned 0. After: cd only, pipe only and both each returned 0 with empty stdout and stderr. The new regression test had 11 failing subtests before the fix and passes now.

Real hook, stand-in inventory and configured scratch checkout, verbatim body. Each 0 was silent. Each 2 had empty stdout and stderr beginning `BLOCKED: Owner action or unclear target: ask the owner through a docket question.`

| Input | cd | pipe | both | semicolon | OR | braces | subshell |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Literal message | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Append `&& docket go x --owner` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Redirect `> questions/x` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Add argument `--owner` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Double quotes with `$(docket go x --owner)` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Append `&& touch steps/x` | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

With both cd and pipe, update body, close reason, question ask, question title and note text each returned 0. Wrapping the new command in a substitution returned 2.

- `nice -n 19 task -C 4 ci:hooks`: Ran 181 tests in 82.243s, OK.
- `nice -n 19 task -C 4 ci:run`: ✅ All CI checks passed. Commit hooks passed too (unrelated dot-hew ticket warnings); main checkout `docket check` valid, no errors.
- `git diff --check` clean. Only the pre-existing untracked `.pi/jev-lens.log` remains. No terminals started.

## Review notes

Reviewed against `8b864d6dffbf8d628829d02161c3e6fee42214b0` in this session.

- Standards: no findings. The focused change reuses the parsed tree and existing message rules. Tests use the disposable hook fixture.
- Spec: no findings. All requested forms and twins covered. The separate statement walk avoids extending the bottom-up owner-request visitor's reach into substitutions for ordinary messages.
- Risk: no findings. Argument and redirect subtrees are not followed, cat heredoc handling remains top-level only, and span replacement is unchanged. No persistence, protocol, API, shared config or concurrency changes.

Ready for coordinator review. Not verified: installed guard after merge (coordinator replay pending), macOS or Python 3.9. No installation, publication or ticket changes.