## Summary

The guard hook declares docket consumer contract v1, and on Linux `task docket:install` now goes through docket's checked installer.

```diff
 task install / task sync
+  docket:declare-guard  (both platforms)
+    contract from `docket contract --json`, or DOCKET_DIR's consumer_contract.json on older docket
+    no docket and no checkout          -> skip, write nothing
+    unknown guard_paths_keys / not v1  -> fail, write nothing
+    otherwise                          -> write ~/.config/docket/consumer-contract/guard-hook.json {"version":1}
   docket:install  (Omarchy)
-    mise exec -- cargo install --path crates/docket-cli --locked
+    mise exec -- python3 scripts/install.py      (macOS: scripts/mac/install.sh)
   claude:hooks
 task doctor
+  guard hook declaration is v1  (skipped when docket is not on PATH)
```

`docket-owner.py` now names every `guard paths` key it understands in one set (`GUARD_PATHS_KEYS`). That set is used both for the contract check and for reading the live inventory.

Tickets: dot-1d0

## Try it

```sh
task docket:declare-guard
cat ~/.config/docket/consumer-contract/guard-hook.json   # {"version":1}
task doctor                                              # "✅ Docket guard hook declares consumer contract v1"
```

## Evidence

- **Before:** docket's installer refused with both "dispatch launcher declares no version" and "guard hook declares no version".
- **After:** `task docket:declare-guard` wrote `{"version":1}`. Then `task docket:install` ran `scripts/install.py`, which named only the launcher as behind and exited 201 without replacing the binary (docket 0.1.0 before and after).
- `task doctor` with the declaration moved aside printed "Missing or mismatched Docket guard hook declaration … run task docket:declare-guard". After it was restored, the check printed "✅ … v1".
- `test_docket_contract.py`: 11 tests OK. They cover an unknown key (`projects_extra`) writing nothing, an unsupported version, a missing checkout contract file, the no-docket skip for both commands, and doctor failing on a missing or mismatched declaration with docket installed. Each case was added red first.
- Gates at 0b37f3a: `task --concurrency 4 ci:run` and `task --concurrency 4 ci:hooks`, both exit 0. `task dot:leaks`: no leaks found.
- Not verified: the macOS installer route (Linux only here), and a full `task install` or `task sync`.

## Merge Danger

**Door:** two-way. Reverting restores the raw `cargo install`. The declaration file is a single small file under `~/.config/docket/consumer-contract/`.

**Blast Radius:** installation. Until skills writes its `launcher.json` declaration, `task docket:install` exits nonzero on Omarchy. That stops `task install` and `task sync` at that step, before `claude:hooks`. This is docket's rollout order (skills declares the launcher). Nothing gets replaced, but sync won't finish until skills ships its step. No guard policy changes. `agents/claude-hooks.json` is unchanged, so no restart is needed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
