# Review of dot-ebo at 4bdd8e7 against e5ad71f

## Standards

The diff is confined to the sensitive commit hook, its helper and tests. The fixture uses disposable repositories and synthetic settings. The helper isolates Git subprocesses and uses the existing command parser. No standards findings.

## Spec

**Important** — agents/claude-hooks/lint-approval.py lines 274–324 and 352. The helper compares the checkout setting or the last direct user.email option. It drops configuration from the environment and ignores other ways to change that setting. With a matching local email, I confirmed that Git selected a mismatched address through each of these inputs and the hook allowed all three commits.

- git --config-env=user.email=TEST_ADDRESS
- GIT_CONFIG_COUNT with a user.email key and value
- git -c include.path pointing to a fixture that sets user.email

Use the effective setting when safely known and refuse uncertain work overrides with corrective guidance. Add regression tests for each input.

## Risk

Level 4. Invoked the actual hook via a symlink with inert JSON. Missing and mismatched emails returned 2, matching returned 0 in a work main checkout and linked checkout through cd and git -C. A personal main linked under work passed. Wrong and corrected literal -c settings returned 2 and 0. The base allowed the planted mismatch. No probe disclosed an address. The three failures above can silently let a personal email through. No live configuration changed.

## Verdict

Changes required before publication. Recheck the effective email cases and both repository gates after the fix.

Coordinator verification at 4bdd8e7 passed all 189 tests in task ci:hooks, task -C 4 ci:run and git diff --check against e5ad71f. The independent failures above remain reproducible.
