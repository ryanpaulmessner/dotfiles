## Summary

```diff
- The agent guards assumed python3 is Python 3.14. On a machine with an older python3 they crashed,
- and because guards refuse when they crash, every agent edit there was refused with no explanation.
+ The guards keep requiring Python 3.14 (owner's choice: upgrade Python on the target machines).
+ A small launcher, hook-python.sh, picks python3.14 first, then python3, so an older system python3
+ on a Mac cannot shadow the right one.
+ macOS: the Brewfile installs python@3.14.
+ No suitable Python: edit and shell guards still refuse, now with one line:
+ "Guards need Python 3.14 or newer; run task install, then task doctor."
+ The two Stop hooks print the same line but do not block the turn from ending.
+ task claude:hooks refuses to register and task doctor reports a failed check in that case.
```

Three registered hook commands change (file-write guard and both Stop hooks now go through the launcher).
`task claude:hooks` replaces the old strings; the coordinator reruns it after merge. Sessions already open
keep working on the old commands until restarted.

## Try it

On this Omarchy machine nothing changes that you can see. On the Mac, from the dotfiles checkout once it has
this commit, in your own terminal:

```
task install
agents/claude-hooks/hook-python.sh -V
task claude:hooks
task doctor
```

Expect `Python 3.14.x`, then `Claude hooks: current` on a repeat registration and in the doctor's Claude
section. Restart Claude Code; an ordinary agent edit should work.

## Evidence

**Before:** `os.path.ALLOW_MISSING` in the file-write guard exists only in Python 3.14; with an older
interpreter every Edit and Write was refused by a crash.

**After:**

- `python3 -B -m unittest discover -s agents/claude-hooks`: 116 tests, OK. Registrar tests: 14, OK, including
  replacing the three old command strings without touching a lookalike entry. `task ci:run` passed.
- Coordinator ran the launcher here: it resolves `python3.14` and reports Python 3.14.10. With only a stand-in
  `python3` that reports 3.9.6 on the path it prints the one line and exits 2 for a guard, 1 with `--stop`.
- Review round: the first version made the Stop hooks exit 2 without Python, which would have blocked every
  turn end on such a machine; fixed and tested before publishing.

**Not verified:** nothing was run on macOS or with a real old Python (a stand-in script only). Homebrew's
bin folder must be on the path for the launcher to find `python3.14`. pi's guard was not checked.

## Merge Danger

**Door:** two-way. Reverting and rerunning `task claude:hooks` restores the old commands.

**Blast Radius:** every agent shell command, edit and turn end on this machine goes through the launcher after
re-registration; both shell guards use it immediately on merge. A fault in the launcher would refuse every
agent shell command until fixed from a human terminal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
