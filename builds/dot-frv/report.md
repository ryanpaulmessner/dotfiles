# dot-frv — build report

Branch `feat/dot-frv-short-remote-step-commands`, base `d898e2f52ceab562ed5d64cbea243fceb7fe40af`.

- `f7146e47af71e7e058af59c6ca6a8a496b2c47a7` guard, CLI tests and two lines of reference in AGENTS.md.
- `ca2be3d05641125863087fd17d4413426403d2bd` review fix for interpreter options and forwarded `--json`.

`agents/claude-hooks/block-dangerous-shell.sh` uses its existing shfmt walk. On `docket step create` or `ask.py step` with `--machine`, it refuses nonliteral machine/run values and any run over 60 characters or containing `&&`, `|` or `;`. It defers the refusal until existing checks finish. No new registration. Pi also gets this via the shared script (`utils/skills/pi/house-guard/index.ts:10`). The installed `ask.py` is under `dispatch/scripts`, not `tickets/scripts`; its step branch forwards the flags.

## Evidence

The baseline allowed the chained fixture and all other initial negative cases (17 failures, exit 0 instead of 2). Three more expansion cases and two review cases also went red before their fixes. Allowed examples already passed on baseline; tests pair them with the refusal that distinguishes the change. All 13 RemoteSteps tests passed after fixes. The two fixture strings matched the sk-7gq report exactly. Real worktree hook, PreToolUse JSON, isolated test environment with stub guard inventory; no inspected command executed.

Blocked: exit 2, stdout empty, stderr:

```text
BLOCKED: Use one short tracked command on that machine, or ticket it first.
Command: docket step create 'Apply links and check launcher' --machine work_mac --action 'Apply and check' --run 'cd ~/dev/skills-worktrees/adopt-upstream && python3 scripts/link.py --apply | tail -1 && ls -l ~/.claude/skills/dispatch/scripts/coordinator-start && python3 ~/.claude/skills/dispatch/scripts/coordinator-start --help | head -1' --expect 'Launcher usage' --then 'Resume trial'
```

Passing: `docket step create 'Apply links' --machine work_mac --action 'Apply links from the checkout' --run 'python3 scripts/link.py --apply' --expect 'Links applied' --then 'Check launcher'` → exit 0, stdout `''`, stderr `''`. Removing the machine label from the blocked command also returned 0 with no output.

## Cost

Wall time in ms per hook invocation, median [min–max]. Alternated base and HEAD scripts via `bash -c` with the same hook path as $0, stubs and JSON, two warmups then 20 runs per side per case. Checked exit status and both streams on every run, no mismatches. Local Linux, Python 3.14.10, shfmt 3.14.1, nice 19, 16 cores, load 6.07. Candidate commands now pay for a shfmt subprocess and AST walk. Figures are local estimates, not live latency or a separately profiled breakdown.

| Input | Base | HEAD | Median difference |
| --- | --- | --- | --- |
| Blocked fixture | 50.92 [46.25–63.46] | 62.59 [57.15–76.15] | +11.67 |
| Passing fixture | 45.14 [43.51–56.24] | 56.05 [53.90–68.94] | +10.91 |
| `git status --short` | 45.07 [42.26–70.78] | 45.65 [43.22–63.58] | +0.59, within noise |

## Standards

No open findings. Reviewed diff against the pinned base. Scope limited to the shell guard, its CLI tests and AGENTS.md. No new dependency, registration or live config edits. `git diff --check` clean.

## Spec

Important, fixed: `unsafe_step` initially swallowed the next flag after forwarded `--json` in ask.py and missed `python3 -E`. Reproduced both through the hook, added tests and fixed in ca2be3d. No open findings. Boundary, individual operators, mixed forms/order, middle action, quoted data, expansions, local steps and legacy copy covered.

## Risk

No open findings. Shared guard: checked the blocked fixture with a following bare removal and separately with an owner flag; both returned 2 with the original removal and owner messages respectively. Existing hook suites passed. No persistence, API, concurrency or registration changes. Out of scope: computed executable names, arbitrary wrappers, proving remote availability and the legacy copy value. No children or terminals to retire.

## Final gate

```text
nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks
Ran 155 tests in 58.639s
OK
nice -n 19 task --concurrency 4 ci:run
✅ All CI checks passed
```

Both exited 0 (GOMAXPROCS=4, RAYON_NUM_THREADS=4, PYTHONDONTWRITEBYTECODE=1). Both commit hooks passed. Main checkout `docket check`: valid, no errors, existing uncommitted ticket warnings dot-7zo and dot-7zo.17. No bytecode cache left. The harness writes its own untracked `.pi/jev-lens.log` during this session; not staged.

## Remaining / not verified

Coordinator owns publication and post-merge live fixture replay. Did not alter live hooks, create steps, run a Mac session, push, open a PR or change ticket status. No UI or browser work.
