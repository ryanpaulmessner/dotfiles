## Summary

Test only: pins that, when `docket guard paths` fails, the guard refuses docket's 12 newer owner commands. The ticket assumed the guard's built-in list had to name them. It doesn't, because on that fallback every `docket` command run at command head is already refused:

```text
invocation(docket …)
  inventory() is None            # guard paths failed
    -> QueryFailure (exit 5, "task docket:install")
MINIMUM['owner_commands']        # only read_pipe() reads it, and read_pipe() is off on fallback
```

The guard code and MINIMUM are unchanged.

Tickets: dot-jk5

## Evidence

Nothing to try by hand: the case needs docket's answer to fail.

- `test_fallback_refuses_newer_owner_commands` covers 25 forms, with and without `--owner`: check, go, park, pull unpair, question answer, question reopen, remote act, repo add, step cannot-do, step done, triage and unpark. Each is refused with `task docket:install`.
- It passes on the unchanged guard, as a pinning test should. A probe before the test gave the same result for all forms, including `docket check | python3 …`.
- Gates at `5d18845`: `task ci:hooks` (239 tests) and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** none at runtime; one more test in `ci:hooks`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
