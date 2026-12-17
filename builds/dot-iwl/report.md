# dot-iwl — chained docket commits

Branch `fix/dot-iwl-lint-hook-chained-commits`, reviewed against `d6621e1d6735e64e69f01bf257ba000c1d02192d`.

- `76fd72b3548f5104151bc287e81961d278d6d2d4` — ticket first.
- `cb467b94904a04fcfc25b89ac2f4c93597352632` — lint hook and real entry-point tests.

In a disposable clone named `docket`, submitted `git add a && git commit -m one && git add b && git commit -m two` to `block-sensitive-commit.sh`. Before: either pair alone exited 0; together exited 2 with `Cannot verify docket lint approval`. The first commit set the same flag as an unknown mutation. After: pairs alone and together exit 0. With an unstaged clippy.toml edit the chain exits 2:

> BLOCKED: This command has more than one commit and docket lint configuration differs. Run one commit per command.

## Review

- Standards: Python stdlib, existing raw diff and worktree checks, no live checkout changes. Tests use isolated Git fixtures and the real Bash entry point. `git diff --check` clean.
- Spec: collect docket commits before deciding. For chains check every targeted checkout once, including whole-file changes to any Cargo.toml (even dependencies), modes and untracked protected paths. Single commits retain semantic manifest checks and the original approval fingerprint. Tests cover two and three commits, linked checkouts, staged and unstaged differences, untracked files and malformed TOML. Re-run `python3 agents/claude-hooks/test_lint_approval.py -k chained` (3 tests).
- Risk: still refuses uncertain Git mutations before commits (restore, checkout, apply, stash, mv, rm, reset), interactive/patch/include forms, add --edit/--chmod and Git overrides in chains. Malformed staged TOML and probe failures remain verification faults. As before this is a preflight of literal Git commands, not a sandbox: arbitrary shell writes, aliases, scripts and changes after inspection are outside the guarantee. Ignored files follow the existing force-add rule.

`docket check` valid, unrelated stale go marks on dot-oqs, dot-oj7, dot-s3c and dot-v8o. Both commits passed pre-commit and commit-msg. `task ci:run` passed directly and at commit (all six suites, 65 tests). Final tail:

```text
Ran 22 tests in 6.355s
OK
✅ All CI checks passed
✔ conventional commits (0.02 seconds)
✔ ci (6.44 seconds)
```

Tracked tree clean; pre-existing untracked `.pi/` untouched. No push, PR, ticket closure, owner actions or live hook changes. No scratch windows opened.
