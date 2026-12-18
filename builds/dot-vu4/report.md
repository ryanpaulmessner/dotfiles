## Summary

```text
docket guard paths --json fails
  guards fall back to MINIMUM
    data       + signed-approval, pulls, remote, requests.json, sent-back
    git_common + docket/kept, docket/questions, docket/steps
    checkout, owner_flags, owner_commands, owner_ui_send: unchanged
docket answers
  live list still wins (it must still include MINIMUM)
merge-approval.py: no code change; a v2 (signed) verdict passes as-is
```

Tickets: dot-vu4

## Evidence

- **Seam 1: fallback** (`test_docket_owner.DocketOwner.test_fallback_covers_live_records`). With docket failing, it writes into each new `data` entry (configured repo and scratch repo), and into each new `git_common` entry (in the main checkout, plus the common dir from a linked worktree). Every write is refused, while `touch README.md` passes.
  **Before:** 13 failing subtests at a89237c with only the test applied. **After:** pass.
- **Seam 2: v2 verdict** (`test_merge_approval.MergeApproval.test_signed_receipt_verdict`). Docket's own test, `paired_v2_receipt_keeps_exact_six_key_v1_verdict_and_survives_unpair` in `crates/docket-cli/tests/receipt.rs` at PR 352's merge bf6b262, shows that a v2 receipt produces the six-key `version: 1` verdict with `approved_at: "2026-12-17T14:32:00Z"`. The stand-in `docket pull show` returns that verdict. The matching pin is allowed. A wrong pin and a moved head are refused with `Wrong head pin`. This passed before and after, since nothing in `merge-approval.py` needed to change. It is a proof that the guard accepts v2 unchanged, not a red-to-green test.
- **The live answer is still accepted:** the installed docket's `docket guard paths --json`, read through the patched `read_inventory()`, gives `inventory accepted: True`, and every `MINIMUM` key is a subset.
- **Gates at HEAD 8bbdb40d23ae3856f95ea08654fb790ded651811**, run in order and recorded with `closeout.py gate dot-vu4` (`check_gate dot-vu4: ok`, `gates fix/dot-vu4-guard-fallback: ok`):
  1. `nice -n 19 task --concurrency 4 ci:hooks`: `Ran 196 tests ... OK`, none skipped
  2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`

Commits: 2a7b36b fix, 3af87ea test (v2 verdict), 8bbdb40 comment.
Captured: a89237c 8bbdb40

## Merge Danger

**Door:** two-way

**Blast Radius:** guards

A bigger `MINIMUM` also raises the bar for the live answer. If a docket build doesn't report `signed-approval`, `docket/questions` or `docket/steps`, its answer is rejected. Every docket command is then refused with "run task docket:install" until docket is upgraded. The installed docket on this machine passes. I haven't checked the macOS machine.

## Review notes

**Standards**
- Fixed (Minor): the `MINIMUM` comment said "predating the query", which stopped being true once the list included newer entries. It now reads "Built-in protections, used when the query fails."
- Nothing else found. Granular conventional commits, and the fixtures follow the existing style.

**Spec**
- All decisions are done as written. `checkout` and `owner_commands` are unchanged. AGENTS.md is unchanged because no sentence there lists the fallback entries.
- Outside the brief's allowed file list: `test_block_file_write.py` lines 50–52. Like `test_fallback_shell_writes`, it asserted that a fallback write into `pulls` passes, which is exactly the gap this ticket closes. Both now use `future`, an entry only the live stub reports, so they still prove that an unlisted entry passes. The gates can't pass without this edit.
- I also updated the shared `stub_paths` live answer to add `docket/questions`, `docket/steps` and `signed-approval`, matching docket 0.1.0. Without that, the stub falls below the new `MINIMUM` and many unrelated tests drop into the fallback.
- Seam 2 can't fail before the change because there was no change to make. See Evidence.

**Risk** (shared config: the guard list)
- The live-answer subset check is covered under Merge Danger. It's safe on this machine because the installed docket's answer is accepted, as run above. I haven't checked macOS.
- `signed-approval` takes the generic data refusal ("ask the owner through a docket question"), not the approval-specific one. That matches what the live list already does.

**Unverified / housekeeping**
- macOS docket version (see above).
- `.pi/jev-lens.log` (pi harness log) was untracked before the build and is left as is. Gates leave no other stray files.
- No child sessions or terminals were started, so there's nothing to kill.
