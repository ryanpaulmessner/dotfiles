# Review of dot-19j at eba0090

Accepted. No open findings.

## Standards

Scope holds: the guard, its work email tests, two AGENTS.md lines and one ignore entry the coordinator asked for.
Minor, not blocking: `commit_author` and `replaces_index` each keep a list of commit options that take a value.

## Spec

Read the full guard change and sent 24 commands of my own through the real hook in a disposable home. All matched:

- Refused: wrong `--author` (also shortened, and with `--amend`), wrong author or committer variables inline, through
  `env`, exported and inherited, wrong role settings, `--reset-author`, a changed home, and a supplied include.
- Allowed: plain, amended and reused commits, a matching `--author`, option-like text inside messages and after `--`,
  and personal repositories.
- No refusal printed an address.

Two older tests now expect a refusal for a command-supplied include. The coordinator agreed to this: a later
`user.email` cannot outrank an `author.email` the include may set.

## Risk

Only commits in work repositories can newly be refused. Crediting a colleague with `--author` is refused by design.
Commits made by other Git commands, such as cherry-pick or rebase, are outside this hook, as before.

Builder's gates: 44 focused tests, 199 guard tests and `ci:run` passed. The publish gates rerun them on merged master.
