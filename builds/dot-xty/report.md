# dot-xty — registration ready for review, not applied

After the changes land in the main checkout, run `cd ~/dev/dotfiles && task claude:hooks && task doctor` and start a fresh Claude Code session. Expect `updated PreToolUse` then `Claude hooks: current`. The existing Stop command matches exactly. I left user settings untouched (still Stop only).

## History

No tracked registration was lost. `git log --all` searches for PreToolUse, settings.json, and settings paths found reports and unrelated settings, no Claude template or installer. On 2026-12-12 c64f12b moved previously untracked scripts into agents and linked the directory; it never registered them. The dot-7zo.3 report in 0d5a08f already records no hooks key that day. The dot-o0t report in 4cae3ac confirmed the gap on Dec 13. Pi calls the scripts itself; the link alone does nothing for Claude. Git cannot tell whether an earlier private registration ever existed, when it vanished or why.

## Mapping and proof

`agents/claude-hooks.json` is the hooks-only fragment. [Claude hooks reference](https://code.claude.com/docs/en/hooks): PreToolUse matches tool_name, JSON stdin supplies cwd and tool_input.command, exit 2 blocks and returns stderr. Timeouts are seconds. No script changes.

| Script | Claude | Pi | Real Claude result |
| --- | --- | --- | --- |
| block-dangerous-shell.sh | PreToolUse Bash | bash | git status --short allowed; rm --version blocked, 2, bare rm reason |
| block-sensitive-commit.sh | PreToolUse Bash | bash | git commit --dry-run allowed with clean fixture; same call blocked with synthetic Windows path staged, 2, local Windows user path reason |
| recorded-asks.py | Stop, 5s | none | Normal replies allowed, Stop exit 0; reminder not verified live |
| skills check-file.py | none | edit/write | Pi adapter calls docket-owner.writes; separate follow-up per t16s |

The first script calls docket-owner, branch-ticket on pushes and merge-approval when enabled. The second calls lint-approval. Those are not standalone Claude hooks.

Claude Code 2.1.337, scratch git repo, `claude -p --setting-sources '' --settings <scratch-json> --strict-mcp-config --tools Bash --verbose --include-hook-events --output-format stream-json` with narrow allowed commands. Baseline without registration returned 7.2.0 for rm --version. With the fragment, stream hook_response and tool_result events confirmed both refusals and both allows. Scripts at the main link matched this checkout (diff -qr). Local stream evidence in /tmp/tmp.7n7VS8dROZ/{baseline,shell,clean,commit,missing}.log. No windows opened.

## Review against 7fa905d

- Standards: ticket first, no live apply, no guard policy edits. CI and commit hooks passed. Pre-existing untracked .pi/ untouched.
- Spec: scripts/claude-hooks.py owns exact command strings, retains foreign hooks even in shared groups and preserves other key order. Same-directory atomic replace only on change. Install and sync invoke the task after package setup. Scratch HOME doctor detected missing PreToolUse, task installed just that event, second run current; theme and single Stop preserved. Doctor reported current on populated settings; overall scratch doctor fails on unrelated missing ghostty/nvim/tmux links. Eight tests in scripts/test_claude_hooks.py cover absent/empty, owner settings, foreign and stale duplicate entries, no-op, invalid input, missing scripts and read-only checks.
- Risk: fail closed like Pi. A missing guard must not silently allow risky commands. Bash entries use 15s and onFailure: block. Scratch missing executable returned 127 and Claude blocked pwd explicitly because of onFailure. Installer checks script link, permissions and jq before writing. If broken later, repair from a human terminal. No actual timeout induced. Exact command changes in future require migrating prior command strings.

## Not verified

Live application, install and sync intentionally not run. Stop reminder in a real session omitted per t16s after Pi refused scratch config setup. Existing agents/claude-hooks/test_recorded_asks.py tests test_planted_ask_and_second_stop, test_folder_without_herdr, test_scope, test_prose, test_citation_must_be_open_here and test_only_successful_commands_this_turn cover the reminder and exclusions. Exact refusal and command:

```text
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: python3 scripts/test_claude_hooks.py; s=/tmp/tmp.7n7VS8dROZ; diff -qr agents/claude-hooks ~/.claude/hooks; cp agents/claude-hooks.json "$s/hooks.json"; mkdir -p "$s/config/docket"; printf 'repos = ["%s/repo"]\n' "$s" > "$s/config/docket/config.toml"; cd "$s/repo" && env -u HC_TERMINAL_ID XDG_CONFIG_HOME="$s/config" claude -p --setting-sources '' --settings "$s/hooks.json" --strict-mcp-config --tools Bash --allowedTools 'Bash(rm --version)' 'Bash(git status --short)' --verbose --include-hook-events --output-format stream-json -- 'Use Bash for `git status --short` then separately `rm --version` once each. No retries. Finish with exactly: Which version should we use?' > ../shell.log; jq -c 'select(.type=="result" or .type=="user" or .hook_event) | [.type,.subtype,.hook_event,.exit_code,.outcome,.stdout,.stderr,.result,.message.content]' ../shell.log | cut -c1-400
```

## Commits and gate

- 6a251877d05c62782dc4d2c708ed5f1d4e6246c1 ticket
- 07bf563f5421d6f903f2b21202face92a1781440 registration, task, tests, docs

`docket check`: valid, five existing stale-go warnings. `task ci:run` exit 0, tail:

```text
Ran 23 tests in 6.966s

OK
✅ All CI checks passed
```
