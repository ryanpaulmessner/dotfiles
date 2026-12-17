## Summary

The merge guard looked for the owner's approval in the repo of the working directory, not the pull request's repo. A coordinator could not merge an approved pull request for another repo, and an approval recorded in the wrong repo was accepted. It also treated ticket text that quotes the merge command as running it.

```diff
 agents/claude-hooks/merge-approval.py
+  a pull request named by --repo or by URL: find the configured docket checkout whose GitHub origin
+  matches (https, ssh, with or without .git) and read the approval there
+    none or more than one match: refused, naming the config file
+    refusals say which checkout was checked
   no --repo and no URL: unchanged (gh's default repo, approvals from the working directory)
-  its own shlex scan of the raw command
+  called from the shared command walk added in pull request 71: only executable words count
 agents/claude-hooks/block-dangerous-shell.sh
~  the walk hands command words to the merge check too; still one parse per command; removal rules untouched
```

## Try it

Live on merge. From any directory, a coordinator can run `gh pr merge <number> --merge --repo <owner/name>` for a pull request you approved in that repo. A `docket note` that mentions the merge command saves.

## Evidence

Hook fed inert commands; scratch repos, scratch docket config, fake `gh`. A is the working directory's repo, B the pull request's.

| Case | Before | After |
|---|---|---|
| B approved, merge with `--repo` from A | refused | allowed |
| B approved, merge by URL from A | refused | allowed |
| approval for B's pull request recorded only in A | **allowed** | refused |
| B not a configured checkout / two checkouts match | refused, no reason | refused, says which |
| no flag, A approved | allowed | allowed |
| `docket new --body` / `docket note` quoting the command | refused | allowed |
| real merge inside `sh -c` | refused | refused |

- `python3 -B -m unittest discover -s agents/claude-hooks`: 88 tests, OK, including the frozen 41-case removal comparison unchanged and a count proving one parse per command. `task ci:run`: `✅ All CI checks passed`. The coordinator re-ran the suite and the removal probes and read the approval lookup.
- **Not verified:** a real cross-repo merge (first one after this is live).

**Incident during the build:** a first draft of the test fixtures ran `git init` on a scratch folder inside the commit hook, where `GIT_DIR` pointed at the main repo. It set `core.bare` and `core.filemode` to true there. The build stopped and reported it; the coordinator restored both and confirmed refs, hooks and the rest of the config were intact. Fixtures now run with a clean environment and explicit paths, and a regression test fails if a `GIT_DIR` repo's config changes.

## Merge Danger

**Door:** two-way

**Blast Radius:** agents

Changes which merges every Claude and pi session may run. One previously allowed case is now refused: an approval recorded in a repo other than the pull request's.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
