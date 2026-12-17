# dot-ieu round 2 (from coordinator t16s)

Good work. Three findings from my probes. Probe file:
`/tmp/claude-1000/s/120252775622/scratchpad/ieu-probe.py`, run as `python3 <that file> <hook path>`.

## 1. Regression: `find ... -exec rm {} +` is now allowed

It was refused on master by the word-boundary rule. Treat find's `-exec`, `-execdir`, `-ok` and `-okdir` as
taking a command. Check every other wrapper the old rule caught that the AST walk now misses: `time`, `nice`,
`timeout`, `watch`, `parallel`, `doas`, remote strings given to ssh. List which you cover and which you
deliberately do not.

Rule of thumb: nothing refused on master by the bare-word rule may become allowed, unless the word sits inside
a quoted argument to a program that is not a wrapper.

Add a differential test over a corpus: master's verdict against yours, with every difference listed and
justified.

## 2. Too broad a refusal on zsh syntax

The agent shell is zsh. Any zsh-only syntax in a command that merely contains the two letters (as in
"confirm", "format", "perform", "terminal") now fails the bash parse and is refused. Example:
`print -l ${(f)x} # confirm`.

- On a parse failure, try the zsh dialect if the pinned shfmt has one.
- Otherwise fall back to master's word-boundary rule for that command instead of refusing outright.
- Tighten the cheap pre-filter from "contains the two letters" to a word-boundary match.

## 3. shfmt is now a runtime dependency of a fail-closed guard

Add it next to jq in the prerequisite check of `scripts/claude-hooks.py` (and in `task doctor` if it lists hook
prerequisites), with a test. Those paths are added to your scope.

## Report

`~/dev/dotfiles/builds/dot-ieu/report-r2.md`, then send the path to t16s. No push.
