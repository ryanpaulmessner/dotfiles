# dot-dev round 3

Commit `b1087396a13acd1c22d0f41f237b4b7e2f4bbec4` on `docs/dot-dev-checklist-rules`, reviewed against `7fa905d1d7ea3aa2ff307075f6bbdf17e237d0ac`. Only `builds/dot-dev/blueprint-draft.yaml` changed. Pre-existing untracked `.pi/` left alone.

## Changed lines (old → new)

- 12 → 12 and 25 → 25: allow dispatch to enter selection on a Go queue wake-up without a new request.
- 16 → 16: launch all buildable Go tickets within capacity despite overlap; resolve conflicts at integration.
- 78 → 78–83: folded prompt (78), direct or inherited Go from the ready queue (79), scope answers do not replace Go; check holds, ownership and blockers (80), require capacity `next` (81), parallel isolated builds despite overlap (82), hold and explain waits (83).
- 81 → 86: reserve the scope gate for manual selection with unsettled scope.
- 86 → 91: require settled scope, effective Go, eligibility and `next` to prepare.
- 91 → 96–99: folded prompt (96), ownership and isolation (97), name running siblings and recheck Go and `next` before launch (98), claim once and reread capacity after launch (99).
- 132 → 140: combine PRs only if branches cannot merge separately.

## Review

- Standards: no open findings. Checklist text only; no runtime, local paths or new tooling. `loop.md` remains the stage record.
- Spec: corrected both vetoes and the conflicting gate and publication wording. Manual walkthrough: an answered scope without Go stops; inherited Go without `next` waits; eligible overlapping siblings proceed separately. No open findings.
- Risk: no open findings. Separate ownership, pre-launch checks and capacity rereads address concurrent selection. OFS 0.1 `when` is prose, not enforcement; the coordinator must perform the checks. No live dispatch trial run by this build.

## Final gate

- `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" builds/dot-dev/blueprint-draft.yaml`: exit 0, no output.
- `git diff --cached --check`: exit 0. `task ci:run`: exit 0, `✅ All CI checks passed` (also passed in commit hook). Formatting, secret scan and conventional commit checks passed.
- Main checkout `docket check`: valid, no errors; existing stale Go warnings for closed dot-oqs, dot-oj7, dot-s3c, dot-v8o and dot-w6t.

No build work remains. Coordinator owns the five decisions in `loop.md`, publication and ticket closure. No test terminals or preview started.
