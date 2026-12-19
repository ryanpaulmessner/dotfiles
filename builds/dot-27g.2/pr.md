## Summary

Agents can't change which of your projects are personal or prototyping. The docket-records guard now refuses shell and Edit/Write changes to docket's `projects.toml`, `projects.local.toml` and their `docket` config folder, as it does `config.toml`. Reading them still works. Docket's typed merge verdicts (docket-bzn) depend on this, because those files decide which pull requests merge without your Approve.

```text
facts()
  config = <XDG_CONFIG_HOME or ~/.config>/docket/config.toml
+ projects, projects_local = docket guard paths keys if listed (must equal the expected paths),
+                            else config's folder / projects.toml, projects.local.toml
writes(), file_write()       # shell writers, removers, Edit/Write
+ refuse a target that is either file or the docket config folder (lexical or symlink-resolved)
+ a removal also refuses any folder that contains them
mentions_record()            # scripts and interpreters
+ a path naming them counts as a record reference
```

AGENTS.md's list of protected locations gains the two files.

Tickets: dot-27g.2

## Evidence

Nothing safe to try by hand: the cases change your live docket settings.

- **Before:**
  - A redirect into `projects.toml` exited 0, and so did the Edit tool on it.
  - A `guard paths` answer with the new `projects` keys was rejected (exit 5).

  **After:**
  - Both writes are refused, for both files, under `~/.config` and under an `XDG_CONFIG_HOME` override.
  - The new keys are accepted when they match the expected paths, and refused when they don't.
- Covered refusals:
  - redirects and `tee`;
  - `cp`, `mv`, `install` and `ln` onto the files;
  - `mv`, `rm` and `trash` of the files or their folder;
  - the real `block-file-write.py` entry point.
- Still allowed: `cat` and `rg` of the files, and a `projects.toml` in a checkout or in an inactive config folder.
- `config.toml`'s existing tests pass unchanged.
- Gates at `0544f05`: `task ci:hooks` and `task ci:run` pass.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** every Claude Code and pi shell command and file edit.
- It only adds refusals.
- The likeliest surprise is a refused write into `~/.config/docket/`. That's intended: only you change those settings.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
