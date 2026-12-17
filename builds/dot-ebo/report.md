# Work email guard for dot-ebo

## Summary

Local commit `4bdd8e7ff10e74c9f7ea17ad4b803727dd3ec7d7` on `feat/dot-ebo-work-email` adds a work-only check to the sensitive commit hook's existing Python helper. It uses the main checkout under `~/dev/work` to identify work repositories, even through a linked worktree. It compares the target's effective `user.email` with the value in the dotfiles `gitconfig` beside the resolved hook tree. That reference lookup ignores includes and repository overrides.

Missing, empty, unreadable or mismatched settings block a work commit with guidance to check the dotfiles config and conflicting overrides. Neither address appears in the refusal. No live settings, Git identities or hook registrations changed.

## Evidence

- Before the fix, six planted violations returned 0 where the hook should have returned 2. A second failing run showed ignored command overrides in both directions.
- After the fix, `python3 -B -m unittest discover -s agents/claude-hooks -p test_lint_approval.py` passed all 34 tests. The six WorkEmail tests invoke the shell hook with inert JSON, synthetic addresses and isolated Git repositories.
- Additional probes against the committed hook gave the following results.

```text
Linked worktree via git -C and cd: missing 2, mismatched 2, matching 0
Personal main, linked inside work: 0
Matching work email, protected lint change: 2 with approval guidance
```

- The tests caught all five temporary mutations covering the work root, inverted comparison, linked location, ignored override and skipped guard.

## Final gates

Homebrew tools came first on PATH. Both gates ran in sequence at low priority.

| Check | Result |
| --- | --- |
| `task ci:hooks` | Ran 189 tests in 201.882s. OK, no skips |
| `task -C 4 ci:run` | All CI checks passed |
| `git diff --check` and committed diff from `e5ad71f47e897114e7974b96b92f4237cff55e79` | Exit 0, no output |
| `docket check` in the ticket main checkout | `{"valid":true,"errors":[]}` |
| Commit hooks | No leaks, formatting and conventional commit checks passed, CI passed again |

The automatic pre-commit Docket check accepted the older worktree ticket snapshot with unrelated warnings for dot-2dj, dot-36z, dot-hew and dot-vtb. The main checkout reported no warnings.

## Review notes

**Standards — Ready.** No findings. The helper reuses the existing target parser and restricted Git probes. Disposable repositories strip inherited Git settings and isolate HOME and XDG paths. The change is a stateless comparison. No standards decisions deferred.

**Spec — Ready.** No findings against the current dot-ebo. Main checkout location selects the policy. The target worktree supplies the effective `user.email`, including the last literal `-c user.email` on each commit. Tests check the guidance and reject address disclosure. Separate author metadata such as `--author` is outside the ticket's user.email check.

**Risk — Ready.** No open findings. The safety check is that a linked checkout uses its main repository for classification and its own config for the comparison. Direct hook probes reached proof level 4. A personal main checkout linked inside the work root passed. A matching work email still reached both the secret and approval checks. The cheapest regression check is the WorkEmail test class. Live installation was excluded by the brief.

## Remaining work

No build items remain. This checks literal Git commit commands handled by the existing parser. It does not simulate arbitrary shell expansion or validate separate Git author or committer environment variables. No live agent installation or preview was attempted. No child terminals were started. The branch is local and the coordinator owns publication.
