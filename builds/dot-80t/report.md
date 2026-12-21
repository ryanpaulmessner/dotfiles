# dot-80t build report

## What changed

`agents/claude-hooks/block-dangerous-shell.sh` now refuses direct `docket question new` and `docket-cli question new` calls whose `--title` or `--ask` propose opening an issue or requesting a feature upstream with Herdr. It uses the existing `shfmt` command walk, accepts both flag spellings, and matches case-insensitively. The refusal says: “Solve it in docket or the skills, or record the gap on the ticket; do not ask the owner to request it upstream.”

`agents/claude-hooks/test_dangerous_shell.py` covers the incident and nearby cases. `AGENTS.md` documents the refusal in one line. No hook registration, live settings, skills, or docket records changed.

## Evidence

- Red: `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks -p 'test_dangerous_shell.py' -k HerdrUpstreamQuestions` failed the incident variants with `AssertionError: 0 != 2` before the guard change. The requested allowed fixtures passed. Full baseline discovery in that file had only the new refusal subtest failures; baseline `test_git_limits.py` passed all 12 tests.
- Green: `nice -n 19 python3 -B -m unittest discover -s agents/claude-hooks -p test_dangerous_shell.py` passed 41 tests; the same command with `-p test_git_limits.py` passed 12. The refusal fixtures assert the exact diagnostic. The allowed fixtures cover ordinary design and keybinding questions, another project, local docket work about Herdr, non-title/ask flags, help, and quoted messages.
- `docket check` in the main checkout returned `valid: true` with no errors. Commit hooks passed, including the pi house-guard suite; the commit-msg run printed `All CI checks passed`. Pre-commit noted two unrelated tickets without Go in the build snapshot.

## Review notes

- Standards: Ready. The new check stays at the shell boundary, reuses the existing command walk, and leaves the remote-step rule independent. No open findings.
- Spec: Ready. Fixed wording gaps for “ask Herdr for a new feature” and “in the Herdr repo,” and caught and fixed an overmatch for opening an existing feature in Herdr. The tests run at the hook boundary without filing a real question. No open findings.
- Risk: Ready. The load-bearing fact is that matching inspects parsed title/ask arguments of the named command, not the raw shell text. Direct fixture probes proved that at level 4: the same proposal passed in `hc send`, `docket note`, and another option, but was refused as the title or ask. This is a wording heuristic for the incident, not a general intent classifier. Runtime-generated prose, live hook deployment, and other question entry points were outside scope.

## Passing HEAD and final gates

Commit: `821410112824b7a984daec8537e59f9b09e77f98` (`fix(hooks): refuse Herdr upstream questions (dot-80t)`). `git status --short` remained empty after the gates.

`closeout.py gate dot-80t` ran both commands in order in `~/dev/dot-80t`:

1. `nice -n 19 task --concurrency 4 ci:hooks` — exit 0 (includes the house-guard suite).
2. `nice -n 19 task --concurrency 4 ci:run` — exit 0.

Final output: `check_gate dot-80t: ok` and `gates fix/dot-80t-upstream-ask-guard: ok`. The receipt is `~/dev/dotfiles/builds/dot-80t/gates.json`; it pins both exits to the commit above. Closeout captures successful gate stdout rather than streaming it.

No build work remains. No preview or fresh pi sessions were needed. The focused test terminal `t56m` and gate terminal `t56n` both exited normally; left their records for the coordinator.
