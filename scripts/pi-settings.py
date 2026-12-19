"""Merge the tracked Pi harness settings into ~/.pi/agent/settings.json without owning other keys.

The keys in agents/pi/settings.json are owned here. Everything else in the live file
(packages, Pi's changelog state, unknown keys) is kept by value.
"""
import argparse
import json
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FRAGMENT = ROOT / 'agents/pi/settings.json'
AGENT = Path.home() / '.pi/agent'
SETTINGS = AGENT / 'settings.json'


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
