## Summary

Merge upstream's 23 commits since 22 December: new guard rules for stopping builds and writing instruction notes, and Docket's checked installer.

```text
hc kill <build>
  no ticket label, scratch or issue chat -> allow
  report newer than the current brief    -> allow
  stop reason recorded in loop.md        -> allow
  otherwise                              -> refuse, and print the line to record

docket note or update with "[instruction ...", instruct.py new, outcome or stop
  owner chat or repo coordinator         -> allow
  builds and other sessions              -> refuse
```

```diff
 task install / task sync
   claude:hooks
   codex:hooks
   pi:settings
+  docket:declare-guard    # was part of claude:hooks
```

**Different from upstream**

- The guards are registered before the Docket declaration, so a declaration error cannot leave them out.
- The refusal for stopping a build prints the exact record to add. Upstream names a command that not every installed dispatch skill has.
- The fork's GitHub workflow stays. It runs only by hand.

`task docket:install` now runs Docket's own installer, including on macOS. `AGENTS.md` also gets a correction: when `shfmt` fails, the commit check refuses the command.

Tickets: dot-fdn

## Try it

Run `task docket:declare-guard` from the main checkout, then `task doctor`. Doctor shows one Docket guard hook check.

## Evidence

- **Before:** the guard lets a coordinator stop a build that has not reported, and lets a build write an instruction note.
- **After:** both are refused. A new test takes the line printed by the refusal, checks that a blank reason is still refused, fills it in and stops the build.
- **Docket declaration:** in a scratch home, declaring and checking both pass against the installed Docket and write `{"version":1}`.
- **Not verified:** nothing was run on Omarchy, and Docket's installer was not run.

## Merge Danger

**Door:** two-way

**Blast Radius:** agent tooling

The guards are live as soon as the main checkout updates. A coordinator must record a reason before stopping a stuck build.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
