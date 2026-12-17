# Work email guard, round 2

## Summary

Fixed the Important finding from the first review in local commit `87c715bc02363d4d8ef35ccf1bab9751c78e5b0a`, following `4bdd8e7ff10e74c9f7ea17ad4b803727dd3ec7d7` on `feat/dot-ebo-work-email`.

The work-only check now follows Git's precedence for literal `-c` and `--config-env` options, then numbered environment settings, then the target checkout. It checks inherited and inline values. If an include or another indirect override leaves the final email uncertain, the guard refuses the commit and explains how to retry. A later explicit matching email can settle the comparison without opening the earlier include.

The staged-content scan now recognizes inline assignments and the spaced form of `--config-env`. Its Git probes discard inherited config overrides. No settings, identities, ticket records or live hooks changed.

## Evidence

The first implementation allowed both forms of `--config-env` and inherited, inline and exported numbered overrides with the wrong email. The new tests also caught unverified includes, an assignment ending in `/git` mistaken for the executable, and staged secret checks skipped with the spaced option, inline assignment or a malformed inherited include. These cases failed before their fixes and now pass.

I replayed the review cases using disposable repositories and synthetic settings. Apple Git 2.50.1 and Homebrew Git 2.55.0 agreed on the effective value in every row. The real hook received inert JSON and printed no addresses.

| Input | Git selected | Hook exit |
| --- | --- | --- |
| `--config-env=user.email=TEST_ADDRESS` | Mismatch | 2 |
| `--config-env user.email=TEST_ADDRESS` | Mismatch | 2 |
| `GIT_CONFIG_COUNT` and a numbered email | Mismatch | 2 |
| `-c include.path` | Mismatch | 2 |
| Counted setting and include followed by matching `-c user.email` | Match | 0 |
| `GIT_CONFIG_PARAMETERS` containing a conflicting email | Mismatch | 2 |

## Final gates

Homebrew tools came first on PATH. The focused suite and gates ran sequentially at low priority.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -s agents/claude-hooks -p test_lint_approval.py` | Ran 38 tests in 59.032s. OK |
| `task ci:hooks` | Ran 193 tests in 231.780s. OK, no skips |
| `task -C 4 ci:run` | All CI checks passed |
| `git diff --check` and `git diff --check e5ad71f47e897114e7974b96b92f4237cff55e79...HEAD` | Exit 0, no output |
| `docket check` in the ticket main checkout with Herdr socket access | `{"valid":true,"errors":[]}` |
| Commit hooks | No leaks. Formatting, conventional commit check and repeat CI passed |

The worktree's automatic Docket check reported unrelated warnings for its older ticket snapshot and Herdr availability. The main checkout's sandboxed check also warned about liveness. A direct check confirmed the coordinator was live, and the main checkout check with socket access had no warnings.

## Review notes

Reviewed both commits against `e5ad71f47e897114e7974b96b92f4237cff55e79`.

**Standards — Ready.** No open findings. The change stays in the guard, its existing helper and tests. The fixtures isolate HOME and XDG paths and remove inherited Git variables. The new comparison parses data without evaluating shell text. No standards decisions deferred.

**Spec — Ready.** The Important finding in the first review is fixed. Both forms of `--config-env`, numbered Git settings and direct includes are covered. Explicit settings take precedence in Git order. The refusal gives corrective steps without disclosing the values. No remaining spec findings. Separate author metadata stays outside the ticket.

**Risk — Ready.** The guard must not read arbitrary override files or skip existing protections when the email matches. A monitored named pipe substituted for the config file showed zero opens for command-line, inherited and superseded includes. A matching environment-sourced email with a protected lint change returned 2 with approval guidance. A staged synthetic secret still returned 2. Personal, linked worktree, `cd` and `git -C` cases passed. These were direct hook tests at proof level 4. The cheapest repeat check is the WorkEmail class in the focused suite. No open findings.

## Remaining work and limits

No build items remain. This is a literal command check. It does not execute shell expressions or simulate arbitrary shell programs. An opaque override can block a legitimate work commit until removed or superseded by an explicit verified setting. Live installation and separate author metadata were outside scope. No child terminals were started. Both commits are local and publication remains with the coordinator.
