## Summary

The docket-records guard now treats a word as a remover or writer only when it's the command being run. Searches at a repo root like `grep -r unlink .`, `grep -r trash .` and `rg -n shred .` pass again. Since dot-dce they had been refused as if they deleted the repo. Real removals and writes are still refused, including through wrappers.

```text
heads(words)                  # one simple command; check() already splits at ; & | ( ) newline
  skip NAME=value
  wrapper (sudo, doas, env, xargs, nice, timeout, command, exec, nohup, time)
    -> skip its options (table WRAPPERS), continue with the command it runs
  find -exec/-execdir/-ok/-okdir -> continue with that command
  data program (table OPERANDS: echo, grep, rg, cat, ls, …) -> stop; its arguments are data
  remover or writer -> a head
  anything unknown (or an unknown wrapper option, rg --pre, fd -x, ssh, watch, parallel)
    -> every later word may be a command          # fail closed, as before
removals() and destinations() look only at heads; the redirect scan still covers every word
```

It also closes two gaps:
- `find . -exec rm -rf {} +` at a repo root passed the docket-records guard. Only `-delete` used to make `find`'s start points targets.
- `find . -execdir /usr/bin/rm -rf {} \;` passed both guards. `-execdir`, `-ok` and `-okdir` weren't counted.

Tickets: dot-djo

## Evidence

Nothing to try by hand. The interesting cases would delete records, so the tests run in a scratch home and Git repos.

- **Before:** the docket-records guard refused all of these at a configured repo root:
  - `grep -r unlink .`, `rg -n rm .`, `echo rm .`, `printf '%s' rm .`, `command -v rm .`, `rg -n shred .`
  - `echo mv .git /tmp/x`, `grep -rn rmdir .git/docket`, `echo touch .git/docket/go/x`

  **After:** all pass that guard.
  - At the full hook, `grep -r unlink .`, `grep -r trash .`, `rg -n shred .` and `echo mv .git /tmp/x` pass.
  - `rg -n rm .` and `echo rm .` are still refused, but only by the shell guard's deliberate bare-`rm` rule: quote the word, as AGENTS.md says.
- Still refused, by the docket-records guard alone and at the full hook:
  - the 13 briefed forms, including `sudo`/`env`/`nice`/`timeout`/`command` before `rm -rf .`, `xargs rm`, `find -delete`, `find -exec rm`, `bash -c`, `(rm -rf .)` and `trash .`;
  - combined wrappers: `sudo -u root -E env -i nice timeout -s KILL 5 rm -rf .`;
  - unknown wrappers and options: `mywrap rm -rf .`, `sudo --unknown echo rm -rf .`, `timeout --what 5 echo rm -rf .`;
  - commands inside other commands: `echo $(rm -rf .)`, `rg --pre rm .`, `fd -x rm -rf . .`;
  - moving the Git folder: `mv .git /tmp/x`, `sudo mv .git /tmp/x`;
  - writes through wrappers: `sudo touch .git/docket/go/x`, `env X=1 tee questions/q.md`, `xargs touch .git/docket/go/x`.
- All 52 existing `test_docket_owner` cases pass unchanged, plus 2 new tests. `test_dangerous_shell` is unchanged.
- Gates at `eb69a1c`: `task ci:hooks` (233 tests and the house-guard test) and `task ci:run` pass.

Known false positive, unchanged from before: shell keywords (`do`, `then`, `{`) count as unknown programs. So `for f in x; do echo rm .; done` still checks the words after `do`.

## Merge Danger

**Door:** two-way. Revert the commit.

**Blast Radius:** every Claude Code and Pi shell command the docket-records guard checks.
- It loosens: data programs' arguments no longer count as targets.
- It tightens: `find -exec`/`-execdir`/`-ok` removers now count.

The likeliest surprise is a newly refused `find . -name x -exec /usr/bin/rm {} +` at a repo root.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
