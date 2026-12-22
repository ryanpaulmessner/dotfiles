# dot-27g.2 build report

## Changed

- `agents/claude-hooks/docket-owner.py` refuses shell and Edit/Write mutations of docket's `projects.toml`, `projects.local.toml` and their config folder. It checks literal and symlink-resolved destinations, honors `XDG_CONFIG_HOME`, and leaves reads and same-named files outside the active config home alone.
- The guard validates the optional `projects` and `projects_local` keys against the expected paths, as it does `config`. It derives missing keys from `config`'s directory and uses the same protection when the query fails. Existing `config.toml` rules and tests are unchanged.
- Added sandbox tests in `agents/claude-hooks/test_docket_owner.py` and updated the protection list in `AGENTS.md`.

## Evidence

Focused command: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s agents/claude-hooks -p test_docket_owner.py -k project_config -q`.

- Before the fix, the first redirect returned `0` instead of `1`, Edit returned `0` instead of `2`, and a valid response with the new keys returned `5` instead of `0`. Invalid responses correctly refused docket reads but left project file writes open in fallback mode. The read and unrelated-write test passed on the base.
- After the fix, all six focused tests passed (`Ran 6 tests ... OK`). These cover both filenames and both config homes, the shell rejection matrix, the real `block-file-write.py` entry point, aliases, both inventory schemas, missing keys, and invalid key values and paths. `docket check` in the main checkout returned `valid: true`. Five exact-term lookups found the updated reference in `AGENTS.md`.

## Review notes

### Standards

Ready. The diff uses the existing inventory validation and hook entry points, keeps the legacy config policy separate, and leaves the existing tests intact. No Critical or Important findings. No new stateful workflow.

### Spec

Ready. The requested mutations, permitted reads and writes outside the active config folder, and old/new path answers are covered. No Critical or Important findings. Live settings and docket changes were out of scope.

### Risk

Ready. The load-bearing fact is that the new protections resolve to the active docket config directory rather than matching bare filenames. The shell and file-tool tests show the same basenames remain writable in a checkout and in the inactive default config directory when XDG overrides it. The inventory tests exercise old, new and malformed answers. This is level 4 evidence against the actual hook entry points. No Critical or Important findings. The focused command above is the cheapest recheck.

## Final gates

Passing HEAD: `0544f056f40b0d104007b1b1f90898610335f8dd`. `git status --short` was empty. `git diff --check f0bdedb2c01246e7c573ee5f3427da62b812f5cc...HEAD` passed.

Recorded these commands, in order, via `closeout.py gate dot-27g.2` from the main checkout:

1. `nice -n 19 task --concurrency 4 ci:hooks`
2. `nice -n 19 task --concurrency 4 ci:run`

`closeout.py` printed `check_gate dot-27g.2: ok` and `gates fix/dot-27g.2-projects-guard: ok`. `builds/dot-27g.2/gates.json` pins both exit-zero results to the commit above. The commit hook also printed `All CI checks passed`. An earlier direct `ci:hooks` attempt reached the Python suite after the house-guard test printed `all ok`, but hit the shell tool's 200-second timeout; the recorded final run completed.

No implementation work remains. The new inventory keys were tested through sandbox responses, not the live docket binary. No live settings changed, no browser check was required, and no child terminals were started. Publication stays with the coordinator.
