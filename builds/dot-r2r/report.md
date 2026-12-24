## Summary

```text
Claude Code or pi → shared shell hook
  instruction note/body or instruct.py write → owner chat or this repo’s unscoped coordinator
  ordinary note or quoted message             → existing rules
```

The brief listed `agents/claude-hooks/block-dangerous-shell.sh` as off-limits. The coordinator approved changing only its candidate filter after the real-hook regression test showed that plain instruction notes never reached the role check. No other lines in that file changed.

## Evidence

- **Before:** Each of the three write-path tests failed with `0 != 2`: direct `docket note`, `docket update --body`, and `instruct.py outcome` all passed the hook from a build.
- **After:** `PYTHONPATH=agents/claude-hooks nice -n 19 python3 -B -m unittest -v test_roles` passed all 39 tests, including the seven required cases. `docket check` in the main checkout returned `valid: true`.
- **Pi:** `pi/house-guard/test.ts` ran against this checkout during commit CI and printed `ok   coordinator-only refusal passed through unchanged`, `ok   block bash docket close demo-1 --reason done coordinator outside checkout`, and `all ok`. That suite checks the shared-hook wiring, not the new instruction cases by name. A separate replay ran the 11 instruction/ordinary-note tests through the real pi extension’s registered `tool_call` handler with `HOUSE_GUARD_HOOKS_DIR` set to this checkout; all 11 passed at the final HEAD. No skills changes were needed.
- **Recorded gates:** `task --concurrency 4 ci:run`, then `task --concurrency 4 ci:hooks`, both exit 0 at `63b6255fdf6651eb13f9e68aa54173f231585506` (`gates.json`). Herdr terminal `t6tj` exited 0 and printed `check_gate dot-r2r: ok` and `gates fix/dot-r2r-instruction-guard: ok`. The gate wrapper reports success without printing the successful subprocess logs. No interactive test sessions were started.
- No preview: this is a shell-hook change checked using inert command text and stubbed Herdr identity; no real ticket was written.

## Merge Danger

**Door:** two-way. Revert the hook change to restore the prior policy; no record or schema migration.

**Blast Radius:** Guarded shells. A false refusal could interrupt owner or coordinator instruction handling. The allow cases and ordinary-note tests passed through both harnesses. This is not an authorization boundary for arbitrary programs or unguarded docket calls.

## Review notes

- **Standards — Ready.** Reviewed against `9777c83e12b7633e20a90467b6f7365c04f0be24`. Inert public-seam tests, existing identity snapshot reused, no changes to hook registration. The candidate filter and classifier remain separate: the filter selects commands to parse; parsed words determine whether they write instructions.
- **Spec — Ready.** Exact refusal and retry text, both eligible roles, build and other ineligible roles, wrong/scoped checkout, configured outside-Herdr fallback, ordinary notes and lookalikes were checked. The approved filter change is the only scope exception. Docket, Foreman and skills were not changed.
- **Risk — Ready.** Proof level 4: both real guard entry points accepted ordinary notes and authorized instruction writers, while refusing the same ineligible writers in disposable fixtures. Live Herdr sessions and deployment were not exercised. Arbitrary programs and computed note text are outside this literal-shell check.
