# Review: dot-585 at eea7534

Coordinator review of the diff against 9b31f15, read in full, plus a 25-command probe of the hook in an unlinked repo.

## Standards

- The push decision now lives in the existing shfmt walker and reuses its strict words; refusal texts are unchanged.
- The grep rule is kept as the fallback when shfmt is missing (exit 11 or 12 from the walker).
- No findings.

## Spec

- Quoted text naming a push is allowed: commit messages, docket notes, echo. (A quoted `hc send` passes the push rule;
  the probe's refusal there came from the role check, because the probe has no Herdr identity.)
- Every real push refused before is still refused, including through `env`, `nice`, `command`, `timeout`, `-C`,
  quoted or backslash-split words, and `$(...)` in the refspec.
- Stricter than before, by design: `/usr/bin/git`, `sh -c`, `bash -c` and `eval` pushes were not seen by the old grep
  and are now checked.
- Round 1 fixed one finding: a computed command name (`$(echo git) push`, `g=git; $g push`) passed, as on master. Now
  refused, with tests that failed first.
- branch-ticket.py still runs for every real push (exit 10 path).

## Risk

- Shared guard for every Bash call. Commands with no `git` and `push` words skip the new path.
- The other four grep Git rules keep the quoted-text problem; ticketed as dot-snb, held on this ticket.

Findings: Standards 0, Spec 1 (fixed in r1), Risk 0 blocking.
