## Summary

**This is the first change that lets a pull request merge without your Approve.** It applies only to a PR that changes nothing but `tickets/`, into the work branch of a project where you've set `records_merge = true`. Docket decides which PRs qualify. The merge guard now accepts docket's answer for those. Every other merge still needs your Approve for its current head.

```diff
 require_approval(url, pin)
   version, keys, URL checks                                  # unchanged
+  if reason == records_only and approved_at is set: refuse as unexpected
-  if not approved or reason != owner_approved: refuse
+  if not approved or reason not in (owner_approved, records_only): refuse
   if head != pin: refuse                                     # unchanged
 --auto: refuse                                               # unchanged
```

The shared `~/dev/AGENTS.md` (`agents/dev-root/AGENTS.md`) and this repo's `AGENTS.md` each gain one exception sentence after "Merge only after I select Approve". "Never ask for merge approval" and "Never use `--auto`" stay. `agents/README.md` lists the new reason.

Tickets: dot-27u

## Evidence

Nothing to try yet. Nothing changes until docket's half (docket-0my) ships and you turn on `records_merge` for a project. Until then docket never returns `records_only`.

- **Before:** `test_records_only_verdict` failed 4 ways. All four cases got "No approval on record", even the ones that should get "Unexpected approval response" or "Wrong head pin".
  **After:** `test_merge_approval` 32/32 pass. The test covers:
  - `records_only` with no owner time at the pinned head is allowed.
  - One that carries an owner time is refused as unexpected.
  - A moved head is refused.
  - `--auto`, `approved: false` and misspelled reasons are refused.
  - The `owner_approved` tests pass unchanged.
- Instruction check: 5 fresh agent sessions read the edited shared AGENTS.md.
  - Given a `records_only` answer, all 5 merged with the pinned command alone, without `--auto`.
  - Given `approved: false`, all 5 waited and didn't ask for approval.
- Gates at `6509590`: `task ci:hooks` (219 tests and the house-guard test) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Reverting restores Approve-only merges.

**Blast Radius:** every repo whose merges this guard checks. The guard links live, so it takes effect at merge. The new path trusts docket's `records_only` verdict, including its check that only `tickets/` changed, the same way it trusts `owner_approved` today. A docket bug there would let a non-tickets change merge without you. The head pin, required checks and the per-project opt-in limit that. Skills' matching house-guard test case (sk-98x) follows this PR.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
