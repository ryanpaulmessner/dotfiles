# Review: dot-41l

Author and reviewer: coordinator (self-build, no independent review).

Merges upstream master at d80263d. Seven files conflicted: AGENTS.md, the shell guard, `docket-owner.py`, their two test files, the shared dev instructions and `taskfiles/ci.yml`.

## Standards

- Both sides' guard tests are kept. Fork checks (pushes, destructive Git, linked repos, contract declaration, Python version) run beside upstream's new ones.
- Tasks run the new scripts through `hook-python.sh`, as the existing hook task does.
- No open findings.

## Spec

- **Merge approval:** upstream accepts `records_only`, `type_personal`, `type_prototyping` and `approval_carried`. The merged guard refuses all four, and the tests now assert that.
- **Pi:** `settings.mac.json` owns the default model, provider, theme and package list. Against the Mac's current file it rewrites only the house-guard path, from absolute to relative. Upstream's tool list, skill filters and quiet start are not applied on macOS.
- **Codex:** upstream's hook commands point at `~/.claude/hooks`. On a Mac that keeps local policies there, the installer uses `docket-hooks`, as `claude-hooks.py` does. The local policies themselves don't apply to Codex.
- **Skills path:** the house-guard and Herdr contract checks fall back to `~/dev/skills`.

## Risk

- Found while merging: the linked-repo check allowed 5 seconds for each git call, so several slow calls could outlast the 15-second hook limit, and Codex runs a command whose hook times out. All its git calls now share 2 seconds and refuse after that.
- The guard now refuses `--squash` and `--rebase` merges, `pkill -f` and `killall`.
- Skills' house-guard test used squash merges as samples and fails until skills updates it. It must land there first.
- The Herdr contract check is skipped until the skills checkout has its script.
- Omarchy paths were not run on an Omarchy machine.
