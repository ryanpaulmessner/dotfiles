## Summary

Pull request 56 switched zsh on Omarchy to Omarchy's stock Starship preset and discarded the house selection. The owner reported it as a broken prompt. This puts the house prompt back; the font and colour changes from 56 stay.

```diff
 zshrc
-  on Omarchy: unset the house STARSHIP_CONFIG, fall back to the stock preset
+  everywhere: use ~/.config/starship/starship.toml when it is readable   # the block as it was before 56
```

`zshrc` is now byte-identical to its state before that commit in this block (`git diff 4872002^ HEAD -- zshrc` is empty).

## Try it

`zshrc` is linked, so this is live on merge. Open a new shell: the segmented house prompt (directory, branch, status counts, clock on the right) is back. If you added the `STARSHIP_CONFIG` line to `~/.zshrc.local` as a stopgap, remove it.

## Evidence

- **Before** (scratch HOME, master): `STARSHIP_CONFIG=/usr/share/omarchy/config/starship.toml`, prompt `dotfiles-houseprompt fix/dot-yoq-restore-house-prompt ? ❯`.
  **After:** `STARSHIP_CONFIG` is the house file and the prompt shows the house segments (directory, branch, `!1 ?1`, `+3 -10`, time, then `❯` on its own line).
- The coordinator repeated the selection check under a separate scratch HOME: the house path is chosen.
- `zsh -ic 'echo ok'` clean in the build's scratch HOME; `task ci:run`: `✅ All CI checks passed`.
- **Not verified:** the owner's live shell (it changes on merge); macOS, where this is the same code as before 56.

## Merge Danger

**Door:** two-way

**Blast Radius:** terminal

Every new zsh on Omarchy shows the house prompt again.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
