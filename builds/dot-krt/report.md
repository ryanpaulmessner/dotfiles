## Summary

Both gates passed on macOS and Omarchy at `836675fd16194612e0578bbdc49e581e660f1084` on `fix/dot-krt-macos-guards`. No push or fork changes.

- `38cfe71eeb00d2c84b836f360452ed19023972c0` — test fixture. The lint tests replaced PATH with fixture directories and `/usr/bin:/bin`, excluding Homebrew. The stub also hardcoded system Python and compared physical cwd against a `/var` spelling. The isolated PATH now includes a private `python3` link to the test runner, the stub uses it via env, and the fixture resolves its temp path. Production lookup unchanged: `hook-python.sh --resolve` selected `python3.14` under the requested Mac PATH.
- `836675fd16194612e0578bbdc49e581e660f1084` — two guard bugs. Mac shfmt 3.13.1 returned numeric operators (11, 12, 13 for `&&`, `||`, `|`; 63, 64, 71 for `>`, `>>`, `<<`), not desktop 3.14.1's strings. The owner walk now reads those operators at parser-provided byte offsets so chained literal messages and quoted heredocs count as data, not commands. On macOS `cd` resolved `/tmp` to `/private/tmp`, breaking both scratch-root detection and literal-cd equality. The guard now equates the two scratch prefixes without following links below `/tmp`. Literal scratch writes pass and computed destinations previously missed are refused. No decision changes expected on the pinned desktop stack. AGENTS.md records both differences.

## Evidence

Bundled `ee179b12fd4a7c80e7b93d69479ecb69dc10549d` into a disposable Mac clone. Reproduced lint interpreter failures plus 10 message and 6 scratch failures (2 false refusals and 4 missed refusals). Baseline `ci:hooks` counted 80 failures and 3 errors including subtests and cascading fixture errors. After fixes the Mac lint module passed all 28 tests, and the focused owner cases passed. Desktop focused modules passed 64 tests. Both commit hooks passed. Main-checkout `docket check` valid, unrelated dot-hew warning.

Fresh Mac clone at the final SHA, Homebrew first, `nice -n 19 task -C 3 ci:run` (exit 0), actual tail:

```
OK
..
----------------------------------------------------------------------
Ran 24 tests in 38.787s

OK
✅ All CI checks passed
```

Mac `nice -n 19 task -C 3 ci:hooks` (exit 0):

```
test_unreported (test_stalled_go.StalledGo.test_unreported) ... ok
test_untrusted (test_stalled_go.StalledGo.test_untrusted) ... ok

----------------------------------------------------------------------
Ran 194 tests in 398.298s

OK
```

Desktop `nice -n 19 task -C 4 ci:hooks` (exit 0):

```
Ran 194 tests in 114.843s

OK
```

Desktop `nice -n 19 task -C 4 ci:run` (exit 0):

```
Ran 36 tests in 26.779s

OK
✅ All CI checks passed
```

No skips in either full guard suite. Mac checkout clean; removed the throwaway directory and verified absence. Terminals `work_mac/t3y` and `work_mac/t4x` both exited and were confirmed finished; coordinator owns removal. Desktop index and tracked worktree clean (`git diff --exit-code HEAD`); `git status -suall` shows only `?? .pi/jev-lens.log`, the live harness log already present at first status. No build artifacts left.

## Review notes

Reviewed `ee179b12fd4a7c80e7b93d69479ecb69dc10549d...HEAD` locally.

- Standards: no open findings. Scope limited to guard, tests and reference docs. No new command registrations, shell config or dependencies. Diff check clean.
- Spec: no open code findings. Existing regression cases exercise the original failures. Added mixed physical/logical paths, a disallowed scratch alias, and allowed and protected append heredocs. Only workspace caveat is the pre-existing harness log above.
- Risk: no open findings. Both real hook suites check owner flags, chained commands, protected redirect targets, computed paths, symlink escapes and writable session modes. The change does not grant general symlink equivalence or extend the fixture PATH to installed docket. No persistence or registration changes.

Remaining: coordinator publication and fork retry (dot-iiz). No live Claude session or fork merge tested; no installations or live hook registrations changed.
