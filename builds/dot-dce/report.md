# dot-dce report: guard folders that hold docket's records

Status: complete. Branch `fix/dot-dce-record-folder-moves`, passing HEAD `f706f24c4e55f6a52a8d90a75b7eae5afd8d8d89`.

## What changed

`agents/claude-hooks/docket-owner.py`:

- `removals(words)`: the operands a command deletes or moves away. These are every argument of `rm`, `rmdir`, `unlink` and `shred`, the sources of `mv` (not its destination), and the start points of `find … -delete` (after `-H/-L/-P/-D x/-O`). It skips the rest of the command after a `git` word, so `git rm -r --cached .` and `git mv a .` stay allowed.
- `check_holder(path)`: for an existing folder, it refuses when the folder is the data root or contains it. It also refuses when the folder is, or contains, `<common>/docket/<entry>` for any configured repo (from the `guard paths` answer or MINIMUM). The repo list comes from the existing `configured()`. If the config can't be read, the repo around the target counts as configured. That repo comes from `common()` of the nearest existing folder.
- `writes()` runs `check_holder` on the lexical and resolved paths it already computes, but only for words returned by `removals`. No new query and no new shell parser.
- `copy_destination(args)`: I pulled cp's destination logic out of `destinations()` without changing it, so cp and mv share it. Exception: an empty `-t` now returns `None` rather than `''`. Neither value is yielded, so behaviour is the same.

`agents/claude-hooks/test_docket_owner.py`: four new tests, all run through the hook's command line inside the class's temporary HOME, XDG and Git sandbox:
- `test_record_folders` (seams 1 and 3)
- `test_record_folder_neighbours` (seam 2)
- `test_fallback_record_folders` (seam 4, `FAILURE=old` → MINIMUM)
- `test_record_folders_without_config`

## Evidence

- **Red first:** before the change, every seam-1 case in `test_record_folders` failed with `0 != 2`, from both the configured repo and the scratch repo. Seam 4 also failed for 8 of its 9 cases. `rmdir …/.git/docket` was already refused under the fallback, because the hook reads a path ending in `docket` as a docket call. That's why the fallback test only checks for the `BLOCKED: ` prefix.
- **After the change:** `test_docket_owner` ran 51 tests, all OK.
- **Gates at f706f24:**
  1. `nice -n 19 task --concurrency 4 ci:hooks` exited 0. It ran 230 tests, all OK, and the house-guard test printed `all ok` (it was not skipped).
  2. `nice -n 19 task --concurrency 4 ci:run` exited 0 with `✅ All CI checks passed`.
- **Gates recorded:** `(cd ~/dev/dotfiles && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate dot-dce --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run')` returned `check_gate dot-dce: ok` and `gates …: ok`.
- **`git status --short`:** only `?? .pi/` is left. It is the harness's `jev-lens.log` and was there before I started, so the gates didn't create it.

## Commits

- `0170151` fix(dot-dce): refuse removing or moving folders that hold docket records
- `f706f24` perf(dot-dce): check only existing folders for held records

## Decisions I made without an answer (please confirm)

My question to t2j8 was refused by the pi-jev-eye safety classifier: `Command blocked for safety: "hc send t2j8 "[dot-dce question] …"". Destructive actions require explicit user confirmation.` The message quoted `rm -rf` as prose. The refusal named no accepted form, so I didn't reword it to get past the classifier. I went ahead with the choices that follow the ticket's wording:

1. **Which operands.** The ancestor rule applies only to removal and move targets, as the ticket lists them ("a `mv` operand or a remover's target"). This matches Pi's `check-file.py` from sk-fs1. It does not apply to touch, mkdir, cp, chmod, git or `find -exec`, so `touch .`, `cp a <repo>` and `find . -exec grep` stay allowed. The mv destination is excluded, so `mv src/a.py .` at a repo root passes.
   - Side effect, intended and the same as Pi: `rm -rf .` and `find . -name x -delete` at a configured repo root are now refused.
2. **Unreadable config.** The repo around the target is protected, instead of refusing every folder removal. `rm -rf build` stays allowed on a machine without docket config. `mv .git /tmp/x` and `rmdir .git/docket` are refused in any repo in that state.
3. **Scratch repos.** With a readable config, moving or deleting a scratch repo's `.git` is allowed, the same as writing its stores today. A linked worktree's `.git` is a pointer file, so `mv .git /tmp/x` there is allowed. `mv <main>/.git /tmp/x` from a linked worktree is refused.

## block-file-write.py

The ancestor rule doesn't reach it. `file_write` is unchanged, and the Edit, Write and NotebookEdit tools write one file and can't remove or move a folder, so it has no matching gap.

## Review (Standards, Spec, Risk; in this session)

- **Standards:** the change stays in the two allowed files. `copy_destination` is shared by cp and mv instead of being copied. I kept a separate removal set rather than widening `destinations()`, so cp and touch behave as before. Fixed during review:
  - a `find -L/-H/-P/-D/-O` bypass (tests added)
  - a regression where `git rm -r --cached .` was refused (git now skipped)
- **Spec:** all of seams 1–4 are covered, plus the ticket's examples `mv /tmp/a /tmp/b` and `mv ~/.local/share/other /tmp/x`.
- **Risk:**
  - Fixed (Important): every `rm` or `mv` ran `configured()`, one git call per configured repo, which risked a GitTimeout refusal on plain file removals. `check_holder` now returns early unless the target is an existing folder. Paths at or inside a store keep their existing checks.
  - Open (Minor): removing or moving any folder still runs `configured()`, which is cached per hook run. If git is slow, a `rm -rf build` can now be refused with the git-timeout message. That message already tells the agent to retry.
  - Concurrency, persistence and wire formats: none touched.

## Open items / discovered work (for the coordinator to file)

- `trash` and `trash-put` are not in `WRITERS`, so `trash ~/.local/share/docket` passes the Claude guard. Pi refuses it. The dotfiles alias `rm` to `trash`.
- Globs and unset variables are not resolved, a gap that existed before this change: `rm -rf ~/.local/*` and `rm -rf "$D"` are not caught by the ancestor rule.
- The dot-slp merge (PR 125) touches the same file. The coordinator merges it at publish, and I saw no textual overlap: dot-slp changed MINIMUM `owner_commands`, and I didn't touch MINIMUM.

## Test sessions

None started. There are no terminals to stop.
