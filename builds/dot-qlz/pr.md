## Summary

The owner guard treats `trash` and `trash-put` like `rm`. Trashing a docket record, a record store or a folder that holds one is refused. These dotfiles alias `rm` to `trash`, so this was the likeliest way around dot-dce's folder rule. Pi's guard already refused it.

```diff
-WRITERS  = {... shred chmod chown git find apply_patch}
+WRITERS  = {... shred chmod chown git find apply_patch trash trash-put}
-REMOVERS = {'rm', 'rmdir', 'unlink', 'shred'}
+REMOVERS = {'rm', 'rmdir', 'unlink', 'shred', 'trash', 'trash-put'}
```

Tickets: dot-qlz

## Evidence

Nothing to try by hand, because a real run would trash your records. The tests use a scratch home and Git repos.

- **Before:** all four refusal cases ran with exit 0: `trash <data root>`, `trash <data root>/records/x`, `trash-put <repo>/.git/docket` and `trash -- <data root>`.
  **After:** all four are refused. `trash /tmp/x` and `trash-put /tmp/x` still pass. `test_docket_owner` passes 53/53.
- Gates at `c7842b1`: `task ci:hooks` (232 tests, including the house-guard test) and `task ci:run` pass.

Known over-block: the guard treats any bare `trash` word as the command, so `grep -r trash .` at a repo root is refused, as `rg -n rm .` already is since dot-dce. dot-djo fixes this for all removers by only reading command position. `gio trash` isn't covered.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** small. It only adds refusals for `trash` and `trash-put`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
