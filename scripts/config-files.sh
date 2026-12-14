#!/usr/bin/env bash
# Run from the checkout root. Keep writable directories and stock refresh targets local.
set -eu
mode=${1:?expected plan, link or check}
case $mode in plan | link | check) ;; *) exit 2 ;; esac
root=$(pwd -P)/config
config=$HOME/.config
failed=0
app_backup=''

# Stage outside the watched app tree, on the same filesystem. The exchange
# leaves the previous file (including any last write) at the staging path.
backup_dir() {
  if [[ -z $app_backup ]]; then
    app_backup=$(mktemp -d "$config/herdr-backup.XXXXXXXX")
    echo "Herdr backups: $app_backup"
  fi
}

replace_app_file() {
  local source=$1 dest=$2 saved
  backup_dir
  saved=$app_backup/${dest#"$config/herdr-app/"}
  mkdir -p "${saved%/*}"
  if [[ -d /usr/share/omarchy ]]; then
    ln -s "$source" "$saved"
    mv --exchange --no-copy -T "$saved" "$dest"
  else
    # macOS mv uses rename for files on the same filesystem.
    cp -pP "$dest" "$saved"
    ln -s "$source" "$saved.new"
    mv -fh "$saved.new" "$dest"
  fi
}

# Only the two former Omarchy mod links into this checkout can be adopted.
legacy_mod() {
  local rel=${1#"$config/"}
  [[ -d /usr/share/omarchy && ($rel == herdr-app/mods/copy || $rel == herdr-app/mods/leader) && $1 -ef $root/$rel ]]
}

migrate_mods() {
  local rel dest staged
  for rel in herdr-app/mods/copy herdr-app/mods/leader; do
    dest=$config/$rel
    if [[ ! -L $dest ]] || ! legacy_mod "$dest"; then continue; fi
    backup_dir
    staged=$app_backup/${rel##*/}.mod
    cp -a "$dest/." "$staged"
    # Publish complete mod directories, never a gap or half a mod.
    ln -sfnT "$root/$rel/main.js" "$staged/main.js"
    ln -sfnT "$root/$rel/mod.json" "$staged/mod.json"
    mv --exchange --no-copy -T "$staged" "$dest"
  done
}

# Never mkdir, back up or write through an old directory link (including a mod).
manage() {
  local path=$1 source=$root/${2:-$1} kind=${3:-link} dest=$config/$1 parent backup
  if [[ $mode == plan ]]; then
    echo "$kind $path <- config/${2:-$1}"
    return
  fi
  parent=${dest%/*}
  while [[ $parent != "$config" ]]; do
    if [[ -L $parent ]] && ! { [[ $mode == preflight ]] && legacy_mod "$parent"; }; then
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
  if [[ $path == herdr-app/* && -e $dest && ! -f $dest ]]; then
    echo "Not replacing non-file $dest" >&2
    return 1
  fi
  if [[ $mode == preflight ]]; then return; fi
  mkdir -p "${dest%/*}"
  if [[ -e $dest || -L $dest ]]; then
    if [[ $path == herdr-app/* ]]; then
      replace_app_file "$source" "$dest"
      return
    fi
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

# Reject unexpected directory links before changing anything.
if [[ $mode == link ]]; then
  files preflight
  migrate_mods
fi
files "$mode"
exit "$failed"
