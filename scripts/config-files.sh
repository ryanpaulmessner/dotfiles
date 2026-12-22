#!/usr/bin/env bash
# Run from the checkout root. Keep writable directories and stock refresh targets local.
set -eu
action=${1:?expected plan, migrate, link or check}
case $action in plan | migrate | link | check) ;; *) exit 2 ;; esac
root=$(pwd -P)/config
config=$HOME/.config
failed=0
changes=0
backup=''

stop() {
  echo "$1" >&2
  exit 1
}

if [[ $action == migrate ]]; then
  [[ -d /usr/share/omarchy ]] || stop 'This migration is for Omarchy only.'
  set -E
  trap 'stop "Migration stopped at ${dest:-$config}; keep any printed backups and report this path."' ERR
fi

# Create one private backup directory only when a replacement is needed.
backup_dir() {
  if [[ -z $backup ]]; then
    backup=$(mktemp -d "$config/config-links.XXXXXXXX")
    echo "Backups: $backup"
  fi
}

# Only adopt known old links to this checkout, never arbitrary user symlinks.
legacy_dir() {
  local rel=${1#"$config/"}
  [[ -d $1 && $1 -ef $root/$rel ]] || return 1
  case $rel in
    herdr-app/mods/copy | herdr-app/mods/leader) return 0 ;;
    ghostty | tmux) [[ $action == migrate ]] ;;
    *) return 1 ;;
  esac
}

inspect_dirs() {
  local rel dest
  for rel in herdr-app herdr-app/mods herdr-core herdr ghostty tmux herdr-app/mods/copy herdr-app/mods/leader; do
    dest=$config/$rel
    if [[ -L $dest ]]; then
      if [[ $rel == herdr && $(realpath -m "$dest") == "$root/herdr" ]]; then
        echo 'Found the retired herdr link; I will save it outside the app.'
      elif legacy_dir "$dest"; then
        echo "Found the old $rel link; I will swap it for a real directory."
      else
        stop "Unexpected link at $dest; please report it before migrating."
      fi
      changes=1
    elif [[ -e $dest && ! -d $dest ]]; then
      stop "Unexpected file at $dest; a directory is required."
    fi
  done
}

migrate_dirs() {
  local rel dest staged
  if [[ $action == migrate && -L $config/herdr ]]; then
    backup_dir
    mv -T "$config/herdr" "$backup/herdr.link"
  fi
  for rel in ghostty tmux herdr-app/mods/copy herdr-app/mods/leader; do
    dest=$config/$rel
    if [[ ! -L $dest ]] || ! legacy_dir "$dest"; then continue; fi
    backup_dir
    case $rel in
      ghostty | tmux)
        # Keep a snapshot as well as the link: its target is a changing checkout.
        staged=$backup/$rel.link
        cp -a "$dest/." "$backup/$rel.snapshot"
        cp -a "$backup/$rel.snapshot" "$staged"
        ;;
      herdr-app/mods/*)
        staged=$backup/${rel##*/}.mod
        cp -a "$dest/." "$staged"
        ln -sfn "$root/$rel/main.js" "$staged/main.js"
        ln -sfn "$root/$rel/mod.json" "$staged/mod.json"
        ;;
    esac
    if [[ -d /usr/share/omarchy ]]; then
      # Either the old link or a complete directory is visible, never a gap.
      mv --exchange --no-copy -T "$staged" "$dest"
    else
      # macOS mv has no exchange. Put the old link back if the directory can't take its place.
      mv "$dest" "$backup/${rel##*/}.link"
      mv "$staged" "$dest" || {
        mv "$backup/${rel##*/}.link" "$dest"
        stop "Could not replace $dest; the old link is back."
      }
    fi
  done
}

identical_copy() {
  # Reject links back into the checkout, including through a parent directory.
  [[ $(realpath -m "${2%/*}") == "${2%/*}" && ! -L $1 && ! -L $2 && ! $1 -ef $2 ]] || return 1
  if [[ -d $1 && -d $2 ]]; then
    diff -qr --no-dereference -- "$1" "$2" >/dev/null
  else
    [[ -f $1 && -f $2 ]] && cmp -s "$1" "$2"
  fi
}

move_leftovers() {
  local path rel dest saved
  # Include ignored state. Git lists nested plugin checkouts as single directories.
  # Keep backup and changes in this shell, and propagate a failed Git listing.
  shopt -s lastpipe
  set -o pipefail
  git ls-files --others -z -- config/ghostty/ config/tmux/ config/herdr-app/mods/{copy,leader}/ \
    | while IFS= read -r -d '' path; do
      path=${path%/}
      rel=${path#config/}
      dest=$config/$rel
      identical_copy "$path" "$dest" || stop "Kept $path: cannot verify an independent identical copy at $dest."
      backup_dir
      saved=$backup/leftovers/$rel
      mkdir -p "${saved%/*}"
      mv --no-copy -T "$path" "$saved"
      echo "Moved $path to $saved"
      changes=1
    done
}

install_file() {
  if [[ $1 == link ]]; then
    ln -s "$2" "$3"
  else
    cp "$2" "$3"
  fi
}

manage() {
  local path=$1 source=$root/${2:-$1} kind=${3:-link} dest=$config/$1 parent saved
  if [[ $mode == plan ]]; then
    echo "$kind $path <- config/${2:-$1}"
    return
  fi
  # macOS refreshes no stock files, so a whole-folder ghostty or tmux link to this checkout already works.
  if [[ ! -d /usr/share/omarchy && $path =~ ^(ghostty|tmux)/ && -L $config/${path%%/*} && $dest -ef $source ]]; then
    return
  fi
  parent=${dest%/*}
  while [[ $parent != "$config" ]]; do
    if [[ -L $parent ]] && ! { [[ $mode == preflight ]] && legacy_dir "$parent"; }; then
      stop "Migrate directory link $parent first (see docs/config-links.md)."
    fi
    parent=${parent%/*}
  done
  [[ -f $source ]] || stop "Missing source file: $source."
  if [[ $kind == link && -L $dest && $dest -ef $source ]]; then
    return
  fi
  if [[ $kind == copy && ! -L $dest && -f $dest && ! $dest -ef $source ]] && cmp -s "$source" "$dest"; then
    return
  fi
  if [[ $mode == check ]]; then
    if [[ $action == migrate ]]; then stop "Verification failed for $dest; please keep the backups."; fi
    echo "Missing or changed $kind: $dest" >&2
    failed=1
    return
  fi
  if [[ -e $dest && ! -f $dest ]]; then
    stop "Unexpected non-file at $dest; it cannot be replaced safely."
  fi
  if [[ $mode == preflight ]]; then
    if [[ $action == migrate ]]; then
      echo "Will $kind $path from config/${2:-$1}."
      changes=1
    fi
    return
  fi
  mkdir -p "${dest%/*}"
  if [[ ! -e $dest && ! -L $dest ]]; then
    install_file "$kind" "$source" "$dest"
    return
  fi
  backup_dir
  saved=$backup/$path
  mkdir -p "${saved%/*}"
  if [[ -d /usr/share/omarchy ]]; then
    # The exchange leaves the previous file (including any last write) in backup.
    install_file "$kind" "$source" "$saved"
    mv --exchange --no-copy -T "$saved" "$dest"
  else
    # macOS mv uses rename for files on the same filesystem.
    cp -pP "$dest" "$saved"
    install_file "$kind" "$source" "$saved.new"
    mv -fh "$saved.new" "$dest"
  fi
}

# No globs over runtime state. Only Git's app files belong in the link plan.
app_files=$(git -c core.quotePath=false ls-files -- config/herdr-app)
[[ -n $app_files ]] || stop 'No tracked Herdr app files; run from the dotfiles checkout.'
files() {
  local mode=$1 file
  while IFS= read -r file; do
    file=${file#config/}
    # name.mac.json replaces name.json on macOS and is never linked under its own name.
    if [[ $file == *.mac.json ]]; then
      continue
    elif [[ ! -d /usr/share/omarchy && -f $root/${file%.json}.mac.json ]]; then
      manage "$file" "${file%.json}.mac.json"
    else
      manage "$file"
    fi
  done <<<"$app_files"
  manage ghostty/house.conf
  if [[ -d /usr/share/omarchy ]]; then
    # omarchy-refresh-config uses cp -f, which follows even a file symlink.
    manage ghostty/config ghostty/config copy
    manage tmux/dotfiles.conf tmux/tmux.conf
    manage tmux/tmux.conf tmux/omarchy.conf copy
  else
    manage ghostty/config
    manage ghostty/mac.conf
    manage tmux/tmux.conf
  fi
}

if [[ $action == migrate ]]; then
  inspect_dirs
else
  for tool in herdr-core herdr; do
    if [[ $action == plan ]]; then
      echo "skip $tool"
    elif [[ -L $config/$tool ]]; then
      stop "Migrate directory link $config/$tool first (see docs/config-links.md)."
    fi
  done
fi

case $action in
  link | migrate)
    files preflight
    migrate_dirs
    files link
    if [[ $action == migrate ]]; then
      files check
      move_leftovers
      if [[ $changes == 0 ]]; then
        echo 'Everything matches; nothing to do.'
      else
        echo 'Herdr, Ghostty and tmux files verified.'
      fi
    fi
    ;;
  *) files "$action" ;;
esac
exit "$failed"
