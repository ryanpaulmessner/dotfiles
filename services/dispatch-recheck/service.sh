#!/usr/bin/env bash
# Install or check the dispatch recheck watcher as a user service.
# Usage: service.sh install|doctor. systemd on Omarchy, launchd on macOS.
set -eu

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
name=dispatch-recheck
label=dotfiles.$name
recheck=$HOME/.agents/skills/dispatch/scripts/recheck.py
unit_dir=${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user
agent=$HOME/Library/LaunchAgents/$label.plist
enable_hint='task dot:dispatch-recheck-enable'

platform() {
  if [[ $(uname -s) == Darwin ]]; then
    echo launchd
  elif [[ -d /usr/share/omarchy ]]; then
    echo systemd
  else
    echo unsupported
  fi
}

require_recheck() {
  if [[ ! -f $recheck ]]; then
    echo "Refusing: $recheck is missing. Install the skills repo's dispatch skill first, then rerun $enable_hint." >&2
    exit 1
  fi
}

install_systemd() {
  install -Dm644 -t "$unit_dir" "$here/$name.service"
  systemctl --user daemon-reload
  systemctl --user enable "$name.service"
  # Restart so a rerun picks up a changed unit or script.
  systemctl --user restart "$name.service"
  echo "Enabled $name.service. Check: systemctl --user status $name.service"
}

# launchd starts agents with a minimal PATH; recheck.py needs docket and hc.
agent_path() {
  local dirs=() tool found dir joined=''
  for tool in docket hc; do
    # A version-manager shim runs through its manager, so its directory never goes first.
    if found=$(command -v "$tool") && [[ $found != */shims/* ]]; then
      dirs+=("$(dirname "$found")")
    fi
  done
  dirs+=("$HOME/.cargo/bin" "$HOME/.local/bin" /opt/homebrew/bin /usr/local/bin
    "${ASDF_DATA_DIR:-$HOME/.asdf}/shims" /usr/bin /bin /usr/sbin /sbin)
  for dir in "${dirs[@]}"; do
    [[ ":$joined:" == *":$dir:"* ]] || joined=${joined:+$joined:}$dir
  done
  echo "$joined"
}

install_launchd() {
  local python domain target
  # Same Python 3.14 lookup as the Claude hooks: python3.14 (Homebrew) first.
  if ! python=$("$here/../../agents/claude-hooks/hook-python.sh" --resolve 2>/dev/null); then
    echo "Refusing: Python 3.14 not found. Run: brew install python@3.14" >&2
    exit 1
  fi
  python=$(command -v "$python")
  mkdir -p "$(dirname "$agent")" "$HOME/Library/Logs"
  "$python" -I - "$here/$name.plist" "$agent" "$python" "$HOME" "$(agent_path)" <<'PY'
import os, plistlib, sys
template, out, python, home, path = sys.argv[1:]
values = {'@PYTHON@': python, '@HOME@': home, '@PATH@': path}
def render(item):
    if isinstance(item, str):
        for key, value in values.items():
            item = item.replace(key, value)
        return item
    if isinstance(item, list):
        return [render(value) for value in item]
    if isinstance(item, dict):
        return {key: render(value) for key, value in item.items()}
    return item
with open(template, 'rb') as source:
    agent = render(plistlib.load(source))
temporary = out + '.tmp'
with open(temporary, 'wb') as target:
    plistlib.dump(agent, target, sort_keys=False)
os.chmod(temporary, 0o644)
os.replace(temporary, out)
PY
  if command -v plutil >/dev/null; then
    plutil -lint "$agent" >/dev/null
  fi
  domain=gui/$(id -u)
  target=$domain/$label
  if launchctl print "$target" >/dev/null 2>&1; then
    launchctl bootout "$target"
    # bootout returns before launchd forgets the job; bootstrap fails until it has.
    for _ in 1 2 3 4 5 6 7 8 9 10; do
      launchctl print "$target" >/dev/null 2>&1 || break
      sleep 0.5
    done
  fi
  launchctl enable "$target"
  launchctl bootstrap "$domain" "$agent"
  echo "Loaded $label. Check: launchctl list $label"
}

doctor_systemd() {
  local active enabled
  if [[ ! -f $unit_dir/$name.service ]]; then
    echo "  ⚠️  $name.service not installed (run '$enable_hint')"
    return 0
  fi
  active=$(systemctl --user is-active "$name.service" 2>/dev/null) || true
  enabled=$(systemctl --user is-enabled "$name.service" 2>/dev/null) || true
  if [[ $active == active && $enabled == enabled ]]; then
    echo "  ✅ $name.service is enabled and running"
    return 0
  fi
  echo "  ❌ $name.service is ${active:-unknown} and ${enabled:-unknown}." \
    "Check: systemctl --user status $name.service, then rerun '$enable_hint'"
  return 1
}

doctor_launchd() {
  local listing pid
  if [[ ! -f $agent ]]; then
    echo "  ⚠️  $label not installed (run '$enable_hint')"
    return 0
  fi
  if ! listing=$(launchctl list "$label" 2>/dev/null); then
    echo "  ❌ $label is installed but not loaded (run '$enable_hint')"
    return 1
  fi
  pid=$(grep -E '"PID" = [0-9]+;' <<<"$listing" | grep -oE '[0-9]+') || true
  if [[ -n $pid ]]; then
    echo "  ✅ $label is running (PID $pid)"
    return 0
  fi
  echo "  ❌ $label is loaded but not running. Check: ~/Library/Logs/$name.log, then rerun '$enable_hint'"
  return 1
}

case ${1:-} in
  install)
    case $(platform) in
      systemd)
        require_recheck
        install_systemd
        ;;
      launchd)
        require_recheck
        install_launchd
        ;;
      *)
        echo 'Refusing: the recheck service supports Omarchy and macOS only.' >&2
        exit 1
        ;;
    esac
    ;;
  doctor)
    case $(platform) in
      systemd) doctor_systemd ;;
      launchd) doctor_launchd ;;
      *) echo '  ⚠️  Recheck service: unsupported platform, skipped' ;;
    esac
    ;;
  *)
    echo "Usage: $0 install|doctor" >&2
    exit 2
    ;;
esac
