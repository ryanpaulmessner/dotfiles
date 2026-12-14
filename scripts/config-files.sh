#!/usr/bin/env bash
# Run from the checkout root. Keep writable directories and stock refresh targets local.
set -eu
mode=${1:?expected plan, link or check}
case $mode in plan | link | check) ;; *) exit 2 ;; esac
root=$(pwd -P)/config
config=$HOME/.config
failed=0

# Never mkdir, back up or write through an old directory link (including a mod).
manage() {
  local path=$1 source=$root/${2:-$1} kind=${3:-link} dest=$config/$1 parent backup
  if [[ $mode == plan ]]; then
    echo "$kind $path <- config/${2:-$1}"
    return
  fi
  parent=${dest%/*}
  while [[ $parent != "$config" ]]; do
    if [[ -L $parent ]]; then
      echo "Migrate directory link $parent first (see docs/config-links.md)" >&2
      return 1
    fi
    parent=${parent%/*}
  done
  if [[ ! -f $source ]]; then
    echo "Missing source: $source" >&2
    return 1
  fi
  if [[ $kind == link && -L $dest && $dest -ef $source ]]; then
    return
  fi
  if [[ $kind == copy && ! -L $dest && -f $dest && ! $dest -ef $source ]] && cmp -s "$source" "$dest"; then
    return
  fi
  if [[ $mode == check ]]; then
    echo "Missing or changed $kind: $dest" >&2
    failed=1
    return
  fi
  if [[ $path == herdr-app/* && -S $config/herdr-app/herdr-app.sock ]]; then
    echo 'Close Herdr before linking its config.' >&2
    return 1
  fi
  if [[ $mode == preflight ]]; then return; fi
  mkdir -p "${dest%/*}"
  if [[ -e $dest || -L $dest ]]; then
    backup=$dest.bak.$(date +%Y%m%d%H%M%S)
    if [[ -e $backup || -L $backup || (-d $dest && ! -L $dest) ]]; then
      echo "Cannot safely back up $dest" >&2
      return 1
    fi
    mv "$dest" "$backup"
    echo "Saved $backup"
  fi
  if [[ $kind == link ]]; then
    ln -s "$source" "$dest"
  else
    cp "$source" "$dest"
  fi
}

# A skip cannot retire an old directory link. Don't leave an unsafe layout unnoticed.
for tool in herdr-core herdr; do
  if [[ $tool == herdr && ! -d /usr/share/omarchy ]]; then continue; fi
  if [[ $mode == plan ]]; then
    echo "skip $tool"
  elif [[ -L $config/$tool ]]; then
    echo "Migrate directory link $config/$tool first (see docs/config-links.md)" >&2
    exit 1
  fi
done

# No globs over runtime state. Only Git's app files belong in the link plan.
app_files=$(git -c core.quotePath=false ls-files -- config/herdr-app)
if [[ -z $app_files ]]; then
  echo 'No tracked Herdr app files; run from the dotfiles checkout.' >&2
  exit 1
fi
files() {
  local mode=$1 file
  while IFS= read -r file; do
    manage "${file#config/}"
  done <<<"$app_files"
  manage ghostty/house.conf
  if [[ -d /usr/share/omarchy ]]; then
    # omarchy-refresh-config uses cp -f, which follows even a file symlink.
    manage ghostty/config ghostty/config copy
    manage tmux/dotfiles.conf tmux/tmux.conf
    manage tmux/tmux.conf tmux/omarchy.conf copy
  else
    manage ghostty/config
    manage tmux/tmux.conf
  fi
}

# Detect old directory links and an open app before swapping any files.
if [[ $mode == link ]]; then files preflight; fi
files "$mode"
exit "$failed"
