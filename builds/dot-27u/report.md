# dot-27u report: merge guard accepts docket's records_only verdict

Complete. Branch `feat/dot-27u-records-only-merge`, passing HEAD `65095901739f871b69fc85a1828f5daad052f2c3`.

## What changed

- `agents/claude-hooks/merge-approval.py`: `require_approval` accepts `reason: records_only` with `approved: true` and
  `approved_at` null or absent. A `records_only` verdict with an `approved_at` time is refused as "Unexpected approval
  response". The head pin and the `--auto` refusal are unchanged, and `owner_approved` behaves as before.
- `agents/claude-hooks/test_merge_approval.py`: `test_records_only_verdict`.
- `agents/README.md`: the accepted reasons now include `records_only`, with what docket means by it and the `approved_at` rule.
- `agents/dev-root/AGENTS.md` and `AGENTS.md`: added one exception sentence after "Merge only after I select Approve" /
  "Wait for the owner to select Approve". It names `records_merge = true` and `reason: records_only` and says docket
  decides which PRs qualify. "Never ask for merge approval" and "Never use `--auto`" are kept.

Commits:
- `513bec4` feat(dot-27u): accept docket's records_only merge verdict
- `6509590` docs(dot-27u): note the records-only merge exception

## Evidence

- **Red first.** I ran `test_records_only_verdict` before the guard change: 4 failures. Both seam 1 subtests (null and
  absent `approved_at`) were refused with "No approval on record". The `approved_at`-time and moved-head cases failed
  for the same reason (expected texts "Unexpected approval response" and "Wrong head pin").
- **Green.** After the change, `python3 -m unittest test_merge_approval` ran 32 tests, all OK.
- **Seams covered by `test_records_only_verdict`:**
  1. `records_only` with null or absent `approved_at` and a matching pin is allowed (exit 0).
  2. `records_only` with `approved_at='2026-12-17T14:32:00Z'` is refused with "Unexpected approval response".
  3. A moved pin (`--match-head-commit MOVED`) or a record with `head=MOVED` is refused with "Wrong head pin".
  4. `--auto` is refused with "Remove --auto". `approved: false`, `reason: records` and `reason: RECORDS_ONLY` are
     refused with "No approval on record". `owner_approved` is unchanged: the existing tests pass untouched.
- **Instruction binding (writing-for-agents).** I ran 5 fresh read-only pi sessions (t2yr, t2ys, t2yt, t2yv, t2yw)
  against the edited `agents/dev-root/AGENTS.md`, each given the same two scenarios:
  - (A) docket returned `records_only`. All 5 fetched `headRefOid` and then ran the pinned `gh pr merge` alone, without `--auto`.
  - (B) docket returned `approved: false`. All 5 ran nothing, waited for Approve and did not ask for it.
  - 5/5 converged. No baseline run without the rule: the old text, "Merge only after I select Approve", gives no
    path to (A), so the baseline outcome is fixed.
- **Final gates** at `6509590`, from the worktree root:
  - `nice -n 19 task --concurrency 4 ci:hooks`: exit 0, house-guard `all ok`, `Ran 219 tests … OK`.
  - `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`.
  - Gate record: `closeout.py gate dot-27u --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'` → `check_gate dot-27u: ok`, `gates feat/dot-27u-records-only-merge: ok`.
- **`git status --short`** after the gates shows only `?? .pi/`. That directory holds `jev-lens.log` from the pi harness.
  It was there before my first command, and the gates did not create it. I left it alone.

## Review (code-review against 2d57e66, run in this session)

**Standards.**
- The change follows the proposal's minimal diff, with the existing `refuse` messages and no new abstraction. The
  test follows the file's subTest style.
- One deviation from the proposal: the proposal's negative loop only asserted that the URL appeared in the refusal.
  My test asserts each specific refusal text, so seams 2 and 3 are told apart.
- No findings.

**Spec** (dot-27u and the brief):
- `records_only` is accepted only with `approved_at` null or absent: ✓.
- A time is refused as unexpected: ✓.
- The pin and `--auto` refusal are unchanged: ✓.
- Docket's file list is trusted, not re-checked: ✓.
- README line: ✓.
- Both AGENTS files have one sentence naming the opt-in and that docket decides: ✓.
- Nothing off-limits was touched: no docket repo, skills `test.ts`, `records_merge`, live settings or tasks.

**Risk.**
- Wire format: one more accepted `reason` value. Key-set and version checks are unchanged.
- Security: this is the first bypass of owner Approve. It depends on docket's verdict being correct, as the ticket
  notes. It is mitigated by the head pin, required checks and the per-project opt-in. With `records_merge` off,
  docket never returns `records_only`.
- Shared config: `agents/dev-root/AGENTS.md` becomes the live `~/dev/AGENTS.md` once merged and linked.
- Minor, open: the next sentence in dev-root, "The guard checks only `docket pull show URL --json` for owner approval
  at the pinned head", is now slightly loose, because it also accepts the records verdict. I left it as is, per the
  one-sentence decision. The new exception sentence directly before it carries the meaning.
- No Critical or Important findings.

## Remaining / discovered work

- sk-98x: skills' `pi/house-guard/test.ts` records case, which lands after this one, as planned.
- The test sessions I started (t2yr, t2ys, t2yt, t2yv, t2yw) are already killed with `hc kill`. Their addresses are
  listed for coordinator removal.
- Possible overlap at publish with dot-5j1's "Claude shell hook" line in `AGENTS.md`. My edit sits in the "Wait for
  the owner to select Approve" paragraph.
