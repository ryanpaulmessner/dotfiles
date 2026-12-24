"""Install or check the dotfiles Claude Code hooks without owning other settings."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

AGENTS = Path(__file__).resolve().parents[1] / 'agents'
SETTINGS = Path.home() / '.claude/settings.json'


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON keys')
    return obj


def merge(hooks, fragment, directory):
    # Own exact command strings, not whole matcher groups or script basenames.
    commands = {hook['command'] for groups in fragment.values()
                for group in groups for hook in group['hooks']}
    # Retire the three pre-launcher commands on re-registration.
    if directory == 'hooks':
        commands.update(f'python3 -I "$HOME/.claude/hooks/{script}.py"'
                        for script in ('block-file-write', 'recorded-asks', 'stalled-go'))
    changed = []
    for event in dict.fromkeys([*hooks, *fragment]):
        groups = hooks.get(event, [])
        if not isinstance(groups, list):
            raise ValueError(f'invalid groups for {event}')
        result = []
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get('hooks'), list):
                raise ValueError(f'invalid hook group for {event}')
            kept = []
            for hook in group['hooks']:
                if not isinstance(hook, dict):
                    raise ValueError(f'invalid hook for {event}')
                if hook.get('type') != 'command' or hook.get('command') not in commands:
                    kept.append(hook)
            if kept or not group['hooks']:
                result.append(dict(group, hooks=kept))
        result.extend(fragment.get(event, []))
        if result != groups:
            hooks[event] = result
            changed.append(event)
    return changed


def save(path, data):
    file = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(data.encode('utf-8'))
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    probe = subprocess.run([AGENTS / 'claude-hooks/hook-python.sh', '--resolve'],
                           stdout=subprocess.DEVNULL)
    if probe.returncode:
        raise SystemExit(probe.returncode)
    if SETTINGS.is_symlink():
        raise ValueError('refusing to replace a settings symlink')
    raw = SETTINGS.read_text(encoding='utf-8') if SETTINGS.exists() else ''
    settings = json.loads(raw.strip() or '{}', object_pairs_hook=unique_object)
    if not isinstance(settings, dict) or not isinstance(settings.setdefault('hooks', {}), dict):
        raise ValueError('settings and hooks must be JSON objects')
    fragment = json.loads((AGENTS / 'claude-hooks.json').read_text())['hooks']
    # A separate link opts a machine with its own policies into both sets.
    # Never claim commands from the local directory in this mode.
    hooks = SETTINGS.parent / 'hooks'
    if hooks.is_dir() and not hooks.is_symlink():
        hooks = SETTINGS.parent / 'docket-hooks'
        for groups in fragment.values():
            for group in groups:
                for hook in group['hooks']:
                    hook['command'] = hook['command'].replace('$HOME/.claude/hooks/', '$HOME/.claude/docket-hooks/')
    changed = merge(settings['hooks'], fragment, hooks.name)
    if changed and args.check:
        raise ValueError(f"{', '.join(changed)} out of date; run task claude:hooks")

    # A broken registration would block shell commands or file edits. Check the link first.
    if not hooks.is_symlink() or hooks.resolve() != (AGENTS / 'claude-hooks').resolve():
        raise ValueError(f'link ~/.claude/{hooks.name} to this checkout’s agents/claude-hooks first')
    for tool in ('jq', 'shfmt'):
        if not shutil.which(tool):
            raise ValueError(f'install {tool} first')
    for name in ('block-dangerous-shell.sh', 'block-sensitive-commit.sh', 'block-file-write.py',
                 'recorded-asks.py', 'stalled-go.py', 'coordinator.py', 'docket-owner.py', 'role_commands.py',
                 'branch-ticket.py', 'merge-approval.py', 'lint-approval.py', 'commit_words.py', 'link_guard.py'):
        script = hooks / name
        mode = os.R_OK | os.X_OK if name.endswith('.sh') else os.R_OK
        if not script.is_file() or not os.access(script, mode):
            raise ValueError(f'cannot run {script}')
    if changed:
        save(SETTINGS, json.dumps(settings, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
        print(f"Claude hooks: updated {', '.join(changed)} in {SETTINGS}")
    else:
        print('Claude hooks: current')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError) as error:
        raise SystemExit(f'{SETTINGS}: {error}')
