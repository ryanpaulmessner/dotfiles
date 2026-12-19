## Summary

The removal check's `shfmt` call in `agents/claude-hooks/block-dangerous-shell.sh` now has a time limit, following dot-mvx's pattern in `docket-owner.py`:

```diff
 parse(text)
   for dialect in (bash, zsh)
+    remaining = parser_deadline() - now      # one 3 s deadline per hook run, set at the first parse
+    if remaining <= 0: raise TimeoutExpired
-    shfmt -ln dialect --to-json
+    shfmt -ln dialect --to-json (timeout=remaining)
 except parse failure
   request / merge / plugins / steps refusals    # unchanged precedence
+  TimeoutExpired -> "the shell parser (shfmt) did not answer within 3 seconds; the removal check refuses what it cannot parse."
   otherwise      -> "could not parse shell command for removal checks."   # unchanged
```

Tickets: dot-dci

Nothing changes on screen apart from the new refusal line, which appears only when `shfmt` hangs. There is no Try it section because the only new behaviour needs a hung `shfmt`; the tests below exercise it.

## Evidence

**Before the change:** a stand-in `shfmt` that hangs (`exec sleep 30`) made the hook wait until the stand-in exited 30 s later. Run live, the hook's 15-second timeout would end it first. When it finished, it printed `BLOCKED: could not parse shell command for removal checks.` with no traceback. Today a timeout can't escape as a traceback, because there's no `timeout=` and `TimeoutExpired` is a `SubprocessError`, which is already caught.

The tests go through the hook's command-line seam (`bash block-dangerous-shell.sh` with a JSON payload). Each one puts a stand-in `shfmt` first on PATH. They're in `test_dangerous_shell.py`, class `ParserLimit`:

| Seam | Test | Before the change | After |
| --- | --- | --- | --- |
| 1. slow (1.2 s) but answering | `test_slow_parser_keeps_verdicts`: `/usr/bin/rm /tmp/x` is allowed and `rm x` gets the bare-rm refusal | pass | pass |
| 2. hang | `test_hung_parser_refuses_promptly`: exit 2, one-line parser message, no traceback, < 3 s + 2 s | **error** (still running after 20 s) | pass (~3.1 s) |
| 3. parses share one deadline | `test_parses_share_one_limit`: four nested `bash -c` parses at 1.2 s each | **fail** (allowed) | pass (refused) |
| 3b. dialects share one deadline | `test_dialects_share_one_limit`: bash fails at 1.6 s, then zsh answers 1.6 s later | **fail** (allowed) | pass (refused) |
| 4. missing / both dialects fail | `test_missing_or_failing_parser_still_refuses`: no `shfmt` on PATH; stand-in `exit 1` | pass | pass (same message) |

**Measured worst case** (stand-ins for `shfmt`, `docket` and `git` that all `exec sleep 30`, full hook, `/tmp/dci-hang-measure.py`):

| Command | Time | Refusal |
| --- | --- | --- |
| `/usr/bin/rm /tmp/x`, `rm x` | 7.06 s | new parser message (docket query 4 s, then removal parser 3 s) |
| `echo ok # docket ready; …` | 7.04 s | docket-owner: `task docket:install` (docket 4 s + its parser 3 s) |
| `cp a /tmp/questions/x; /usr/bin/rm /tmp/x` | **10.05 s** | docket-owner: ask the owner (docket 4 s + `git rev-parse` 3 s + 3 s) |

When `shfmt` hangs, docket-owner refuses on its own parser before the removal check runs. The slowest run that reaches the removal check therefore needs a `shfmt` that is slow but still answering. With docket hanging and each `shfmt` call taking 1.42 s, `echo ok # docket ready` followed on a new line by `bash -c "/usr/bin/rm /tmp/x"` took **9.90 s** and got the new refusal.

How the limit was sized: the hook and the `docket-owner.py` it calls share one 15-second hook budget (`claude-hooks.json` sets `timeout: 15` per hook command), so their waits add up. The slowest path through the removal check is about 0.1 s start-up + docket's 4 s + docket-owner's 3 s parser + this check's 3 s ≈ 10.1 s, which leaves about 5 s of headroom. I set the limit to 3 s to match dot-mvx's `PARSER_LIMIT`, because a mise shim can take seconds to start under load.

Gates at HEAD `ae085851eb639721815bea24f4eb04f80dc5e00f`, run from the worktree root:
1. `nice -n 19 task --concurrency 4 ci:hooks`: `Ran 211 tests … OK`, house-guard `all ok`, no skip lines.
2. `nice -n 19 task --concurrency 4 ci:run`: `✅ All CI checks passed`.

Recorded with `closeout.py gate dot-dci --gate 'nice -n 19 task --concurrency 4 ci:hooks' --gate 'nice -n 19 task --concurrency 4 ci:run'`, which printed `check_gate dot-dci: ok` and `gates fix/dot-dci-removal-parser-limit: ok`.

Commit: `ae08585 fix(dot-dci): limit the removal check's shell parser to 3 seconds per hook run`. Captured: 5d951edae7ca741b138e67df22bc1b4350d35c4b to ae085851eb639721815bea24f4eb04f80dc5e00f.

## Merge Danger

**Door:** two-way. The change is one time limit plus one refusal message, and a revert removes both.

**Blast Radius:** guard-only. When `shfmt` answers within 3 s, every verdict is the same as before. All 29 existing and new shell-guard tests pass, including the frozen master comparison. A `shfmt` that is slower than 3 s in total for one command is now refused. Before, it waited and then parsed.

## Review notes

Diff reviewed against 5d951edae7ca741b138e67df22bc1b4350d35c4b, in this session.

- **Standards:** it follows dot-mvx: a cached `parser_deadline()`, `timeout=remaining`, and a check before each dialect. It changes only the two allowed files. It stays fail-closed. No findings.
- **Spec (dot-dci):** a hang refuses in about 3.1 s with a one-line message naming the parser. The slow-but-answering case is allowed. Missing `shfmt` and failures in both dialects still refuse as before. One deadline is shared by every `parse()` and both dialects. No findings.
- **Risk (Minor, open):** the deadline starts at the first parse, so waits that happen between parses count against it. These are the merge-approval `docket pull` queries (up to 5 s and 2 s) and the role check's `hc` probes (1 to 2 s). A command with both a `gh pr merge` and a nested `sh -c`, or with the role check active, could be refused with the parser message if those queries are slow, even though `shfmt` itself answered. This is fail-closed, needs those queries to be slow, and is the same shape as dot-mvx. A limit that counts only time spent in `shfmt` would avoid it, but it would let those waits add to the hook's worst case instead of being absorbed.
- **Precedence:** when the parser times out, the request, merge, plugin and step refusals still win, as they do for any other parse failure. Only the generic removal message is new. For `rm x`, a hung parser now gives the parser message rather than the bare-rm message, because the command couldn't be parsed.
- **Unverified:** I haven't checked this inside a live Claude Code or pi session. All evidence comes from the hook's command-line seam with stand-ins.

### Discovered work (not filed; for the coordinator)

1. `agents/claude-hooks/branch-ticket.py` calls `git rev-parse --show-toplevel` with no timeout. With a hung `git`, `git push origin feat-x:feat-x` makes the hook wait past 25 s (measured, `timeout 25` exit 124), so only the 15 s hook timeout ends it.
2. `docket-owner.py` `checkout_record()` runs `git rev-parse` (3 s each) and isn't cached. One write into a `questions/` path took two calls (10.05 s total with docket hanging). A `git` that is slow but answering, combined with several record-like write targets, could go past 15 s. That file is off limits here (dot-mvx).

### Housekeeping

- `.pi/jev-lens.log` in the worktree is untracked and comes from this pi session's harness, not from the gates. Otherwise `git status --short` is clean.
- Scratch files outside the repo: `/tmp/dci-hang/`, `/tmp/dci-slow/`, `/tmp/dci-hang-measure.py`, `/tmp/dci-slow-measure.py`.
- No test sessions or terminals were started, so there is nothing to `hc kill`.
