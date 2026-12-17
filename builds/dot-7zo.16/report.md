# dot-7zo.16 — merge approval after word joining

Branch `fix/dot-7zo.16-merge-guard-tokenise`, commit `6fc29ea7ee9ebfcab8b84658f2521242e555e5ef` against `e3740120e01d27b7fbb450b8b49e58ca4e9c055e`. No push, PR, merge or install. Only the pre-existing untracked `.pi/` remains.

With the switch enabled, `block-dangerous-shell.sh` delegates every nonempty command. `merge-approval.py` joins continuations and tokenises before dispatch. It refuses malformed gh input and ambiguous subcommands with guidance, and defers repository ambiguity checks until a potential merge. No command text is evaluated. Target and approval predicates are unchanged.

## Verification

Before:

```text
437 file sets (12 approve, 201 invalid), 136 command checks (4 conservative denials); 6 discrepancies
```

After (exit 0):

```text
437 file sets (12 approve, 201 invalid), 136 command checks (4 conservative denials); 0 discrepancies
```

Baseline used the brief's `docket-formal` path. That worktree disappeared during the first post-change run (12 discrepancies on approved controls, 55 conservative denials; the runner symlinks its scratch docket to the build output). Reran successfully from the ticket's path, docket-dnc.13 commit `cf84e9d`:

```sh
python3 ~/dev/utils/docket/.agents/skills/verify-merge/verify-merge.py "$PWD/agents/claude-hooks" ~/dev/utils/skills/pi/house-guard/index.ts
HOUSE_GUARD_HOOKS_DIR="$PWD/agents/claude-hooks" node ~/dev/utils/skills/pi/house-guard/test.ts
```

The runner sets `HOUSE_GUARD_HOOKS_DIR` before importing Pi's `check`, so Pi exercised this worktree's wrapper and Python, not installed hooks. Pi delegates; no second parser or skills changes needed. Existing Pi suite: 91 checks, `all ok`. Rust question suite: 11 passed. Only scratch questions and inert command strings were used.

`python3 agents/claude-hooks/test_merge_approval.py` initially showed all five split spellings allowed without approval, including the three runner cases. The six final tests pass, including approved plain and split forms, malformed input, unrelated view and switch off. Wired into `task ci:run`. An optional additional inline sweep was refused by the live safety hook as shell-string input; notified t1 and did not retry it.

`git diff --check`, `docket check`, `task ci:run` and both commit hooks passed, including gitleaks, dprint and cog. Commit gate tail:

```text
Ran 6 tests in 0.310s

OK
✅ All CI checks passed
```

## Standards

Ready. No findings. Four files, no new dependencies or lint changes; tests exercise the actual wrapper.

## Spec

Ready. No findings for the ticket's literal command scope. All six unsafe allowances removed, only the permitted comment/redirection denials remain. Not claiming a complete shell parser or coverage of aliases, scripts or API calls.

## Risk

Ready. No blocking findings. The switch-off test and Pi suite verify that disabling bypasses the check and approved spellings still pass. When enabled, every command now incurs Python startup and ambiguous text can be conservatively denied. Cheapest pre-merge check: `task ci:merge-approval:test`.

`~/.claude/hooks` is a directory symlink to `~/dev/dotfiles/agents/claude-hooks`; files inside are regular files. After owner approval and merge, update the main checkout. No copying, relinking or switch change needed. This worktree is not live.
