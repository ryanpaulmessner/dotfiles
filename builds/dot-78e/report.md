# dot-78e — ready for coordinator review

`cf0a59e9ef9f438fac2b35dc72328de22eaff8d2` on `feat/dot-78e-narrow-lint-approval`, reviewed against `7614e612e90ac12a43e6ad528b4b7e2168d13b03`. No push, PR, child terminals or ticket changes.

## Scope (corrected by t16s)

| Protection | Before | After |
| --- | --- | --- |
| Scripts | All of `scripts/` | Only `scripts/gate.sh`, `scripts/lint_floor.py`, `scripts/guard-text.sh`, `scripts/guard_text.py` by exact path. Independent rules below still apply. |
| Other whole trees | `guard/`, `.cargo/`, `.github/workflows/` | Same |
| Tool basenames at any depth | `deny.toml`, `clippy.toml`, `.clippy.toml`, `rustfmt.toml`, `.rustfmt.toml`, `rust-toolchain`, `rust-toolchain.toml`, `mise.toml`, `.mise.toml` | Same, including under `scripts/` |
| Every `Cargo.toml` | Lint tables and profile overflow checks; whole file inside protected trees | Same rule, with `scripts/` no longer a whole tree |
| Directory replacements | Files or links replacing protected directories or their ancestors | Same, including `scripts` itself |

The three TOML configs were already protected, not additions. Updated AGENTS.md and the shared path predicate used for staged and worktree checks. Docket detection, byte comparison, question text, hashing and approval lookup unchanged.

## Evidence

Red on baseline: adding `scripts/mac/setup.sh`, modifying `scripts/helper.sh` (staged, `-a`, path and preceding add), lookalike paths and mixed fingerprint test all failed as expected. Green: 28 focused tests including add/modify/delete and both rename directions for all four scripts, refusals and accepted fingerprints.

Scratch `git clone --no-local` of docket `f540d6c737802df2c8f1a4046bb102120f7c8c10`, isolated HOME, inherited GIT_* stripped, empty question list stub. Invoked the actual worktree `block-sensitive-commit.sh` with `git commit -m test` payload before committing. Added `scripts/mac/setup.sh`: exit 0, stdout and stderr empty. Scratch Git output:

```
[main fdc3d1a2] test
 1 file changed, 1 insertion(+)
 create mode 100644 scripts/mac/setup.sh
```

Modified `scripts/gate.sh`: exit 2, stdout empty, commit stopped. Stderr identical byte for byte to the baseline hook on the same index:

```
BLOCKED: This commit changes docket lint configuration: scripts/gate.sh. That needs owner approval through a docket question.
In /tmp/tmpikjmx7re/docket, replace both TICKET placeholders with your current ticket ID. Before filing, replace the bracketed line with what changes and why in plain words.
docket question new --ticket TICKET --kind confirm --title 'Approve lint configuration?' --ask 'Approve lint changes to scripts/gate.sh?
[What changes and why]
Fingerprint: 3cb1f4cf6025c1d9039dd87d65467ebd10eb0578bc99521815dd742a1952cc02' --recommend yes --evidence TICKET
```

## Review

- Standards: ready. Three scoped files, no new dependencies, existing CLI fixture and isolated Git environment. No open findings.
- Spec: ready under t16s correction. Retained nested configs and toolchain/mise tests; moved quoting and ignored-file fixtures to protected paths. No open findings.
- Risk: unchanged protected inputs retain their fingerprints (comparison above). A previously accepted mixed diff that included ordinary scripts will need a new answer for the remaining protected changes. Script-only changes no longer need approval. A hypothetical `scripts/**/Cargo.toml` now uses semantic rather than whole-blob fingerprinting for plain commits; docket tracks none there. No persistence, API or concurrency changes. No critical or important findings.

## Final gates

`PYTHONDONTWRITEBYTECODE=1`, nice 19, sequential gates:

```
python3 -B -m unittest discover -s agents/claude-hooks
Ran 171 tests in 75.098s
OK
task --concurrency 4 ci:run
✅ All CI checks passed
```

`git diff --check` clean. Main checkout `docket check`: `{"valid":true,"errors":[]}`. Commit hooks passed including CI; worktree docket check warned about backlog Go marks on dot-78e, dot-a6g and dot-rv6. Git status unchanged from entry: no tracked changes, only pre-existing untracked `.pi/jev-lens.log` (harness log left untouched). No gate artifacts.

Not verified: live hook installation, real owner records, macOS. No real questions filed. No further implementation work; publication and ticket close-out remain with coordinator.
