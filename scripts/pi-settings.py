"""Merge the tracked Pi harness settings into ~/.pi/agent/settings.json without owning other keys.

The keys in agents/pi/settings.json (settings.mac.json on macOS) are owned here, each value outright
(the packages list is exactly what's tracked). Everything else in the live file (Pi's changelog state, unknown keys)
is kept by value. --check also notes npm installs under ~/.pi/agent/npm that the tracked
packages don't load; it never removes them.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FRAGMENT = ROOT / 'agents/pi' / ('settings.mac.json' if sys.platform == 'darwin' else 'settings.json')
AGENT = Path.home() / '.pi/agent'
SETTINGS = AGENT / 'settings.json'
NPM_MANIFEST = AGENT / 'npm/package.json'


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON keys')
    return obj


def same(left, right):
    # Compare canonical JSON so that 1 never matches true.
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def drifted(settings, owned):
    return [key for key, value in owned.items() if key not in settings or not same(settings[key], value)]


def npm_name(source):
    # npm:name@version or npm:@scope/name@version -> name or @scope/name
    spec = source.removeprefix('npm:')
    at = spec.find('@', 1)
    return spec if at < 0 else spec[:at]


def unloaded_npm(owned):
    if not NPM_MANIFEST.is_file():
        return []
    manifest = json.loads(NPM_MANIFEST.read_text(encoding='utf-8'))
    installed = manifest.get('dependencies', {}) if isinstance(manifest, dict) else {}
    loaded = {npm_name(source) for source in owned.get('packages', [])
              if isinstance(source, str) and source.startswith('npm:')}
    return sorted(name for name in installed if name not in loaded)


def save(settings):
    data = json.dumps(settings, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    fd, name = tempfile.mkstemp(dir=AGENT, prefix='.settings.', suffix='.tmp')
    temp = Path(name)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as file:
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        os.chmod(temp, 0o600)
        os.replace(temp, SETTINGS)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not AGENT.is_dir():
        print('Pi settings: skipped (~/.pi/agent not found; Pi is not installed)')
        return
    if SETTINGS.is_symlink():
        raise ValueError('refusing to replace a settings symlink')
    raw = SETTINGS.read_text(encoding='utf-8') if SETTINGS.exists() else ''
    settings = json.loads(raw.strip() or '{}', object_pairs_hook=unique_object)
    if not isinstance(settings, dict):
        raise ValueError('settings must be a JSON object')
    owned = json.loads(FRAGMENT.read_text(encoding='utf-8'), object_pairs_hook=unique_object)
    changed = drifted(settings, owned)
    if args.check:
        try:
            stray = unloaded_npm(owned)
        except (OSError, ValueError, AttributeError) as error:
            stray = []
            print(f'Pi settings: note: could not read {NPM_MANIFEST}: {error}')
        if stray:
            print(f"Pi settings: note: installed in {NPM_MANIFEST.parent} but not loaded: {', '.join(stray)}"
                  ' (prune with npm uninstall there)')
        if changed:
            raise ValueError(f"{', '.join(changed)} out of date; run task pi:settings")
        print('Pi settings: current')
        return
    if changed:
        settings.update(owned)
        save(settings)
        print(f"Pi settings: updated {', '.join(changed)} in {SETTINGS}")
    else:
        print('Pi settings: current')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError) as error:
        raise SystemExit(f'{SETTINGS}: {error}')
