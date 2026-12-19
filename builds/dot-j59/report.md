# dot-j59 report: docket/jev in the guard's built-in list

Branch: `fix/dot-j59-jev-record` (worktree `~/dev/dotfiles-jev-record`)
Base: `32d4c3c`. HEAD: `a3ed1e6`. No user-facing change, so no `## Try it` block.

## Summary

- `MINIMUM['git_common']` in `agents/claude-hooks/docket-owner.py` now includes `docket/jev`. Nothing else changed in the guard.
- Writes under `.git/docket/jev` are refused when the live `docket guard paths` answer omits it, on fallback, and from a linked worktree.
- Commits:
  - `3b7d874` test(dot-j59): docket/jev built-in protection regression test
  - `a3ed1e6` fix(dot-j59): protect docket/jev records in built-in guard list

## Evidence

Seam 1 (red first). The new test `test_jev_record_is_built_in` was run before the fix and failed 3 of 3 refusals:
`touch .git/docket/jev` returned 0 on the answer omitting `docket/jev`, on fallback, and from the linked worktree.
After the one-line fix, the full file (`python3 -m unittest agents/claude-hooks/test_docket_owner.py`) gives 55 tests, OK.

Seam 2: live `docket guard paths --json` against MINIMUM (not fixed here):

| Key | Result |
| --- | --- |
| `git_common` | Live now has `docket/jev`, and every MINIMUM entry. Matches after the fix. |
| `checkout` | Equal (`questions`, `steps`). |
| `data` | MINIMUM has `records`, which the live answer omits. MINIMUM is a superset, so this is harmless. |
| `owner_flags` | Equal (`--owner`, `--ryan`). |
| `owner_commands` | Live has 12 commands MINIMUM lacks: `check`, `go`, `park`, `pull unpair`, `question answer`, `question reopen`, `remote act`, `repo add`, `step cannot-do`, `step done`, `triage`, `unpark`. MINIMUM does not gate them on fallback. |
| `owner_ui_send` | Equal (`answer`, `go`, `ungo`). |

The `owner_commands` gap is the one real difference. It is not fixed here because the brief limits scope to `docket/jev`. It needs a ticket.

## Review notes

- **Standards:** The new MINIMUM line is 121 characters. The file already has lines of 123 to 125, so this is a nit. Left as is.
- **Spec:** Matches the goal and "decisions already made": MINIMUM `git_common` gains `'docket/jev'`, and nothing else in the guard changed.
- **Risk:** The change is additive, and only a fallback or a live answer without `docket/jev` can newly refuse writes. No persistence, wire format, public API, concurrency or shared-config change.
- **Open:** the `owner_commands` gap in seam 2 (above). The 121-character line (nit).

## Gates

Run from `~/dev/dotfiles-jev-record` at HEAD `a3ed1e6`:

1. `nice -n 19 task --concurrency 4 ci:hooks` → exit 0. Hook tests: 234 OK.
2. `nice -n 19 task --concurrency 4 ci:run` → `✅ All CI checks passed`.

`git status --short` is clean after the final commit. The commit hooks also ran `ci:run` on each commit, with the same result.

Closeout recording (`closeout.py gate dot-j59`), run from `~/dev/dotfiles`:
the first attempt was refused with "main checkout lock busy". The second attempt succeeded:
`check_gate dot-j59: ok`, `gates fix/dot-j59-jev-record: ok`.

## Remaining work

- Ticket for the `owner_commands` difference in seam 2 (coordinator to file; I did not create tickets).
- Optional: wrap the 121-character line in `docket-owner.py`.

## Ops notes

- The first commit attempt timed out in my shell (commit hooks run the full CI, about 60 seconds). The commit had already landed. The second commit ran alone and passed.
- No test sessions, child agents, or terminals were started. Nothing was killed. No pushes, PRs or merges.
