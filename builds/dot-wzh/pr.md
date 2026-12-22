## Summary

Pi loads only the house-guard package. It starts with no "Extension issues" block and no warnings, and the Omarchy and superwhisper skills are hidden from every Pi session. `task pi:settings` (install and sync) applies this, and `task doctor` reports drift.

```diff
 agents/pi/settings.json   (task pi:settings owns each key outright)
   defaultModel, defaultProvider, theme, quietStartup, collapseChangelog
+  packages:     ["../../dev/utils/skills/pi/house-guard"]
+  defaultTools: ["read", "bash", "edit", "write", "grep", "find", "ls"]
+  skills:       ["!skills/omarchy*", "!skills/superwhisper"]
```

- Removed from what Pi loads: pi-subagents, pi-jev, pi-jev-eye, pi-jev-compaction, pi-jev-route and pi-jev-lens. These are your answers dot-q-843e8ee3a871f1c1 and dot-q-772477d732f9bd96, plus skills' cleanup request sk-52z.6.
- `grep`, `find` and `ls` come back through `defaultTools`, since lens used to supply them.
- The skills key follows your answer dot-q-b0f49bb6f5746b9c (A).
- Nothing is uninstalled. `task doctor` now notes npm packages in `~/.pi/agent/npm` that Pi no longer loads, so you can prune them.

Tickets: dot-wzh

## Try it

After merge, in your own terminal in `~/dev/dotfiles`:

1. Run `task pi:settings`. It should print `Pi settings: updated packages, defaultTools, skills`.
2. Run `task doctor`. Under "Pi settings" it should say `current`, with a note listing the seven unloaded npm packages.
3. Start `pi`. There should be no `[Extension issues]` block, no `Warning:` lines and no jev footer.

To prune the leftovers afterwards, run `npm uninstall` in `~/.pi/agent/npm` for the packages doctor lists.

## Evidence

Pi started against a scratch-home copy of the real setup (live `~/.pi` untouched), once the way your `pi` function starts it and once the way dispatch starts builds:

- **Before:** an `[Extension issues]` block for pi-subagents (typebox peerDependencies), and three `Warning:` lines (pi-jev-compaction, jev-lens, pi-subagents). The jev footer was also shown. There were 17 active tools, including subagent, recall and five jev_* tools.
  **After:** only the editor frame and the model line. Active tools: `read, bash, edit, write, grep, find, ls, web_fetch, web_search`.
- `--verbose`: house-guard loads. Skills went from 76 lines to 68: the 7 Omarchy skills and superwhisper are gone, and every `~/.agents/skills` skill still loads.
- `scripts/test_pi_settings.py`: 16 tests. The new ones failed first:
  - seven packages become house-guard only, with the search tools added;
  - an extra package or a missing tool is reported;
  - the npm note appears;
  - the Omarchy and superwhisper skills are excluded.

  Keys the fragment doesn't own (`extensions`, `enabledModels`, changelog state) are kept.
- Gate at `5d0a26e`: `task ci:run` passes.

## Merge Danger

**Door:** two-way. Revert, then run `task pi:settings`, or restore `~/.pi/agent/settings.json` from its backup.

**Blast Radius:** every Pi session after `task pi:settings`, interactive and builds:
- Subagents, recall and the jev tools are gone.
- Omarchy and superwhisper skills no longer appear in the prompt, though they can still be loaded by path.
- skills' end-state check, sk-52z.6, runs after merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
