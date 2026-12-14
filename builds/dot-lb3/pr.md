## Summary

```diff
- task rust:install asked asdf for the "latest" Rust, which stopped on the Mac with
- "no latest version found".
+ It installs a named version (1.100.1, which meets docket's minimum of 1.100), checks that the
+ compiler asdf selects really is that version, and only then sets it as the home default.
+ If the install or the check fails, the home default is left unchanged and the task says so.
```

Why "latest" failed: asdf works out "latest" from the plugin's version list before installing. The Rust
plugins build that list by parsing a GitHub tags response; when that response is rate-limited or shaped
differently, no numeric version survives and asdf reports exactly this error. Naming the version skips the
lookup. Which plugin revision the Mac has, and what GitHub returned there, were not seen.

## Try it

On the Mac, from a dotfiles checkout that contains this commit:

```sh
task rust:install && asdf current rust && rustc --version
```

Expect no "latest" lookup, `asdf current rust` showing 1.100.1 from the home `.tool-versions`, and
`rustc 1.100.1`. Note it sets the home default to 1.100.1 even if a newer Rust was the default.

## Evidence

**Before:** `asdf install rust latest` on the Mac: `error installing version: no latest version found`.
`asdf install rust 1.100.1` there worked.

**After:**

- `task --dry rust:install` shows no `latest` argument.
- The task's shell run with a fake asdf: existing plugin and absent plugin both finish and set 1.100.1;
  failed install, missing compiler and wrong compiler version each exit 1 without touching the default.
- `task ci:run`: all checks passed.

**Not verified:** nothing was run on macOS; this machine uses mise, not asdf. The explanation of the
failure comes from reading asdf's and the plugins' source, not from reproducing it.

## Merge Danger

**Door:** two-way.

**Blast Radius:** only `task rust:install`, which is run by hand; `task install` and `task sync` do not call
it, and Omarchy does not use it. The pinned version needs a bump in `taskfiles/rust.yml` when docket's
minimum rises.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
