# mise version manager
# https://mise.jdx.dev
#
# Used where asdf is not installed (Omarchy ships mise). It reads the same
# .tool-versions files as asdf.
if ! command -v asdf &>/dev/null && command -v mise &>/dev/null; then
  eval "$(mise activate zsh)"
fi
