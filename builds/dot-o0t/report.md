# dot-o0t and dot-509 — build report

Branch `feat/dot-o0t-recorded-asks-hook`, reviewed against `9972ba0f5eac94b54cf7c5cb70df378807bb8e3f`. No push or live settings change. Pre-existing untracked `.pi/` left alone.

- `1f77848444217a3252d710eb67dfa07a65e0d8b4` ticket files
- `6b54baf6f009f74f75bb8de084d083d954de81d7` dot-509 refusal, regression test and hook notes
- `ac29c46701837ece77bb505c2a82c7d9d1335ae5` dot-o0t Stop hook, fixture tests, CI and hook notes

## Registration still needed

`~/.claude/hooks` links to `~/dev/dotfiles/agents/claude-hooks` in the main checkout. The symlink is not registration. I found no registration of these shell hooks under `PreToolUse` in the repo, main checkout, Claude user or project settings, or plugin configuration. Both user settings files lack `hooks`. The concrete wiring I found is **Pi**, `~/dev/utils/skills/pi/house-guard/index.ts:7-16,43`, forwarding Bash `tool_call` events as PreToolUse payloads to the two shell scripts. That does not handle Claude Stop.

After the script lands in the main checkout, merge this entry into Claude user settings (`~/.claude/settings.json`, preserve other keys and hook groups):

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I \"$HOME/.claude/hooks/recorded-asks.py\"",
            "timeout": 5
          }
        ]
      }
    ]
  }
}
```

## Standards

`agents/claude-hooks/recorded-asks.py` keeps the decision pure and reads facts at the edge. It never runs transcript text. `lint-approval.py` changes only the failure message at the target probes. No new dependencies beyond Python 3.11+ already used for TOML. No standards findings.

## Spec

Main-agent Stop only. Herdr `hc get $HC_TERMINAL_ID` with `role=coordinator` or a Git top level listed in the XDG docket config's `repos` qualifies, including subdirectories. If Herdr is unavailable only the folder qualifies. A `ticket` label, `role=build`, linked worktree (Git dir differs from common dir), `agent_id`, non-Stop event or anything other than `stop_hook_active: false` disqualifies. Checked the label shape with real `hc get`.

A trailing prose question triggers one `decision: block` with instructions to file, cite and continue. It ignores tables, quotes and fenced examples. It checks successful Bash calls since the last human prompt for literal `docket question new` (`DOCKET_ASK_VERBS` overrides the comma-separated list) or a cited ID with status `open` in that checkout's `docket question ls --json`. A real isolated scratch docket question suppressed the reminder; removing the ID returned the block. The planted case, second Stop, builds, linked worktree, ordinary chat, subagents, prior turns, errors and configurable verbs passed through the entry point.

Reproduced dot-509 before changing code: exit 2 with `[Errno 2]` for `$D/atlas`. After: still exit 2, now “The commit's target directory could not be determined from the command. Run the commit as a separate command with a literal path.”

## Risk

[Published Stop reference](https://code.claude.com/docs/en/hooks#stop) checked for final message, async transcript, active flag and block/reason response. No real Claude Stop captured: the brief forbids child agents. Live event delivery, transcript timing and Claude's continuation are unverified. Before rollout, try the planted question in a scratch coordinator session, expect one reminder and no second reminder. Fixture proof (level 4): `python3 agents/claude-hooks/test_recorded_asks.py` → 7 tests OK, including silent second Stop and build exclusions. A lagging transcript or failed docket lookup can cause an extra reminder. A successful compound Bash call cannot prove each individual shell branch ran. No general shell interpreter attempted.

## Gate

`docket check` valid, no errors; pre-existing stale go warnings dot-oqs, dot-oj7, dot-s3c, dot-v8o. Commit hooks passed. `task ci:run` passed all six hook suites (57 tests) plus backup and lint checks. Tail:

```text
Ran 23 tests in 6.182s

OK
✅ All CI checks passed
```
