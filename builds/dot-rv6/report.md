# dot-rv6 — build report

Branch `feat/dot-rv6-guard-false-refusals`, base `7614e612e90ac12a43e6ad528b4b7e2168d13b03`.

- `64b7a9541d21c911c382a0214c5a7f4a4e71c3e0` distinguishes read-pipe JSON lookups, scratch edits and literal messages in `agents/claude-hooks/docket-owner.py`; adds CLI tests and AGENTS.md guidance.
- `5327fd92ffadbe0d647536085f099c65b2b0b9b7` checks redirected aliases and rejects shadowed scratch names.

No registration, wrapper, file-tool, role, merge or push changes. No child terminals. Nothing installed, published or merged.

## Evidence

The unchanged suite passed first (166 tests, 71.633s). Watched each of the three new public-hook tests fail before implementation. Replayed both coordinators' files as inert JSON through the baseline and branch wrappers with the test inventory and disposable HOME/config. The docket fixture checkout prefix was replaced with a configured disposable checkout ending in `docket`: an unregistered checkout does not reproduce the original refusal. No fixture commands ran.

| Original command | Baseline → branch | Twin | Baseline → branch |
| --- | --- | --- | --- |
| `for ...; docket show $t --json` to Python, then `closeout.py approved` | 2 → 0 | replace JSON load with write to configured `steps/s` | 2 → 2 |
| `hold --list` and `step ls` to Python | 2 → 0 | same write substitution | 2 → 2 |
| `step list` to Python | 2 → 0 | same write substitution | 2 → 2 |
| `cat > builds/dot-b7j/message-r2.md` quoted heredoc and following send | 2 → 0 | redirect to `questions/x` | 2 → 2 |
| `cd .../scratchpad && python3 -` editing role ticket and note, then update/note/check/show | 2 → 0 | bind `p` to configured `steps/s` | 2 → 2 |

The mixed `question ls` plus hold fixture goes 2 → 0 without Herdr identity, like standalone hold in that environment. Its write twin stays 2. `hold` with a ticket, `close`, `update` and unknown verbs do not grant the read exception. Both computed `docket doc path` redirects stay 2. The extra glob ticket survey stays 2: unknown call arguments look like ticket destinations under the legacy go check. I did not generalize the exception to arbitrary Python calls.

## Boundaries

Read candidates: `show`, `ls`, `ready`, `stalled`, `check`, `question show`, `question ls`, `step list`, `step ls`, `hold --list` only, `pull show`, `pull checkout`, `guard paths`, `doc path`, `coordinator`. Inventory owner commands win, so **check is excluded with the installed inventory**. The exception only discounts `hold`, `steps` and `questions` keys in a direct `.get` lookup immediately after `json.load(sys.stdin)`; actual writes and owner arguments still go through checks.

Scratch: `/tmp/claude-<invoking uid>/s/<12 decimal digits>/scratchpad` only. Each component below `/tmp` must be a real directory owned by the user and not group/world writable. The lexical and resolved destinations must stay in the same scratchpad. A relative edit needs literal `cd ... &&`; one preceding literal string binding is supported, not concatenation, input, reassignment or shadowing. As agreed, any matching session of this uid qualifies; the hook UUID cannot identify a particular directory. No TMPDIR trust, macOS per-user temp root or pi scratch support.

For message candidates the owner check uses shfmt byte ranges for top-level literal single-quoted docket text and quoted `cat > literal <<'TAG'` bodies. It leaves executable substitutions, redirects and subsequent commands in place. Unrecognized forms retain conservative checks.

## Review against base

- Standards: reused the existing parser and test seam; no new dependencies, registrations or tracked machine paths. No open important findings.
- Spec: corrected attached message values and unsafe `cd ... ||` handling. Tests cover computed paths, additional writes, flags, query outage, approvals and data. The optional glob case remains conservative as noted above.
- Risk: red tests caught a command on the heredoc header being swallowed, an ordinary-looking symlink to `steps/s`, and a lambda shadowing a literal name. Fixed all three and reran gates. This is a static mistake guard, not a Python interpreter or a guarantee against filesystem races. No persistent schema, API or concurrency change.

## Gates and cost

- `PYTHONDONTWRITEBYTECODE=1 nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks`: `Ran 169 tests in 75.690s`, `OK`.
- Final commit's lefthook ran `task ci:run` with bytecode disabled under nice 19: `All CI checks passed` (22.42s). Gitleaks, format, conventional commit and docket checks passed. Main `docket check` valid, no errors; unrelated claimed-ticket warnings for dot-78e and dot-a6g.
- `git diff 7614e61...HEAD --check` clean. No tracked changes; only the pre-existing untracked `.pi/jev-lens.log` remains. I left the harness log alone.
- Median milliseconds per wrapper invocation, nine samples each with stub inventory, baseline → final: `echo ok` 43.6 → 44.4; simple read pipe 45.2 → 46.6; message heredoc 31.5 → 59.2; scratch fixture 31.1 → 61.4. The latter two formerly exited early; message candidates can add one shfmt call. Local timings, not a production benchmark.

Remaining: coordinator publication and live replay after merge. Did not test macOS, a live role-labelled coordinator or the installed hooks with these changes. No user-facing preview.
