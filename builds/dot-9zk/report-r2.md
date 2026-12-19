# dot-9zk report, round 2: fragment moved out of config/

Status: complete. Not user-facing (Design: None), so no Try it block. Supersedes `report.md` where it says the fragment is `config/pi/settings.json`.

## Summary

- Review finding fixed (Important): `config/pi/settings.json` sat in the folder that `task dot:symlink` links one folder at a time to `~/.config/<name>`. It is now `agents/pi/settings.json`.
- `agents/` is not touched by the `config/*` loop. Its only links are explicit lines (`agents/dev-root/AGENTS.md` and `agents/claude-hooks`), so nothing links the fragment.
- `scripts/pi-settings.py` (`FRAGMENT`), `scripts/test_pi_settings.py`, and the AGENTS.md and README lines point at the new path.
- The no-rewrite seam (3) now also asserts the inode is unchanged. An atomic replace would change it even when mtime is restored.
- Still accepted from round 1: the read-then-replace race (install, sync or manual runs only), and no untracked local override file.

## Commit

- `9f770ee` fix(dot-9zk): move Pi settings fragment out of config/
  - rename `config/pi/settings.json` → `agents/pi/settings.json`
  - path edits in the script, the tests and the docs
  - inode assertion
- Prior commits: `6b554d1` (tests and fragment), `9305d2e` (feat). The branch is `feat/dot-9zk-pi-settings`, not pushed.

## Evidence

1. **No new link from the fragment's folder.** `task dot:plan` (read-only) on the branch, rc 0. Its output lists the same entries as before (`herdr-app/*`, `ghostty/house.conf`, `ghostty/config` copy, `tmux/dotfiles.conf`, `tmux/tmux.conf` copy) and no `pi` or `agents` entry. Before the move, `config/pi` would have appeared as a `pi` link.
2. **Seam 3 mutation.** I backed up `scripts/pi-settings.py`, changed `if changed:` to `if True:` (always save), and ran the tests.
   - `test_matching_values_do_not_rewrite_the_file` failed (`FAILED (failures=1)`). The bytes assertion failed first, so the new inode assertion was not reached in this run.
   - The script was restored from the backup and `cmp` showed it identical. The suite then ran 9 tests OK.
3. **Dry run against a copy of today's live file** (temp HOME, the live file only read): `Pi settings: current`, `--check` rc 0, no key changed. The live file's mtime (`2026-12-17 14:20:15 -0500`, mode 600) is unchanged. `task pi:settings` was not run against the real HOME.
4. **Gates at HEAD `9f770ee`:**
   - `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`, rc 0.
   - `nice -n 19 task --concurrency 4 ci:fmt:check` → `dprint check`, rc 0.
5. **Closeout gate record:** `closeout.py gate dot-9zk` → `check_gate dot-9zk: ok`, `gates feat/dot-9zk-pi-settings: ok`. Gates recorded: `nice -n 19 task --concurrency 4 ci:run`, `nice -n 19 task --concurrency 4 ci:fmt:check`.
6. **Stray files:** `git status --short` shows only `?? .pi/`. That directory predates this build (Pi's jev-eye log) and is not committed.

## Review notes (round 2 diff)

- **Standards:** no open findings. The path change is the only code change besides the inode assertion.
- **Spec:** all five seams are still covered. Seam 3 now also asserts the inode.
- **Risk:**
  - Shared config: the fragment is no longer in a linked folder. `dot:plan` confirms no new link.
  - Persistence: unchanged from round 1.
  - Concurrency: the read-then-replace race with Pi's own writes is still open and accepted, as the brief says.

## Remaining work

None for this round. The accepted read-then-replace race stays.

No child sessions were started, so there are no `hc kill` addresses to list.
