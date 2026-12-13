# dot-vi4.11: Rust skills and guardrails

Researched 2026-12-12. Claim marks:

- **[V]** verified today against a primary source: GitHub API, crates.io API, skills.sh pages, doc.rust-lang.org, clippy source (stable branch, version 0.1.100), or a script run here.
- **[I]** inferred or from memory, not checked.

Nothing was compiled. Rust is not installed here; stable is 1.100.1 (2026-11-25) per the channel manifest [V], matching Arch.

## 1. Rust skill sets for agents

### Survey

| Source | Adoption | Licence | Last activity | Covers | Judgement |
| --- | --- | --- | --- | --- | --- |
| [leonardomso/rust-skills](https://github.com/leonardomso/rust-skills) | 834 stars; 8.6K installs on [skills.sh](https://www.skills.sh/leonardomso/rust-skills/rust-skills) (first seen 2026-01-20) [V] | MIT [V] | 2026-11-26, v1.7.0, one contributor [V] | 268 rules in 26 categories; one index `SKILL.md` (38.7 KB) plus `rules/<id>.md` loaded on demand [V] | Best fit. Has `type-newtype-ids`, `type-newtype-validated`, `type-no-stringly`, `pat-exhaustive-enum`, `num-cast-try-from`, `lint-expect-over-allow`, `test-no-tautological`. CI compiles every "Good" example and checks `compile_fail` blocks [V]. Bus factor of one. |
| [apollographql/skills `rust-best-practices`](https://github.com/apollographql/skills) | 26.0K installs on [skills.sh](https://skills.sh/apollographql/skills/rust-best-practices), the highest Rust-specific count I found; repo 141 stars; handbook repo 174 stars [V] | MIT (skill), Apache-2.0 (handbook) [V] | Skill synced 2026-09-28 [V] | 9 chapters, about 100 KB: idioms, clippy, errors, testing, dispatch, typestate, docs, pointers [V] | Solid, company-backed prose. States "Rust 1.70+", so older idioms. Chapter 7 (typestate) is the part worth reading. |
| [actionbook/rust-skills](https://github.com/actionbook/rust-skills) | 1,748 stars; 148.5K installs summed over 38 skills, about 4K each, top one 9.8K [V] | README badge says MIT, but there is no LICENSE file and the GitHub API reports none [V] | 2026-08-23 [V] | A plugin: router, hooks, agents, MCP config, web-browsing skills, domain skills [V] | Drop. Too much machinery, unclear licence, and it overlaps house skills (router, skill creator). |
| [Microsoft Pragmatic Rust Guidelines](https://microsoft.github.io/rust-guidelines/) | 239 stars [V]; Microsoft-internal standard | MIT [V] | 2026-11-30 [V] | Agent-ready single file [`agents/all.txt`](https://microsoft.github.io/rust-guidelines/agents/all.txt) (136 KB); an AI section; a lint table in M-STATIC-VERIFICATION; M-LINT-OVERRIDE-EXPECT; M-TAUTOLOGICAL-TESTS; M-PANIC-ON-BUG [V] | The most authoritative written guidance. Library and service oriented; lints are all `warn`, with no panic bans. |
| [astral-sh/uv `AGENTS.md`](https://github.com/astral-sh/uv/blob/main/AGENTS.md) | uv has 93K stars [V] | MIT/Apache | Active | Terse rules [V]: avoid `panic!`, `unreachable!`, `.unwrap()`, unsafe and clippy ignores; prefer exhaustive `match` without `_` over `matches!`; prefer `#[expect()]` over `#[allow()]`; prefer insta snapshots | The best real-world convention file. Copy the idea, not the file. |
| [astral-sh/ruff `AGENTS.md`](https://github.com/astral-sh/ruff/blob/main/AGENTS.md) | Active | MIT | Active | Gate command `CARGO_BUILD_WARNINGS=deny cargo clippy --workspace --all-targets --all-features`; never hand-edit snapshots; file-watcher tests fail in sandboxes [V] | Useful for the gate and for watch-mode testing. |
| [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/) | 1,368 stars [V]; the official checklist | MIT/Apache | 2025-07 [V] | Library API naming, traits, docs | Stable reference; mostly about public library APIs. |
| [Rust Design Patterns](https://rust-unofficial.github.io/patterns/) | 8,962 stars [V] | MPL-2.0 [V] | 2026-12-07 [V] | Idioms, patterns, anti-patterns (newtype, clone-to-satisfy-borrow-checker) | Good background; not agent-shaped. |
| Anthropic | [anthropics/skills](https://github.com/anthropics/skills) has no Rust skill; [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) has only `rust-analyzer-lsp`, an LSP plugin with no skill [V] | Apache-2.0 | Active | Code intelligence | Worth installing once rust-analyzer exists; not guidance. |
| rust-lang | `AGENTS.md` in [rust-lang/rust](https://github.com/rust-lang/rust/blob/HEAD/AGENTS.md) and rust-clippy are LLM contribution-policy gates, not coding guidance [V] | n/a | n/a | n/a | Not applicable. |
| Others | wshobson/agents (43.5K stars) has only a `rust-pro` agent and an async skill; github/awesome-copilot (42K) has `instructions/rust.instructions.md`; huiali (52 stars), full-stack-skills (20), dawidpereira (0) [V]. awesome-cursorrules (41K, CC0) not read [I]. | mixed | mixed | generic | Skip. |

Install counts are skills-CLI telemetry and are not comparable to stars. I could not find an `AGENTS.md` at the head of openai/codex (404 on both paths tried) [V].

### Recommendation

**Nothing is truly heavily used.** For scale, anthropics/skills has 207K stars, while the largest Rust skill has 26K installs. Clippy and rustc are the only heavily used guardrails for Rust.

Take **leonardomso/rust-skills as the one primary set**, because it is the only one whose examples are mechanically checked and it tracks the current toolchain.

How it enters the catalog:

```toml
[sources.leonardomso]
repo = "https://github.com/leonardomso/rust-skills"
path = "~/dev/utils/skill-sources/leonardomso-rust-skills"
pin = "0e94a9e517cb2539bfd30694f5d785f610c27374"

[[skill]]
name = "rust"
job = "rust"
mode = "adapt"
from = ["leonardomso:SKILL.md", "leonardomso:rules/*"]
```

Why `adapt` and not `adopt`:

- **Budget.** `scripts/check.py` reports "68 skills, always-on ~2473/2500 tokens" [V, run today]. The upstream description is roughly 70 tokens [I], so it needs a one-line description or a budget raise.
- **Conflicts with the gate.** Upstream has `err-anyhow-app` and allows `expect` for invariants; the gate below denies both.
- **Size.** Trim the index to `own- err- api- type- conv- serde- pat- num- test- lint- anti- proj-`. Async, unsafe, FFI, macros, memory and performance are irrelevant here.
- **House content.** Add the bypass table from section 2 and the gate commands.

Two things to settle when filing the ticket:

- The upstream `SKILL.md` is at the repo root. I did not check how `check.py` resolves a root-level ref [I].
- Microsoft's `all.txt` is MIT and could be a second source pinned at `28f83063c12243ff21247bf19f7d746328b5c293`. I did not confirm the file exists in the repo rather than only on the generated site [I]. leonardomso already vendors a selection in `references/pragmatic-rust-guidelines.md` [V].

The house `principles` skill already merges pstack's `principle-type-system-discipline`, so the new skill should stay Rust-specific.

## 2. Bypass inventory and guards

Lint groups and names are verified against clippy 0.1.100 source and the stable rustc lint listing [V]. Their behaviour on real code is not, since nothing was compiled.

| Bypass | Guard | Notes |
| --- | --- | --- |
| `unsafe`, `mem::transmute` | `unsafe_code = "forbid"` (rustc) | Own crate only. `transmute` is an unsafe fn, so it is covered. |
| Unsafe in dependencies | `cargo geiger` (0.14.0, 2026-10-12 [V]) as a report; `cargo deny` to keep the set small | Zero is not achievable: serde_json, clap, memchr and libc all use unsafe [I]. cargo-deny does not detect unsafe. |
| `unwrap` / `expect` | `clippy::unwrap_used`, `expect_used`, `unwrap_in_result` | `allow-unwrap-in-tests` and `allow-expect-in-tests` in `clippy.toml`. Clippy treats `#[test]` fns, `#[cfg(test)]` modules and files under `tests/` as test context [V, `clippy_utils::is_in_test`]. |
| `panic!`, `todo!`, `unimplemented!`, `unreachable!` | `clippy::panic`, `todo`, `unimplemented`, `unreachable`, `panic_in_result_fn` | |
| Slice and string indexing | `clippy::indexing_slicing`, `string_slice` | Use `.get(a..b)`. This shapes the hand-written parser. |
| Arithmetic overflow | `clippy::arithmetic_side_effects`; `overflow-checks = true` in `[profile.release]` | rustc's `arithmetic_overflow` is deny-by-default but only catches constants [V]. |
| `as` casts, lossy conversions | `clippy::as_conversions`, `as_underscore`, `cast_possible_truncation`, `cast_possible_wrap`, `cast_sign_loss`, `cast_precision_loss`; rustc `trivial_casts`, `trivial_numeric_casts` | Use `From` / `TryFrom`. |
| `dyn Any`, downcasting | `disallowed-types = ["std::any::Any"]`; `clippy::coerce_container_to_any` (nursery) | `disallowed_types` checks trait refs, so `dyn Any` is caught [V source]. |
| `Box<dyn Error>`, anyhow, `String` errors | `cargo deny` bans `anyhow` and `eyre`; text check for `dyn Error`; `clippy::map_err_ignore` | No lint bans `Result<_, String>`; review. |
| `#[allow(...)]` | `clippy::allow_attributes` and `allow_attributes_without_reason` at **forbid** | See "forbid versus deny" below. |
| `let _ =`, ignored `Result` | rustc `unused_must_use = "deny"`; `clippy::let_underscore_must_use`, `let_underscore_untyped`, `unused_result_ok`, `must_use_candidate`; rustc `let_underscore_drop` | **Gaps [I]:** `_ = expr;`, `drop(expr)` and `let _unused = expr;` are not covered. Use a text check. `unused_results` (rustc, allow-by-default) is a stricter option but noisy. |
| Wildcard match arms | `clippy::wildcard_enum_match_arm`, `match_wildcard_for_single_variants`, `match_wild_err_arm` | `matches!` and `if let` also hide new variants and have no lint; uv bans them by convention. rustc's `non_exhaustive_omitted_patterns` needs a nightly feature gate [V]. Do not put `#[non_exhaustive]` on your own enums: it has no effect inside the defining crate and forces wildcards outside it. |
| `serde_json::Value`, stringly data | `disallowed-types` for `serde_json::Value` and `serde_json::Map` | Enums and newtypes are the positive rule (section 3). |
| `Default` misuse | `disallowed-methods` for `Result::unwrap_or_default`; `default_trait_access` and `field_reassign_with_default` are on via groups | Nothing bans `#[derive(Default)]` on a domain type; review. |
| `clone()` to appease the borrow checker | `clippy::redundant_clone` (nursery), `clone_on_ref_ptr`, `implicit_clone` and `assigning_clones` (pedantic) | No lint sees intent. Skill rule `own-borrow-over-clone` plus review. |
| `Rc<RefCell>`, interior mutability | `disallowed-types` for `Rc`, `RefCell`, `Cell`; `clippy::rc_buffer`, `rc_mutex` | A single-threaded CLI needs none of them. |
| `mem::forget`, `Box::leak` | `clippy::mem_forget`; `disallowed-methods` for `Box::leak` | Both are safe functions, so `unsafe_code` does not catch them. |
| Disabled tests | `clippy::ignore_without_reason`, `should_panic_without_expect`, `cfg_not_test`, `tests_outside_test_module`; rustc `unexpected_cfgs` | Add a text check for `#[ignore`, `cfg(any())` and `cfg(false)`, and a test-count baseline. |
| Tautological tests | `cargo mutants` | Microsoft's M-TAUTOLOGICAL-TESTS names this as a typical agent failure [V]. |
| Editing lint config or CI | Lint floor check and protected paths | See "Stopping config weakening". |

### forbid versus deny

- `forbid` cannot be overridden by `#[allow]` or `#[expect]`; `deny` can.
- Put the **allow lints themselves at forbid**. Otherwise `#[allow(clippy::allow_attributes)]` would switch the guard off [I, untested].
- Both lints skip attributes that come from external and proc macros [V source], so derive output should not trip them.
- Everything else is `deny`. The only escape left is `#[expect(lint, reason = "...")]`, which is greppable and warns when it stops being needed (`unfulfilled_lint_expectations`, raised to deny).
- Clippy lints run only under `cargo clippy`. `cargo build` enforces none of them.

### Cargo.toml

All 48 clippy names and 19 rustc names below resolve [V, checked by script]. `[lints.cargo]` was stabilised in 1.100 and `unused_dependencies` is a listed lint [V, Cargo book](https://doc.rust-lang.org/stable/cargo/reference/lints.html).

```toml
[package]
edition = "2024"
rust-version = "1.100"

[profile.release]
overflow-checks = true

[lints.rust]
unsafe_code = "forbid"
unstable_features = "forbid"
unused_must_use = "deny"
unexpected_cfgs = "deny"
unfulfilled_lint_expectations = "deny"
unknown_lints = "deny"
renamed_and_removed_lints = "deny"
non_ascii_idents = "deny"
let_underscore_drop = "deny"
trivial_casts = "deny"
trivial_numeric_casts = "deny"
missing_debug_implementations = "warn"
unreachable_pub = "warn"
unused_lifetimes = "warn"
unused_qualifications = "warn"
redundant_imports = "warn"
redundant_lifetimes = "warn"
single_use_lifetimes = "warn"
ambiguous_negative_literals = "warn"

[lints.cargo]
unused_dependencies = "deny"

[lints.clippy]
# Groups first (priority -1) so the single lints below override them.
all = { level = "deny", priority = -1 }
pedantic = { level = "warn", priority = -1 }
cargo = { level = "warn", priority = -1 }

# The guard on the guards: forbid cannot be overridden by allow or expect.
allow_attributes = "forbid"
allow_attributes_without_reason = "forbid"

# Panics and unfinished code.
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
todo = "deny"
unimplemented = "deny"
unreachable = "deny"
unwrap_in_result = "deny"
panic_in_result_fn = "deny"
indexing_slicing = "deny"
string_slice = "deny"
arithmetic_side_effects = "deny"
exit = "deny"
dbg_macro = "deny"
mem_forget = "deny"

# Casts and lossy conversions.
as_conversions = "deny"
as_underscore = "deny"
cast_possible_truncation = "deny"
cast_possible_wrap = "deny"
cast_sign_loss = "deny"
cast_precision_loss = "deny"
float_arithmetic = "deny"

# Discarded results and swallowed errors.
let_underscore_must_use = "deny"
let_underscore_untyped = "deny"
map_err_ignore = "deny"
unused_result_ok = "deny"
match_wild_err_arm = "deny"
must_use_candidate = "deny"

# Matches that hide new enum variants.
wildcard_enum_match_arm = "deny"
match_wildcard_for_single_variants = "deny"

# Dynamic typing and shared mutability.
coerce_container_to_any = "deny"
rc_buffer = "deny"
rc_mutex = "deny"
clone_on_ref_ptr = "deny"
redundant_clone = "warn"
fallible_impl_from = "deny"
iter_over_hash_type = "deny"

# Output goes through one module; tests stay honest.
print_stdout = "deny"
print_stderr = "deny"
ignore_without_reason = "deny"
should_panic_without_expect = "deny"
tests_outside_test_module = "deny"
cfg_not_test = "deny"

multiple_crate_versions = "allow"
```

Notes on the choices:

- `print_stdout` and `print_stderr` force all output through one module that uses `writeln!` on a locked handle and handles the `Result`. That module carries the only `#[expect]`.
- `iter_over_hash_type` keeps JSON output deterministic without banning `HashMap`.
- `clippy::exit` permits `process::exit` in `main` only [V lint docs], which suits the 0/2 exit-code contract.
- The warn-level groups become errors through `CARGO_BUILD_WARNINGS=deny` in the gate. `build.warnings` is stable since 1.97 [V].
- Microsoft's table enables the same groups at `warn` and adds about 20 style restriction lints [V]; I left those out as churn.

### clippy.toml

Keys are verified against `clippy_config/src/conf.rs` [V]. Path resolution for `Result` methods is untested [I]; clippy warns on a path it cannot resolve unless `allow-invalid` is set [V source], so the first run will tell.

```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true

disallowed-types = [
  { path = "serde_json::Value", reason = "untyped JSON; serialize a struct or enum" },
  { path = "serde_json::Map", reason = "untyped JSON; serialize a struct or enum" },
  { path = "std::any::Any", reason = "no downcasting; use an enum" },
  { path = "std::rc::Rc", reason = "no shared ownership in this tool; pass references or ids" },
  { path = "std::cell::RefCell", reason = "no interior mutability; take &mut" },
  { path = "std::cell::Cell", reason = "no interior mutability; take &mut" },
]
disallowed-methods = [
  { path = "std::boxed::Box::leak", reason = "do not leak to get 'static" },
  { path = "std::string::String::from_utf8_lossy", reason = "lossy; tickets must be valid UTF-8 or an error" },
  { path = "std::result::Result::unwrap_or_default", reason = "hides the error; match on it" },
  { path = "std::result::Result::ok", reason = "drops the error; match on it or use ?" },
  { path = "std::fs::write", reason = "use the atomic writer module" },
]
```

### rustfmt, toolchain, cargo-deny

- **rustfmt:** defaults. A `rustfmt.toml` with only `style_edition = "2024"` [I]; gate with `cargo fmt --all --check`.
- **Toolchain:** `rust-toolchain.toml` with `channel = "1.100.1"` and components `clippy`, `rustfmt`. It pins the lint set so a toolchain bump is a deliberate change. It only takes effect under rustup; Arch's system `rust` package ignores it [I].
- **cargo-deny** 0.22.3 (2026-12-03, MSRV 1.95) [V]. Section and key names are verified against the [cargo-deny book](https://embarkstudios.github.io/cargo-deny/) [V]; the values are my choice:

```toml
[advisories]
yanked = "deny"

[licenses]
allow = ["MIT", "Apache-2.0", "Unicode-3.0"]   # add "CC0-1.0" if notify is used, "ISC" if inotify

[bans]
multiple-versions = "deny"
wildcards = "deny"
deny = [
  { crate = "anyhow", reason = "typed errors only" },
  { crate = "eyre", reason = "typed errors only" },
  { crate = "serde_yaml", reason = "deprecated; the frontmatter parser is hand-written" },
  { crate = "serde_yml", reason = "the frontmatter parser is hand-written" },
]

[sources]
unknown-registry = "deny"
unknown-git = "deny"
```

### Gate commands

```sh
cargo fmt --all --check
CARGO_BUILD_WARNINGS=deny cargo clippy --all-targets --all-features --locked
INSTA_UPDATE=no cargo test --locked
cargo deny check
python3 scripts/lint_floor.py guard/lints.floor.toml Cargo.toml
scripts/guard-text.sh
```

Slower, per ticket or nightly: `cargo mutants --in-diff <diff>` (flag confirmed in the [cargo-mutants book](https://mutants.rs/in-diff.html) [V]) and a short `cargo fuzz` run.

`guard-text.sh` covers what lints cannot see. It should fail on:

- `\bunsafe\b`, `#[ignore`, `cfg(any())`, `cfg(false)`
- lines matching `^\s*_ = `
- `dyn Error`
- a `build.rs`
- `RUSTFLAGS`, `cap-lints` or `RUSTC_BOOTSTRAP` in any repo config
- a count of `#[expect(` above a committed baseline
- a test count below a committed baseline

### Stopping config weakening

Protected paths: `Cargo.toml`, `clippy.toml`, `rustfmt.toml`, `deny.toml`, `rust-toolchain.toml`, `.cargo/`, `guard/`, `scripts/`, CI workflows, and the golden corpus.

1. **Lint floor check.** This script fails if any lint is below the floor, missing, or newly set to `allow`. I ran it here: the table above passes against itself; a copy with `unwrap_used` at `warn`, `wildcard_enum_match_arm` removed and a new `allow` fails with three findings [V]. Strengthening passes.

```python
#!/usr/bin/env python3
"""Fail if Cargo.toml's [lints] is weaker than the floor. Usage: lint_floor.py FLOOR.toml Cargo.toml"""
import sys, tomllib

RANK = {"allow": 0, "warn": 1, "deny": 2, "forbid": 3}

def levels(path):
    with open(path, "rb") as f:
        doc = tomllib.load(f)
    lints = doc.get("lints") or doc.get("workspace", {}).get("lints", {})
    return {
        (tool, name): (v if isinstance(v, str) else v["level"])
        for tool, table in lints.items()
        for name, v in table.items()
    }

floor, actual = levels(sys.argv[1]), levels(sys.argv[2])
bad = []
for key, want in sorted(floor.items()):
    got = actual.get(key)
    if want == "allow":
        continue  # an allow in the floor is a permitted opt-out, not a requirement
    if got is None or RANK[got] < RANK[want]:
        bad.append(f"{key[0]}::{key[1]}: floor {want}, found {got or 'missing'}")
for key, got in sorted(actual.items()):
    if got == "allow" and floor.get(key) != "allow":
        bad.append(f"{key[0]}::{key[1]}: allow is not in the floor")
if bad:
    print("lint floor violated:\n  " + "\n  ".join(bad))
    sys.exit(1)
print(f"lint floor ok ({len(floor)} entries)")
```

2. **Root of trust outside the repo.** The floor file and scripts are in the repo, so an agent can edit them too. Your global hooks (`~/.claude/hooks/block-dangerous-shell.sh`, `block-sensitive-commit.sh`) are user-owned and already inspect staged diffs. Add a rule that refuses an agent commit whose staged diff touches a protected path. You then make those commits by hand, which is the local equivalent of CODEOWNERS.
3. **Hook coverage is partial.** `pi/house-guard` forwards only `bash` calls (`if (event.toolName !== "bash") return`) [V], so pi's edit and write tools are not hooked. A Claude Code PreToolUse hook on Edit/Write for these paths is a speed bump, not a wall. The commit-time check is the one that holds.
4. **On GitHub,** a CI job that fails when `git diff --name-only origin/main...HEAD` lists a protected path, unless you apply a label, does the same for PRs. CODEOWNERS with required review needs a second account on a solo repo [I].

## 3. What the type system can carry

The sketches below are uncompiled [I].

### What it carries

- **Ids, parse-don't-validate.** `pub struct TicketId(String)` with a private field in its own module, built only by `FromStr`, which checks the id grammar from the contract. No `From<String>`, no `Default`, and no derived `Deserialize`: a derived `Deserialize` would construct an id without validation, and the parser is hand-written anyway. Derive only `Serialize`.
- **Dates.** `struct Date(jiff::civil::Date)` whose `FromStr` first checks the exact 10-byte `YYYY-MM-DD` shape, then delegates. The date library may accept wider ISO forms than the contract allows [I].
- **Closed sets as enums.** `TicketType`, `Status`, `Kind`, `Priority` (0 to 4). With the wildcard lints on, adding a variant breaks every `match` until it is handled.
- **Invalid states unrepresentable, where the contract allows.** `parked` requires a reason and a date, so `Status::Parked { reason: NonBlank, since: Date }` fits.
- **Honest limit.** The contract says `closed` and `close_reason` are independent of `status`, and an open ticket carrying a closed date must load and round-trip. Those stay independent `Option` fields. The types must model the contract as it is, not as one would wish.
- **Status transitions.** Every transition is allowed from any state, so a typestate per status buys nothing. Write one `fn transition(from: Status, to: Status) -> Effects` with an exhaustive match for the side effects of entering and leaving `closed`. That also matches the house state-machine rule.
- **Raw versus validated.** Three plain types, not a generic `Ticket<S>` (house rule: don't over-abstract):
  - `RawTicket<'a>`: fields as borrowed slices of the file buffer.
  - `Ticket`: every field parsed.
  - `Store`: graph-validated, with every `parent` and `blocked_by` resolved and no cycles.
  - `ready`, `tree` and the printer accept only `&Store`, so they cannot run on unchecked data. A `TicketIdx` newtype that only `Store` can create makes "blocker exists" a type fact.
- **Errors.** One `thiserror` enum per layer (`ParseError`, `ValidateError`, `GraphError`, `IoError`), wrapped by a top-level enum that maps to the exit code in one exhaustive match. No anyhow. Microsoft's M-APP-ERROR permits anyhow in applications [V]; the reason to refuse it here is that the contract's error strings and exit codes are behaviour, so the variants should be typed.
- **Borrowed spans.** The contract rewrites the whole header in canonical form and never patches in place. So the useful span is the body: `RawTicket<'a> { body: &'a str }` borrowed from the original buffer. An edit builds a new `String` from the canonical printer plus that slice and skips the write when the bytes are equal. The borrow makes "the body was not touched" structural for every verb except `note`.

### What it cannot carry

- **Byte-stable round trips.** `print(parse(x)) == x` for canonical files is a property of two functions. The compiler knows nothing about it.
- **Canonical form details.** Key order, list sorting, JSON string escaping. `serde_json` and the Elixir encoder may escape some characters differently [I]; only a corpus comparison settles it.
- **Graph algorithms.** Cycle detection, the ready frontier, the sort order (priority, created, id), and the "epic cannot block its own child" rule.
- **CLI behaviour.** Exit codes, the JSON shape, alphabetical keys, error text.
- **Watch mode.** Event ordering and debouncing.

### Test kit

| Tool | Version [V] | Use |
| --- | --- | --- |
| Golden corpus plus differential test | n/a | Run both tools over the 943 real ticket files and compare `check`, `ls`, `ready`, `tree` JSON byte for byte against the existing foreman. This is the strongest evidence available and costs almost nothing. |
| `proptest` | 1.12.0 (2026-10-10) | Generate tickets, print, parse, print again: fixed point. Parse arbitrary bytes: never panics. Generate graphs: `ready` equals a naive reference; cycles are always reported. |
| `insta` | 1.49.0 (2026-10-03) | Snapshots of CLI output. Gate with `INSTA_UPDATE=no`; treat `.snap` changes as review items. `INSTA_UPDATE=auto` already refuses to write in CI [V]. |
| `assert_cmd` + `tempfile` | 2.2.2, 3.27.0 | Drive the binary against a scratch `tickets/` directory. |
| `cargo-mutants` | 27.1.0 (2026-06-02) | Find tests that pass whatever the code does. The direct answer to agent-written tautological tests. |
| `cargo-fuzz` | 0.13.2 (2026-06-09) | One target on the frontmatter parser. Needs nightly [I]. Second priority, since proptest covers most of it. |
| `cargo-nextest` | 0.9.152 | Optional faster runner. |

Not warranted:

- **miri:** it checks unsafe code, and there is none.
- **Kani** (0.68.0): bounded model checking suits small arithmetic functions. Loops over strings are a poor fit [I].

### How far this substitutes for formal verification

- Types remove whole classes of error: null, unhandled errors, unvalidated ids reaching the graph, forgotten enum variants.
- Types prove no functional property.
- Property tests, the differential corpus and mutation testing give strong evidence for the rest, but it is evidence, not proof.
- For a single-process tool of this size, with an existing implementation to compare against, that is a reasonable replacement.
- If a concurrency story appears (watch mode racing with writes and the lock file), that is where a small model from `create-formal-verification-skill` would still earn its place.

## 4. Crates

The frontmatter parser and canonical printer must be hand-written: no YAML crate preserves bytes, and `serde_yaml` is deprecated (`0.9.34+deprecated`, 2024-03-25) [V]. Versions and dates are from the crates.io API today [V].

| Crate | Version | Released | Licence | Use |
| --- | --- | --- | --- | --- |
| `clap` (derive) | 4.6.10 | 2026-11-24 | MIT/Apache | Verbs and flags. |
| `serde` | 1.0.230 | 2026-12-08 | MIT/Apache | `Serialize` derives only. |
| `serde_json` | 1.0.157 | 2026-12-07 | MIT/Apache | JSON output and the JSON strings in frontmatter. Keep `preserve_order` off; declare struct fields alphabetically to meet the contract [I]. |
| `thiserror` | 2.0.21 | 2026-09-23 | MIT/Apache | Error enums. |
| `jiff` | 1.1.1 | 2026-12-09 | Unlicense/MIT | `civil::Date` and UTC today. A 40-line hand-written date type is a fair zero-dependency alternative. |
| `notify` | 9.0.0 | 2026-11-21 | CC0-1.0 | Watch mode, with `notify-debouncer-full` 0.8.0 for editor write bursts. MSRV 1.91. |
| `inotify` | 0.11.5 | 2026-08-14 | ISC | Smaller Linux-only alternative to `notify`. |
| `proptest`, `insta`, `assert_cmd`, `tempfile` | as above | | | Dev-dependencies. |

- **Watcher choice:** take `notify` if cross-platform matters, `inotify` if dependency count matters more. Either way, put a pure `step(state, event) -> effects` function behind it and test that. ruff's `AGENTS.md` records that OS file events are not delivered in agent sandboxes [V].
- **Not needed:** `petgraph` (0.8.3, last release 2025-09 [V]); a DFS and a topological pass over about 1,000 nodes is 60 lines. `anyhow`.
- **Dev tools, not dependencies:** `cargo-deny` 0.22.3, `cargo-mutants` 27.1.0, `cargo-fuzz` 0.13.2, `cargo-geiger` 0.14.0.

## Open items

- Compile the lint table on a real project. Unverified: the forbid-level allow lints against clap and serde derive output, and the `Result` method paths in `clippy.toml`.
- Confirm that clippy misses `_ = expr;`.
- Check how `check.py` treats a source whose `SKILL.md` is at the repo root, and decide between raising the 2500-token budget and a one-line description.
- Read awesome-cursorrules' Rust rules and find the current location of the codex Rust conventions, if they matter to you.

Scratch files (may be cleared on reboot): `/tmp/claude-1000/s/164484195366/scratchpad/cfg/Cargo.lints.toml`, `/tmp/claude-1000/s/164484195366/scratchpad/cfg/clippy.toml`, `/tmp/claude-1000/s/164484195366/scratchpad/cfg/lint_floor.py`. Their contents are reproduced in full above. No report file was written.
