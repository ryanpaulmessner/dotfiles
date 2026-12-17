# dot-lb3 — Mac verification pending

Commit `c18fac87ceac32dac0f3b7c336ad3edce0ba9eca` on `fix/dot-lb3-macos-rust-install`. Only `taskfiles/rust.yml` changed. `rust:install` keeps an existing plugin, adds the configured plugin if absent, installs 1.100.1 and checks the selected compiler with a temporary `ASDF_RUST_VERSION` before setting the home default. Bump `version=1.100.1` in that task when docket needs a newer release. No plugin update needed: a named version bypasses discovery. No terminals started, push or PR. Ticket in progress for coordinator close-out.

## Why the lookup failed

[asdf InstallVersion and Latest](https://github.com/asdf-vm/asdf/blob/ab17b93dffe53d675500cb6480a18c384c527a7b/internal/versions/versions.go#L291-L330) resolve `latest` before installation. Neither plugin has `latest-stable`, so asdf takes `list-all`, excludes prereleases and requires a numeric start for a bare query. Zero surviving candidates gives exactly `no latest version found`. An old but nonempty numeric list alone would select an old release, not produce this error.

- The task's [community list-all](https://github.com/asdf-community/asdf-rust/blob/bb9de4503b55fd290fcc95f55df1b439d4d1513c/bin/list-all) parses a GitHub Rust tags response with grep/sed. Its [installer](https://github.com/asdf-community/asdf-rust/blob/bb9de4503b55fd290fcc95f55df1b439d4d1513c/bin/install) downloads a versioned archive, not rustup. With pipefail a failed grep can instead return a callback error.
- [asdf's registry](https://github.com/asdf-vm/asdf-plugins/blob/master/plugins/rust) points to code-lever. Its [installer](https://github.com/code-lever/asdf-rust/blob/6b521d15017696e8faf1c6bc4be789656e538ea3/bin/install) passes the version to rustup, matching the Mac observation. Its [list-all](https://github.com/code-lever/asdf-rust/blob/6b521d15017696e8faf1c6bc4be789656e538ea3/bin/list-all) prints `nightly beta stable` plus numeric names parsed from GitHub. A rate-limit response or unexpected JSON formatting can leave just those three words, all rejected. Authentication is optional. The Mac's actual plugin revision and response are unknown; no specific API failure is proven. The tags endpoint via gh here included 1.100.1.

## Standards

Reviewed `e7fbbe81c892d50ec73bb98578525922b3e91257...HEAD`. Fixed dprint indentation before commit. No open findings. Focused yamllint, dprint, ShellCheck on rendered shell and diff whitespace checks passed.

## Spec

No open code findings. `task --dry rust:install` showed two `latest` arguments before and none after. The one pin exceeds docket's 1.100 floor. `Taskfile.dist.yml:57` exposes this on demand; neither `dot:install` nor `dot:sync` calls it. Their asdf tasks use `.tool-versions`, which has no Rust entry. No changes to mise, tools or cache. No taskfile installer test seam found.

## Risk

No open code findings. The explicit task will replace even a newer home default with the pin. Ran the dry-run shell under `/bin/sh` with a fake asdf function, not the install task. Existing and absent plugin cases exited 0 and called `set -u rust 1.100.1`; failed install, missing compiler and wrong compiler each exited 1 without calling set. This matters because code-lever runs another function after rustup and can mask an installer failure. Actual Mac plugin/shim behavior remains unverified.

## Final gate

`task ci:run` via lefthook commit-msg under nice 19: exit 0, nine suites OK, `✅ All CI checks passed`, `✔️ ci (10.83 seconds)`. Main checkout `docket check`: valid, unrelated dot-la3 warning. Pre-commit also passed with unrelated missing-Go warnings for dot-6el, dot-om7 and dot-ttt.

## Try it

Nothing was verified on macOS. From the Mac dotfiles checkout containing this commit, expect no latest lookup, `asdf current rust` showing 1.100.1 from the home `.tool-versions`, and `rustc 1.100.1`. This changes the home Rust default.

```sh
task rust:install && asdf current rust && rustc --version
```
