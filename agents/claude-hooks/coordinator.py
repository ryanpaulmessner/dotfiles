"""Session and checkout scope shared by Claude Stop hooks."""
import json
import os
from pathlib import Path
import subprocess
import tomllib


def probe(*args, cwd=None, timeout=1):
    try:
        return subprocess.check_output(args, cwd=cwd, text=True, timeout=timeout,
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')})
    except (OSError, subprocess.SubprocessError):
        return ''


def docket_config():
    config = Path(os.getenv('XDG_CONFIG_HOME', ''))
    if not config.is_absolute():
        config = Path.home() / '.config'
    try:
        with (config / 'docket/config.toml').open('rb') as file:
            return tomllib.load(file)
    except (OSError, ValueError):
        return {}


def configured(root):
    try:
        repos = docket_config().get('repos')
        if not isinstance(repos, list):
            return False
        paths = (Path(p).expanduser() for p in repos)
        return any(p.is_absolute() and p.resolve() == root for p in paths)
    except (OSError, ValueError, TypeError, RuntimeError):
        return False


def terminal_labels():
    terminal = os.getenv('HC_TERMINAL_ID')
    if terminal:
        try:
            value = json.loads(probe('hc', 'get', terminal)).get('labels')
            if isinstance(value, dict):
                return value
        except (ValueError, AttributeError):
            pass
    return {}


def coordinator_root(cwd, labels, *, global_session=False):
    if 'ticket' in labels or labels.get('role') == 'build':
        return None
    role = labels.get('role') == 'coordinator' or global_session
    paths = probe('git', 'rev-parse', '--path-format=absolute', '--show-toplevel',
                  '--git-dir', '--git-common-dir', cwd=cwd).splitlines()
    if len(paths) != 3:
        # A failed Git probe must not turn a linked worktree into a coordinator.
        folder = Path(cwd).resolve()
        if any((p / '.git').is_file() for p in (folder, *folder.parents)):
            return None
        return folder if role else None
    root, git_dir, common = map(Path, paths)
    if git_dir != common:
        return None
    return root if role or configured(root) else None
