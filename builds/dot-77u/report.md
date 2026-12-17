# dot-77u

Local commit `f3f0b6b2c2f7bf9272376a4c165674b43e83e44a` on `fix/dot-77u-unlisted-asks`. Clean worktree. No push or live changes.

`recorded-asks.py` directs unlisted owner chats and coordinators to the first listed checkout with `docket.toml`. It asks for the original project in the title. With no usable destination it leaves the question in chat. Missing or unreadable config keeps the local reminder. A successful plain filing in an unlisted checkout no longer counts. A literal `cd` to a listed checkout followed by filing, or a cited open question there, counts. Updated the Stop reference and ignored Bifrost state as requested.

## Evidence

Replayed Stop JSON through the real hook with temporary Git repos, transcripts, config and stub tools. `python3 agents/claude-hooks/test_recorded_asks.py -k <case>` failed first: `first_usable` got the old text instead of the path past missing and bare entries; `no_destination` blocked; `config` lost the reminder on malformed TOML during the empty-config change; `plain_filing` suppressed the reminder; `named_checkout`, `unlisted_citation` and `prefix` wrongly blocked; `slow` took 3.24s against a 2.5s limit. The listed reminder matched the original byte for byte.

Final gates with `/opt/homebrew/bin` first and heavy commands under `nice -n 19`:

- `python3 agents/claude-hooks/test_recorded_asks.py`: Ran 16 tests in 10.911s, OK.
- `task ci:hooks`: first runner timed out at 300s without a reported test failure. Full rerun with longer runner allowance: Ran 214 tests in 339.919s, OK.
- `task -C 4 ci:run`: All CI checks passed. Commit hooks also passed.
- `git diff --check` and base-to-HEAD check: exit 0, no output. Main `docket check`: valid, no errors, unrelated idle claims dot-19j and dot-rrf. Commit hook also warned on unrelated ticket metadata and claims.
- AGENTS.md reference lookup: 5/5 fresh read-only sessions identified the destination, title and chat fallback. Stopped t9m, t9n, t9p, t9q and t9r with `hc kill`; coordinator owns removal.

## Review notes

Reviewed against `efaa96623dd1524c0078beb398a1d508800baa42`.

- Standards: no outstanding findings. Tests use a disposable environment without inherited Git variables. Only the five requested files changed.
- Spec: no outstanding blockers. Tests cover both roles, unchanged listed text, once per turn, order, filing and open citations. `docket question new --help` offers no checkout switch, so the reminder uses a shell-quoted `cd`.
- Risk: `coordinator.py` keeps the dictionary API and `configured` behavior for other hooks. A direct assertion probe with disposable XDG config printed `missing/malformed/empty/listed: shared config contracts OK`. Citation probes have 350ms each and 2s total. Exhausting the budget can cause one extra reminder. Transcript matching recognizes adjacent literal directory changes, not arbitrary shell control flow. Prefix recognition depends on `question show` resolving the supplied prefix. Live records and UI were deliberately not tested.

No remaining build work. Publication stays with the coordinator.
