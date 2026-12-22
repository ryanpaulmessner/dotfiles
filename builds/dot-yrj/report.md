# dot-yrj build report

Commit: `372b5ed0d08402b822fd2825bb99f95f9805da42` (`fix/dot-yrj-backtick-recursion`). Worktree clean after the gates. No push or live settings changes.

## What changed

`agents/claude-hooks/docket-owner.py` no longer recurses when `shlex` returns the same token it was asked to parse. At that point it uses the existing `shfmt` parser on the original source, where shell quoting is still intact. Commands with real substitutions, and commands the parser cannot classify, still get the original refusal. The fix checks for progress rather than splitting punctuation: redirect handling keeps the same tokens and rules.

`agents/claude-hooks/test_dangerous_shell.py` covers both ticket patterns, the exact sk-xr6.33 search, and a backtick after `<`. It also checks record writes inside backtick substitutions, including one in a redirect target. The hook inspects the fixture commands; it does not execute them.

## Evidence

- RED: `PYTHONPATH=agents/claude-hooks PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_dangerous_shell.QuotedSearchPatterns test_dangerous_shell.InlinePythonRecords.test_backtick_substitution_in_redirect_target_is_checked` refused all four quoted searches with exit 2 and `Owner action or unclear target`; the substitution refusal test passed. The pre-fix run of `test_dangerous_shell test_git_limits` had only the then-present quoted-search failures. The plain redirect and backtick record-write cases passed before the code change.
- GREEN: `nice -n 19 env PYTHONPATH=agents/claude-hooks PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_dangerous_shell test_git_limits` ran 51 tests, all passing. The final focused rerun of `test_docket_owner.DocketOwner.test_chained_message_data`, `test_dangerous_shell.QuotedSearchPatterns` and `test_dangerous_shell.InlinePythonRecords` ran nine tests, all passing. `docket check` in the main checkout returned `valid: true`.
- The live guard refused an optional diagnostic with `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` I did not retry it. Exact command:

  ```sh
  printf '%s\n' 'printf example >`printf sample`' | shfmt --to-json | jq '.. | objects | select(.Type? == "CmdSubst")'
  ```

## Review findings

Reviewed against `fa5b57468faa9cf992f5cc87f47346bb3cde62c0`.

- **Standards: Ready.** No open findings. The fix reuses the existing parser, deadline and refusal handling. Only the hook and its seam tests changed.
- **Spec: Ready.** The first commit check caught a changed refusal message and an unexpected allowance in the existing chained ticket-message tests. The final implementation refuses either substitution syntax or unclassifiable source on the non-progress path. The unchanged chained cases now pass, along with the ticket's positive and negative cases.
- **Risk: Ready, proof level 4.** The new branch does not allow an ambiguous token merely because it fails to make progress. The real hook returns 0 for literal searches and 2 for the protected write and redirect fixtures. A command that combines this lexer edge with a real substitution still fails closed, as before. No claim about unrelated shell forms or live installation.

## Final gates

Recorded by `closeout.py gate` from the main checkout, in this order, against `372b5ed0d08402b822fd2825bb99f95f9805da42`:

1. `nice -n 19 task --concurrency 4 ci:hooks`: exit 0 (includes house-guard).
2. `nice -n 19 task --concurrency 4 ci:run`: exit 0. The commit's separate `ci:run` also printed `All CI checks passed`.

Terminal `t553` exited 0 with `check_gate dot-yrj: ok` and `gates fix/dot-yrj-backtick-recursion: ok`. Receipt: `~/dev/dotfiles/builds/dot-yrj/gates.json`. No test sessions were started. No remaining build work; publication belongs to the coordinator.
