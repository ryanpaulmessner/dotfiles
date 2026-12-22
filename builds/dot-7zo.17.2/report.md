# dot-7zo.17.2 build report

## What changed

- `AGENTS.md:226` and `agents/dev-root/AGENTS.md:33` now require migration to docket as the first work in any repo still using foreman tickets. Both keep the pointer to the `tickets` skill.
- `agents/dev-root/AGENTS.md:62` confirms that ui-o-matic still uses foreman. As clarified by the coordinator, any new work there starts with migration; the line does not announce or schedule a move.

## Evidence and final gate

- `rg -n foreman AGENTS.md agents/dev-root/AGENTS.md` showed only the two migrate-first rules, ui-o-matic's status, and the unchanged retired `coord` line.
- ui-o-matic has `.foreman` and `tickets/`, with no `.docket` or `docket.toml`. The only foreman reference in install/task files is a comment, not an installer.
- `git diff --check c2d4a0a4123157e900cd0e3e22adf50d9ed531db...HEAD` passed. `git status --short` was empty after the final gate.
- Gate list: `nice -n 19 task --concurrency 4 ci:run`. CI printed `All CI checks passed` in the commit hook. The post-commit `closeout.py gate` run returned `check_gate dot-7zo.17.2: ok` and `gates docs/dot-7zo.17.2-foreman-rule: ok`; `gates.json` records exit 0 at `32f74a3290a545cc6eb41b0bc2c1b58a8fb731b4`.

## Review notes

- **Standards:** No findings. The short conditional rule is consistent across both files; no unrelated instructions changed.
- **Spec:** No open findings. The coordinator resolved the conflict between the older epic note and the brief by confirming conditional wording for ui-o-matic. The final diff matches that wording and stays within the two authorized files.
- **Risk:** No confirmed regression. A shell assertion verified that only the two instruction files changed and `~/dev/AGENTS.md` still resolves to the shared file in the main checkout. The policy takes effect there after merge; no live deployment or tracker migration was performed. Verification used the brief's readback checks, not fresh agent behavior trials.

## Commits and remaining work

- `d817a9eb35f015b76b81af36c727ab09b748212c` — migrate foreman repos to docket first
- `32f74a3290a545cc6eb41b0bc2c1b58a8fb731b4` — clarify ui-o-matic migration trigger

No build work remains. No test terminals or previews were started.
