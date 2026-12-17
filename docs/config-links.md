# Migrate terminal configs on Omarchy

Keep Herdr open. From the updated main dotfiles checkout, run **`task dot:migrate-links`**.

You’ll see which links will change, where the backups are, then “Herdr, Ghostty and tmux files verified.”
A second run says “Everything matches; nothing to do.” If it stops, share the message before retrying.

In the same Herdr window:

1. Press **Ctrl+S** and check that the **LEADER** bar appears.
2. Change one setting, check that it takes effect, then restore it.

Backups are in the printed `~/.config/config-links.*` directory. It holds the old links, snapshots of
converted Ghostty and tmux directories, and any replaced files under their tool names.

The migration also checks the checkout for untracked files (including ignored files) in Ghostty, tmux
and the `copy` and `leader` mods. It prints each file or plugin checkout it moves to `leftovers/` in
that same backup folder. It only moves originals with identical copies in the real directories.
If a copy is missing or differs, the migration stops and leaves that original in place. Run the same
command if you migrated before this cleanup was added.
