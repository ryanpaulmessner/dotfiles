# Review: dot-4jl

Author and reviewer: coordinator (self-build, no independent review).

## Standards

`parse_inventory` is split out of `read_inventory` with the same accept and refuse behavior. The installer runs that function instead of keeping a second list of rules. No open findings.

## Spec

- `task claude:hooks` writes `{"version":1}` only after the guard's own reader accepts all ten version 1 settings keys and keeps their values.
- `--check`, which `task doctor` runs, writes nothing and fails on a missing, malformed or different version.
- Changed from the plan: the installed Docket's live answer is not checked. An outdated Docket could fail that check and so block the declaration needed to update it.

## Risk

- A guard that can't read version 1 loses its declaration on the next install, and the task fails. The safety hooks are still registered first.
- A new contract version needs a matching change to `CONTRACT` and the sample. The sample is this repo's copy of the key list, so a wrong copy would go unnoticed here.
- `task doctor` fails on every machine until `task claude:hooks` is run there once.
