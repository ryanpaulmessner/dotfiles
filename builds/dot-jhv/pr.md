## Summary

```diff
+.factory/imports/house.yaml   # dotfiles' differences from the shared skills factory, read by dispatch
+  build:     gates = task ci:run, plus task ci:hooks when agents/claude-hooks changes
+  build:     files are live; zsh and git checks; secrets in .local files
+  review:    public repo: task dot:leaks before publishing
+  integrate: claude:hooks, doctor and a Claude Code restart only when agents/claude-hooks.json changes
```

Tickets: dot-jhv

skills PR 209 (sk-xr6.5) lets each repo carry this file. Dispatch then puts the notes into every build's brief, and refuses to launch while the file is invalid. This adopts the skills coordinator's draft with two corrections:
- **Format check:** `ci:run` already runs `fmt:check`, so it isn't listed as a separate gate.
- **Integrate note:** hook script edits are live at merge through the `~/.claude/hooks` link, so the reinstall and restart are only for registration changes.

## Evidence

- `python3 ~/dev/utils/skills/skills/dispatch/scripts/repo_factory.py --require .` passes and prints the four notes.
- A copy with `stage: nonsense` is refused: `stage 'nonsense' is not a shared factory stage` (exit 1). So the checker does catch a broken file before it blocks launches.
- The commit hook's `task ci:run` passed at fd9eab2, after `dprint fmt` switched the notes to single quotes.

There is no Try it section: the change shows up only in the next dotfiles build's brief.

## Merge Danger

**Door:** two-way

**Blast Radius:** dotfiles launches

An invalid file would block every dotfiles build launch. The checker passes at this head, and deleting the file restores the old behaviour.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
