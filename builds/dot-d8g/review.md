# Review: dot-d8g

Author and reviewer: coordinator (self-build, no independent review).

## Standards

Follows the `ghostty/mac.conf` precedent and reuses `manage` with an explicit source. Tests use a scratch home only. No open findings.

## Spec

- macOS links keys.json and settings.json to tracked Mac versions, copied unchanged from the Mac's live files.
- settings.json was not named in the ticket. It is included because the check also requires it, and the tracked file selects the Omarchy theme.
- The live Herdr files are untouched. Linking them is an owner step after merge.

## Risk

- Omarchy's exchange command, plan and file sources are unchanged. `ln -sfnT` became `ln -sfn`, which is the same for file destinations.
- The Omarchy test was updated to expect no `.mac.json` links but was not run: it needs an Omarchy machine.
- macOS has no atomic exchange in `mv`, so the copy mod folder is briefly absent during the swap. A failed swap restores the old link.
