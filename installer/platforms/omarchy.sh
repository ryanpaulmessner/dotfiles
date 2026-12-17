#!/bin/bash

set -e # Exit on error

# Function to display error messages
error() {
  echo "❌ ERROR: $1" >&2
  echo "💡 $2" >&2
  exit 1
}

# Install the packages Omarchy does not ship (zsh, Task, ...).
# Omarchy already provides git, tmux, Neovim, mise and most of the CLI tools.

# Task is required to run the package installation from taskfiles/pacman.yml
if ! command -v task &>/dev/null; then
  echo 'Task not installed, installing...'
  if ! omarchy pkg add go-task; then
    error "Failed to install Task" \
      "Try: omarchy pkg add go-task"
  fi
  # Arch names the binary go-task; the Taskfiles and docs call it task
  mkdir -p ~/.local/bin
  ln -sf "$(command -v go-task)" ~/.local/bin/task
  export PATH="$HOME/.local/bin:$PATH"

  echo "✅ Task installed successfully"
fi

echo "Installing Omarchy packages via Task..."
if ! task pacman:sync; then
  error "Failed to install Omarchy packages via Task" \
    "Check taskfiles/pacman.yml for issues. Try running 'task pacman:sync' manually."
fi

# Ghostty (installed above) is the terminal these dotfiles configure
omarchy default terminal ghostty

echo "✅ Omarchy bootstrap complete"
