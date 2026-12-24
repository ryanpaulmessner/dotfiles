## Summary

```text
install / sync → docket:declare-guard (Linux and macOS)
  docket contract --json, or the contract in DOCKET_DIR for older Docket
  unknown key or unsupported version → fail without writing
  supported v1 → atomically write ~/.config/docket/consumer-contract/guard-hook.json
Linux docket:install → Docket's checked scripts/install.py under mise
macOS docket:install → Docket's scripts/mac/install.sh
```

## Evidence

- **Before:** `docket contract --json` returned `unknown command 'contract'`. Docket's installer refused with both `dispatch launcher declares no version` and `guard hook declares no version`.
- **After:** `task docket:declare-guard` wrote `{"version":1}` at the fixed HOME path. `task doctor` showed the following lines with the declaration moved aside, then restored:

```text
Docket: Missing or mismatched Docket guard hook declaration at ~/.config/docket/consumer-contract/guard-hook.json (expected v1; run task docket:declare-guard)
  ✅ Docket guard hook declares consumer contract v1
```

Doctor's failure count dropped from three to two (overall Task exit 201 in both runs). The remaining failures were **Claude Code hooks** and **Herdr app, Ghostty and tmux config links** because the live symlinks point at the main checkout, not the build worktree. No links were changed.

Linux installer output in full:

```text
Before: docket 0.1.0
Docket install refused:
dispatch launcher declares no version; Docket needs consumer contract version 1. Update it to support the pickup values and JSON fields used by dispatch, then have its installer write {"version":1} to ~/.config/docket/consumer-contract/launcher.json.
task: Failed to run task "docket:install": exit status 1
After: docket 0.1.0
Install task exit: 201
```

The installer did not list the guard hook as behind. **Finishing the install without an override is still waiting on skills' launcher declaration.** No override was passed and the installed binary was not replaced.

- `python3 -B -m unittest discover -s agents/claude-hooks -p test_docket_contract.py -v`: 8 passed. Red first: the pure check omitted `projects_extra`; the writer did not raise on that key; a valid v1 contract did not create a file. All three failed on their assertions before the implementation passed them.
- Final gate receipt: `builds/dot-1d0/gates.json`. Passing HEAD: `e38e0a6551f80ae3be682faf8207a9bab5485dc4` (base `d80263d65afeca270637a3cac3272db9691cf92e`). Both gates exited 0, in this order: `task --concurrency 4 ci:run`, `task --concurrency 4 ci:hooks`. Node and the skills house-guard suite were present; commit-time CI also printed the Node suite's `all ok`.

```sh
(cd ~/dev/dotfiles && GOMAXPROCS=4 nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-1d0 --gate 'task --concurrency 4 ci:run' --gate 'task --concurrency 4 ci:hooks')
```

```text
check_gate dot-1d0: ok
gates chore/dot-1d0-docket-contract: ok
```

No browser or preview: this change is in the install and health-check tasks.

## Merge Danger

**Door:** two-way. No migration or owner-record writes.

**Blast Radius:** installation. A missing contract or an unknown guard key stops install/sync at declaration. A missing launcher declaration stops Docket's installer before it replaces the binary.

## Review notes

- **Standards:** No open findings. The declaration and live inventory share the same key set; the existing legacy inventory handling and guard refusal policy stay in place. Doctor checks regular files before reading the declaration.
- **Spec:** No open code findings. Linux declaration, installer routing and doctor diagnostics ran on Omarchy. Did not run whole install/sync, relink the worktree, or exercise the macOS installer on Linux. Full Docket install awaits skills' launcher declaration; an overall green doctor requires the linked main checkout.
- **Risk:** No open code findings. The writer validates before replacing the single guard declaration. Temporary-HOME tests proved rejection without a write, v1 output at the fixed HOME path even with XDG set, and doctor refusal of wrong, boolean and duplicate versions. The live installer independently accepted the guard declaration and refused the missing launcher.
- Exited Herdr terminals: installer `t6gc`, final gates `t6gd`. Doctor's stock Herdr probe created and removed `t6g3` and `t6g7`. No test agents started.
