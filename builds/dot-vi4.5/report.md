# dot-vi4.5: Core language

Claims are marked **[V]** verified (measured here or read in a primary source this session) or **[I]** inferred.

## 1. Zig

### Release state and availability

| Version | Date | Source |
|---|---|---|
| 0.18.0-dev (master) | 2026-12-08 | [download index](https://ziglang.org/download/index.json) |
| 0.17.1 (latest stable) | 2026-11-02 | same |
| 0.17.0 | 2026-10-01 | same |
| 0.16.0 | 2026-04-13 | same |
| 0.15.2 | 2025-10-11 | same |
| 0.15.1 | 2025-08-19 | same |
| 0.14.0 | 2025-03-05 | same |

- **[V]** mise lists 0.17.1 as newest (`mise ls-remote zig`); only 0.15.2 is installed locally and no version is set.
- **[V]** Arch `extra/zig` is 0.17.1-1 (204 MiB installed, depends on `clang22 lld22 llvm22-libs`); `extra/zls` is 0.17.0-1 (`pacman -Si`).
- **[V]** Arch ships one Zig version. A project pinned to an older Zig cannot be built from the Arch package once Arch moves on.
- **[V]** Development moved from GitHub to Codeberg in November 2025 ([news index](https://ziglang.org/news/)); source is at `codeberg.org/ziglang/zig`.

### Stability and breaking-change cadence

- **[V]** No 1.0 date exists. The 0.16 roadmap still lists "Completing and stabilizing the language" as open work ([0.16.0 notes](https://ziglang.org/download/0.16.0/release-notes.html)). A mid-2027 guess circulating in secondary coverage is an author's extrapolation, not a commitment.
- **[V]** Cadence over the last four releases: gaps of about 5.5, 8 and 5.5 months. Expect a breaking release roughly twice a year. **[I]**

What each recent release broke, limited to what this tool would touch:

| Release | Breaks relevant to a file-parsing CLI |
|---|---|
| 0.15 ([notes](https://ziglang.org/download/0.15.1/release-notes.html)) **[V]** | "Writergate": generic readers/writers replaced by `std.Io.Reader`/`std.Io.Writer`; `bufferedWriter` deleted; stdout needs a caller-supplied buffer and an explicit flush. `std.ArrayList` became the unmanaged variant. `usingnamespace` and `async`/`await` removed. |
| 0.16 ([notes](https://ziglang.org/download/0.16.0/release-notes.html)) **[V]** | "All input and output functionality requires being passed an `Io` instance." `fs.Dir`/`fs.File` moved to `std.Io.Dir`/`std.Io.File`; `fs.cwd` became `std.Io.Dir.cwd`; `main` takes `std.process.Init` (args, environ, arena, gpa, io); environment variables are no longer global; `Child.run` became `std.process.run`; `@Type` removed. Dependencies now fetch into a project-local `zig-pkg` directory and packages need a `fingerprint`. |
| 0.17 ([notes](https://ziglang.org/download/0.17.0/release-notes.html)) **[V]** | Build system split into configurer and maker processes; `build_root` renamed `root`; many `add*Arg` functions renamed with a `2` suffix; package fetching moved from compiler into build system. `std.builtin` renamed `std.lang`; `OptimizeMode` tags renamed (`debug`, `safe`, `fast`, `small`); `std.fmt.allocPrint` replaced by an allocator `print` method; `ArrayList.getLast` replaced by `last()`; `DebugAllocator` deprecated for `SafeAllocator`; `@cImport` removed; `**` array multiplication removed; `@intFromEnum`/`@enumFromInt` deprecated. |

- **[V]** One 0.17 rename is a silent-behaviour trap: `containsAtLeastScalar2` swaps two parameters, so old call sites "may compile but behave incorrectly" (0.17.0 notes). Not every break is a compile error.
- **[V]** 0.18 plans include LLVM 23, removing the legacy ELF linker, and "auditing the standard library" (0.17.0 notes). More std churn is planned.

### Standard library coverage for this tool

Checked against the 0.17.1 source tree (`codeberg.org/ziglang/zig`, tag `0.17.1`, files under `lib/std/`):

- **JSON [V]** `std.json` has `Stringify.value(v, options, writer)` and `Stringify.valueAlloc`, plus `parseFromSlice` and a `Scanner`. Struct-to-JSON output works without a library. On 0.15.2 I ran a test serialising a struct with a string, a string array and a null optional; it passed.
- **Files [V]** `std.Io.Dir` has `iterate`, `walk`, `openDir(dir, io, ...)`, `readFileAlloc`, `writeFile`, `rename`, and `createFileAtomic`. Every call takes an `io` argument. Atomic write-then-rename, which the in-place frontmatter edit needs, is in std.
- **inotify [V]** `std.os.linux` has raw `inotify_init1`, `inotify_add_watch`, `inotify_rm_watch` syscalls returning `usize`. The error-typed wrappers that `std.posix` had in 0.15.2 are gone in 0.17.1 (zero matches for `inotify` in `posix.zig`). There is no cross-platform watcher in std. For a Linux-only tool the raw syscalls are enough: about 100 lines to own. **[I]**
- **Args [V]** No flag parser in std. `std.process.Args` gives iteration only. A comment in `process.zig` says a future change may let `main` take "a custom struct that contain auto-parsed CLI arguments"; that is not shipped. A subcommand-plus-flags parser must be hand-written or come from a third-party package.
- **Testing [V]** `zig test` and `std.testing` are built in; `--test-timeout` and a multi-core fuzzer arrived in 0.16. A fuzzer is directly useful for a round-trip parser. **[I]**
- **Build and cross-compile [V]** On 0.15.2, `-target aarch64-linux` and `-target x86_64-linux-musl` each produced a working-format static binary with no extra toolchain.
- **Static binaries [V]** The default Linux build does not link libc: `ldd` reports "not a dynamic executable". Sizes on 0.15.2: 2.3 MB ReleaseSafe unstripped, 9.6 KB ReleaseSmall stripped.

### YAML and frontmatter

- **[V]** `zig-yaml` (kubkon) is the main library. Its GitHub repo was archived 2026-09-05 and moved to [Codeberg](https://codeberg.org/kubkon/zig-yaml). Last commit there is 2026-09-20; `build.zig.zon` declares version 0.3.0 and minimum Zig 0.16.0. The README calls it "very much a work-in-progress" with spec tests skipped.
- **Not verified:** whether zig-yaml builds on 0.17.1. Its last commit predates the 0.17.0 release by eleven days.
- **[V]** Its `stringify` output reformats input (flow sequences change layout), so it cannot do byte-stable edits.
- **[I]** A hand-written subset parser is the right design regardless of language. The requirement is to change one value and leave every other byte alone, which means the parser must keep source spans for each key and value and splice bytes. General YAML libraries parse to a tree and re-emit. The grammar here (scalars, quoted strings, inline string arrays, null, dates) is small enough to specify completely and reject everything else.

### Package manager

- **[V]** Functional but changed in each of the last two releases (project-local `zig-pkg` and mandatory fingerprints in 0.16; moved into the build system in 0.17). There is no central registry; dependencies are URL plus hash in `build.zig.zon`.
- **[I]** With a hand-written parser, std JSON and raw inotify, the core needs zero dependencies, which sidesteps this entirely.

### Arch packaging

Read from the official PKGBUILDs for [zls](https://gitlab.archlinux.org/archlinux/packaging/packages/zls), [river](https://gitlab.archlinux.org/archlinux/packaging/packages/river) and [ghostty](https://gitlab.archlinux.org/archlinux/packaging/packages/ghostty):

- **[V]** The convention is `makedepends=(zig)`, then `DESTDIR=... zig build --release=safe -Dcpu=baseline` (or `-Doptimize=ReleaseSafe`), with `zig build test` in `check()`.
- **[V]** Dependencies must be pre-fetched as source tarballs and passed with `--system <dir>`; all three packages carry boilerplate for this. A zero-dependency project needs none of it.
- **Not verified:** the Arch wiki's Zig package guidelines page; it refused automated fetches.
- **[I]** For a personal Omarchy tool, a PKGBUILD that builds with the system `zig` ties the project to whatever Zig Arch ships. Building with a mise-pinned Zig and packaging the resulting static binary avoids that.

### How well coding agents write current Zig

- **[V]** 0.17.0 was released 2026-10-01, after this model's June 2026 knowledge cutoff; 0.16.0 landed two months before it. Anything a current model "knows" about Zig I/O is most likely the 0.15 or earlier shape. **[I]**
- **[V]** One data point: the two probe programs and one test, written from memory against 0.15.2, compiled and passed first try. That says nothing about 0.17.1, where `std.fs.cwd()`, `std.process.argsAlloc`, `std.fs.File.stdout()` and the `main` signature I used are all changed or moved.
- **[I]** The failure mode is mostly loud: wrong API names are compile errors, and the std source ships with the toolchain, so an agent can grep it. The quiet failures are the minority (the parameter-swap rename above, `@bitCast` semantics changing "without a compile error" in 0.17).
- **[V]** ZLS did not work with 0.17.0 at release (0.17.0 notes); Arch now ships zls 0.17.0. Editor tooling lags each release by weeks.

## 2. Measured probe

**Method.** Zig 0.15.2 via `mise x zig@0.15.2`, `-O ReleaseSafe`, on a Ryzen 7 9800X3D, kernel 7.3.6. Files on tmpfs, so these are warm-cache numbers. Timing harness: Python `posix_spawn` + `waitpid` with stdout to `/dev/null`, wall clock per run; the harness itself adds roughly 0.1 to 0.2 ms. Test data: generated tickets with an 11-line frontmatter block and 5 to 40 body lines, about 1.5 KB each. `readfiles` opens the directory, reads every `.md` fully, splits the frontmatter, splits each line on `:`, counts `blocked_by` entries, and prints one JSON line. It does not validate or build a graph.

| Command | Runs | Median | p95 |
|---|---|---|---|
| Zig hello (ReleaseSafe, static) | 2000 | 0.18 ms | 0.27 ms |
| Zig hello (musl target) | 2000 | 0.18 ms | 0.26 ms |
| C hello (gcc -O2, static glibc) | 2000 | 0.23 ms | 0.31 ms |
| C hello (gcc -O2, dynamic) | 2000 | 0.30 ms | 0.39 ms |
| `/usr/bin/true` | 2000 | 0.29 ms | 0.38 ms |
| Zig read + scan 300 files (455 KB) | 500 | 0.62 ms | 0.73 ms |
| Zig read + scan 3,000 files (4.5 MB) | 300 | 4.22 ms | 4.67 ms |
| `python3 -I -c 'print(1)'` | 50 | 6.06 ms | 6.48 ms |
| `erl -noshell -eval 'halt().'` (mise shim) | 20 | 82 ms | 95 ms |
| `elixir -e ':ok'` (mise shim) | 20 | 126 ms | 149 ms |
| `foreman --help` (current escript) | 10 | 276 ms | 280 ms |

- **[V]** The current tool's floor is about 275 ms before it does any work. A Zig binary reading 3,000 tickets finishes in about 4 ms, roughly 65 times faster, and 300 tickets in under 1 ms.
- **[I]** Full validation and graph construction over 3,000 nodes will add to this but should stay in single-digit milliseconds; the read loop is dominated by 3,000 `open`/`read`/`close` syscalls, about 1.4 µs per file all-in.
- **[I]** At this speed a daemon or cache is unnecessary for CLI calls. The `watch`/serve mode is justified only by push updates to views, not by latency.

Probe files are in `/tmp/claude-1000/s/164484195366/scratchpad/zig-probe` (`hello.zig`, `readfiles.zig`, `gen.py`, `bench.py`).

## 3. Alternatives

Rust and Go are not installed on this machine, so nothing here was measured. Arch ships `rust 1.100.1` and `go 1.27.4` **[V]**.

### Rust

- **Stability [V/I]** Stable language with edition-based compatibility; code written today compiles on future toolchains. This is the largest single advantage over Zig for agent-maintained code.
- **JSON [I]** `serde_json` is the de facto standard and stable.
- **YAML [V]** Unsettled. `serde_yaml` is deprecated (final version `0.9.34+deprecated`, March 2024) yet still shows about 107 M recent downloads on [crates.io](https://crates.io/crates/serde_yaml). `serde_yml` is flagged unmaintained. [`serde-saphyr`](https://crates.io/crates/serde-saphyr) is the active successor: created September 2025, already at 3.0.0 (updated 2026-12-06), about 24 M recent downloads. Three major versions in fifteen months is its own churn. None of these preserve bytes on round trip, so they do not remove the need for an owned frontmatter editor. **[I]**
- **File watching [V]** [`notify`](https://crates.io/crates/notify) 9.0.0, updated 2026-11-21, 225 M downloads. Mature.
- **Args [V]** [`clap`](https://crates.io/crates/clap) 4.6.10, updated 2026-11-24. Mature; gives help text, subcommands and shell completions for free.
- **Startup [I]** Sub-millisecond, same class as C and Zig.
- **Costs [I]** A dependency tree of dozens of crates for clap + serde + notify; slower builds; dynamic glibc by default (static needs the musl target). Arch packaging via `cargo` is well-trodden.
- **Agents [I]** Much larger training corpus and a stable API surface; the compiler catches memory and lifetime errors that Zig leaves to tests and the debug allocator.

### Go

- **Stability [I]** Go 1 compatibility promise; the most stable of the four.
- **Std [I]** `encoding/json`, `flag`, `os`, `testing` all in std; static binaries by default; trivial cross-compilation.
- **YAML [V]** `gopkg.in/yaml.v3` was archived 2025-04-01 and marked unmaintained ([repo](https://github.com/go-yaml/yaml)). The YAML organization's fork at [`go.yaml.in/yaml`](https://github.com/yaml/go-yaml) is the successor, with v4 as the active line. Same byte-stability limitation.
- **File watching [I]** `fsnotify` is the standard choice (not re-checked this session).
- **Startup [I]** Runtime initialisation typically costs around a millisecond; irrelevant against 275 ms. Binaries are a few MB.
- **Fit [I]** The pragmatic, lowest-effort choice. It is not in the house stack list, and garbage collection is harmless here but sits oddly with "systems language".

### C

- **Stability [I]** Total. Nothing will break.
- **Startup [V]** 0.23 ms static, 0.30 ms dynamic in the probe above.
- **Costs [I]** No JSON, no arg parsing beyond `getopt`, no test runner, no build system, no slices or bounds checks. Byte-level string splicing of user files is exactly where C produces memory bugs, and agents write those bugs fluently. inotify is native and trivial.
- **Fit [I]** In the house stack, but it trades Zig's churn for a permanent safety and tooling deficit. Zig gives bounds-checked slices, error unions, a leak-checking allocator, a test runner and a fuzzer for the same binary profile.

### Comparison

| | Zig 0.17 | Rust | Go | C |
|---|---|---|---|---|
| Startup vs 275 ms today | ~0.2 ms **[V]** | sub-ms **[I]** | ~1 ms **[I]** | ~0.2 ms **[V]** |
| Language/std stability | Breaks about twice a year **[V]** | Stable | Stable | Frozen |
| JSON out | std | serde_json | std | none |
| Arg parsing | hand-written | clap | std `flag` | getopt |
| inotify | raw syscalls in std | notify 9.0 | fsnotify | native |
| YAML library usable for byte-stable edits | no | no | no | no |
| Dependencies needed | 0 | dozens (transitive) | 1 to 2 | 0 |
| Memory safety | checked in safe builds, not proven | compile-time | GC | none |
| Agent knowledge currency | stale by one to two releases **[I]** | good | good | good |
| In house stack rules | yes | no | no | yes |

## 4. Recommendation

**Use Zig, pinned to 0.17.1, with zero third-party dependencies.** Fall back to Rust if the upgrade tax below is not acceptable.

Why Zig fits this tool specifically:

- The hard part, a byte-preserving frontmatter editor, must be owned code in every language. That is where Rust's and Go's ecosystems would otherwise win, and they do not.
- Everything else the core needs is in Zig's std: directory iteration, atomic file replace, JSON output, inotify syscalls, tests, fuzzing.
- A dependency-free static binary makes packaging and the Omarchy-native goal trivial.
- It is already a named house stack, and the house state-machine rule already specifies a C/Zig shape.

Why this is a judgement call and not a clear win: the user's stated priorities are robustness and long-term maintainability over development time, and on those two axes alone Rust scores higher. Zig wins on simplicity and on having no dependency tree. If the tool grows a network server, a TUI, or a general YAML need, the balance shifts to Rust.

### Risks and containment

| Risk | Containment |
|---|---|
| A Zig release breaks the build (expected about every six months) | Pin the exact version in the repo's mise config and in `build.zig.zon` `minimum_zig_version`. Upgrade deliberately, one release at a time, as its own ticket. Never build against Arch's floating `zig` package. |
| I/O API churn spreads through the codebase | One file owns every `std.Io`, `std.process` and `std.os.linux` call: read directory, read file, atomic write, stdout, args, environment, inotify. The parser, validator, graph and JSON shaping take byte slices and return data; they import nothing I/O-related. An upgrade then touches one file plus `build.zig`. |
| Agents write Zig for the wrong version | State the pinned version and the three or four changed idioms (`main(init: std.process.Init)`, `io` parameter, `std.Io.Dir`, `std.lang`) in the repo's `AGENTS.md`. Instruct agents to read the std source shipped with the toolchain before using an unfamiliar API, per the house "probe, don't guess" rule. Compile and test on every change. |
| Silent behaviour changes on upgrade | A golden corpus of real ticket files with a round-trip test: parse, re-emit, compare bytes. Add edit tests that assert only the targeted bytes change. Run the built-in fuzzer on the parser. These catch what the compiler does not. |
| Frontmatter parser accepts YAML it does not understand | Specify the subset as a grammar and reject everything outside it with a line-numbered error. Do not grow toward general YAML; do not adopt zig-yaml. |
| Memory bugs (Zig is not memory-safe) | One arena per CLI invocation, freed at exit, removes most lifetime questions. Run tests under the debug/safe allocator. Ship `ReleaseSafe`, not `ReleaseFast`; the probe numbers above are already ReleaseSafe. |
| Long-running watch mode leaks or races | Keep it a later, separate concern. When built: per-event arena reset, the daemon as an explicit state machine per the house rule, and the same pure core underneath. |
| Arch moves to a Zig the project does not support | Package a prebuilt static binary (built with the pinned mise Zig) or keep the project current within one release. A from-source PKGBUILD with `makedepends=(zig)` only works while the pin matches Arch. |
| Build-system churn (0.17 rewrote it; 0.18 continues) | Keep `build.zig` minimal: one executable, one test step, no custom steps, no dependencies. |

### Open questions for the decision

- Whether zig-yaml builds on 0.17.1 was not checked; the recommendation does not depend on it.
- No code was compiled against 0.17.1. Before committing, a half-day spike porting `readfiles.zig` to 0.17.1 would confirm the `std.Io` shape and re-measure; I expect the numbers to hold but have not shown it.
- Rust and Go timings are inferred. If the choice is close, install one in a scratch mise environment and run the same two probes.
