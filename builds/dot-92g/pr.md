## Summary

`task doctor` now checks the installed Herdr core (`hc`) against the CLI contract that dispatch's build scripts expect, so an hc upgrade that breaks builds shows up as a failed doctor check.

```text
task doctor
  ...
  dispatch recheck service
+ scripts/herdr-contract.sh
+   hc not on PATH          → ⏭️ skip
+   hc-contract.py missing  → ⏭️ skip, names the skills checkout (SKILLS_DIR)
+   script exits 0          → ✅ with its output
+   script exits nonzero    → ❌ with its output, FAILURES + 1

task pacman:sync  (Herdr branch)
  herdr-app on PATH → leave it alone
  else
    omarchy pkg add herdr-app herdr-core || exit
+   scripts/herdr-contract.sh || true      # diagnostic only, after a fresh install
```

The script lives in skills (`skills/dispatch/scripts/hc-contract.py`, added by sk-d0k). Dotfiles has no Herdr upgrade step, so doctor is where the check runs. `ci:run` gains `ci:herdr-contract:test`; AGENTS.md notes the check.

Tickets: dot-92g

## Try it

Run `task doctor` in the main checkout after merging. Under the dispatch recheck service you should see `✅ Herdr contract: hc 0.1.23 contract passed: …`.

## Evidence

- **Before:** the four `HerdrContractTest` cases failed (no pass line, exit 0 on a failing script, exit 1 for a missing script, a pass line without `hc`).
  **After:** `python3 -B scripts/test_herdr_contract.py` → `Ran 4 tests … OK`.
- A stubbed Taskfile run (fake HOME, PATH, installer and contract script) showed doctor stays green on pass and counts exactly one failure on fail; `pacman:sync` runs the check once after a fresh install, keeps succeeding when the check fails, and skips it for an existing or failed install.
- Gate: `task ci:run` → `All CI checks passed`.

Not verified: a live package install and macOS. Known: skills' check can rarely fail when the shell's reply ends its `hc wait` early; skills has a fix filed. Until it lands, doctor may show a rare false failure.

## Merge Danger

**Door:** two-way

**Blast Radius:** doctor

Adds one doctor line and one post-install step; nothing else changes behaviour.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
