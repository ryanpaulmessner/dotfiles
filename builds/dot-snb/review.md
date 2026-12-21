# Review: dot-snb (c7859a9)

Reviewer: coordinator. Diff against master: block-dangerous-shell.sh, test_dangerous_shell.py, AGENTS.md.

## Standards

Follows dot-585's shape: the decision moves into the shfmt walk through `git_subcommand`, the strict computed-name words and a grep fallback. Refusal texts are unchanged. Tests run the real hook with inert input. No findings.

## Spec

Coordinator probe through the real hook in a disposable unlinked repo, 31 cases:

- Refused, each with its original text: hard reset (plain, with a target, through `env`, `timeout`, `/usr/bin/git`, `git -C`, `bash -c`, quoted or escaped command names, a computed name, a computed `--hard`), forced clean (`-fd`, `-x -f`, `eval`, a variable name), forced branch delete (plain, `sh -c`, `xargs`), broad checkout or restore (`.`, `--source=`, `:/`, after `&&`). A computed subcommand is refused as unresolvable.
- Allowed: `reset --soft`, `clean -n`, `branch -d`, `checkout <branch>`, a commit message, a docket note and an `echo` naming the commands.
- The quoted `hc send` case was refused by the role check, since the probe has no Herdr identity, not by these rules (same as dot-585's probe).

No findings. As before, the rules match only the forms the old patterns matched (for example `--hard` must come first after `reset`); that is the ticket's "keep exactly what each refuses".

## Risk

If the walk fails, the old patterns still refuse; with shfmt missing and no other trigger, the fallback alone decides, as today. No findings.
