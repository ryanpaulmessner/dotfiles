# Review: dot-d8g, round 2

Author and reviewer: coordinator (self-build, no independent review).

## Standards

One early return in `manage`, placed before the folder link refusal it relaxes. Tests use a scratch home only. No open findings.

## Spec

- Round 1 missed that a Mac can still have whole-folder Ghostty and tmux links. The link action refused them, so the doctor check could not pass.
- The ticket says to leave those links alone, so they are accepted instead of converted.
- `link` and `check` both succeed in a scratch copy of the Mac's real layout, and the resulting shortcuts match the live ones.

## Risk

- The exception applies only on macOS, only to `ghostty` and `tmux`, and only when the file is the same file as this checkout's. Folder links anywhere else are still refused and tested.
- Omarchy takes the same path as before. Its test was not run: it needs an Omarchy machine.
