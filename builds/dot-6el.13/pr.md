## Summary

The five documentation fixes the owner picked from the docs research.

```diff
 docs/post_install.md     # no Powerlevel10k wizard: open a new terminal, run task doctor
 README.md                # sync really does run the package tasks and relink; macOS wiring stated (Ghostty, asdf)
 installer/README.md      # two platforms, macOS prerequisites
-.agents/skills/beads/    # Beads skill and its metadata
 .codex/hooks.json        # four Beads hook entries removed; file stays valid ({"hooks": {}})
 docs/sessions/
   kept: the retro, installer history, the June migration
+  archive/                # the other 31 session notes, moved with git mv; links repaired
 docs/README.md           # short history index plus one link to the archive
 docket.toml
+  [docs] allow += "docs/sessions/archive/*.md"
```

**Call-out:** the `docket.toml` line is the one change outside docs. `docket check` refuses newly added documents outside its layout, and a move counts as an add; the coordinator authorized exactly this glob so the archive the owner picked could land. It also allows future notes at that path.

## Try it

In `~/dev/dotfiles-docsfix`: open `docs/post_install.md`, then follow `docs/README.md` to the three kept sessions and the archive. `git show --summary 60ae441` lists the 31 renames.

## Evidence

- **Before:** the installer printed a Powerlevel10k guide though the shell uses Starship; README said sync skips packages.
  **After:** both match what the tasks do.
- Rendered relative-link check over README, AGENTS.md, installer/README.md, KEYBINDINGS.md and docs/: 44 files, 32 links, 0 broken.
- `python3 -m json.tool .codex/hooks.json` parses. `task dot:leaks`: no leaks. `task ci:run`: `✅ All CI checks passed` on the branch with master merged in.
- **Not verified:** the macOS statements (no Mac).

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

Codex sessions in this repo stop calling the retired Beads hooks.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
