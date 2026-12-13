# dot-ttt.33

Commit `01c7e992565d0a683e2f890c808edabbaa67dc15` on `feat/dot-ttt.33-postgres-role`. No push. Only pre-existing untracked `.pi/` remains.

On fresh Omarchy, once local Postgres is running, run `task install:postgres-role` from the dotfiles root in your own terminal. Standalone like `install:sudo-touch-id`: the Omarchy package list does not install Postgres, and optional privileged configuration is not part of sync. Documented in AGENTS.md.

Real local probe confirmed CREATEDB; real task and `task doctor` reported `✅ Postgres role <login> already exists; no changes` and doctor ended `✅ All critical checks passed!`. With a missing-role psql double, `task -s doctor` exited 0 with `⚠️ Postgres role missing. Run in your own terminal for sudo: task install:postgres-role`.

`bash scripts/test-postgres-role.sh` passed: nonterminal refusal, read-only doctor, simulated terminal creation and second-run no-op, exactly one sudo call (psql and sudo doubled). No real privileged operation. The probe depends on the local server reporting the English missing-role message; other connection failures warn without attempting creation.

Review against 5f20ebaa59dc2d959ee25144c15e50e65e576a1d:
- Standards: Ready. Omarchy guard, runtime identity, no tracked machine values. No findings.
- Spec: Ready. Owner-only creation, no-op and warning paths verified as above. Altering existing privileges and installing Postgres are out of scope.

`docket check` valid; both hooks passed. `task ci:run` tail:

```text
Ran 8 tests in 0.590s

OK
✅ All CI checks passed
```
