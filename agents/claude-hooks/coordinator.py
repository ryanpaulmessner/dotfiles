"""Session and checkout scope shared by Stop and shell hooks."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from typing import NamedTuple


class Identity(NamedTuple):
    role: str
    root: Path | None = None
    scope: str | None = None


def probe(*args, cwd=None, timeout=1):
    try:
        return subprocess.check_output(args, cwd=cwd, text=True, timeout=timeout,
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')})
    except (OSError, subprocess.SubprocessError, ValueError):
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


def terminal_info(address):
    if not address or address.startswith('-') or '\0' in address:
        return None
    try:
        row = json.loads(probe('hc', 'get', address, '--json', timeout=2))
        if isinstance(row, dict) and isinstance(row.get('labels'), dict):
            return row
    except (ValueError, RecursionError):
        pass
    return None


def checkout(cwd, *, global_session=False):
    paths = probe('git', 'rev-parse', '--path-format=absolute', '--show-toplevel',
                  '--git-dir', '--git-common-dir', cwd=cwd).splitlines()
    if len(paths) != 3:
        # A failed Git probe must not turn a linked worktree into a coordinator.
        folder = Path(cwd).resolve()
        if any((p / '.git').is_file() for p in (folder, *folder.parents)):
            return None
        return folder if global_session else None
    root, git_dir, common = map(Path, paths)
    if git_dir != common:
        return None
    return root.resolve()


def label_scope(labels):
    if 'scope' not in labels:
        return None
    scope = labels['scope']
    if not isinstance(scope, str) or not re.fullmatch(r'[A-Za-z0-9.-]+', scope):
        raise ValueError('invalid scope')
    return scope


def holder_role(rows, terminal, role, root, scope):
    holders = set()
    if not isinstance(rows, list):
        return 'unknown'
    for row in rows:
        address = row['address']
        if not isinstance(address, str) or not address:
            return 'unknown'
        if '/' in address or row['state'] == 'finished':
            continue
        cwd = Path(row['cwd'])
        if row['state'] != 'live' or not cwd.is_absolute():
            return 'unknown'
        if cwd.resolve() == root:
            holders.add(address)
    for address in holders - {terminal}:
        if role != 'coordinator':
            return 'conflict'
        peer = terminal_info(address)
        if not peer or peer.get('address') != address or peer['labels'].get('role') != role:
            return 'conflict'
        try:
            if label_scope(peer['labels']) == scope:
                return 'conflict'
        except ValueError:
            return 'conflict'
    return role if terminal in holders else 'unknown'


def identity(cwd):
    """Only outside Herdr can a folder confer a role."""
    terminal = os.getenv('HC_TERMINAL_ID')
    if terminal is None:
        root = checkout(cwd)
        return Identity('coordinator', root) if root and configured(root) else Identity('none')
    row = terminal_info(terminal)
    if not row or row.get('address') != terminal or row.get('state') != 'live':
        return Identity('unknown')
    labels = row['labels']
    role = labels.get('role')
    try:
        scope = label_scope(labels)
    except ValueError:
        return Identity('unknown')
    if 'ticket' in labels or 'scratch' in labels or role == 'build':
        return Identity('none', scope=scope)
    if 'role' in labels and not isinstance(role, str):
        return Identity('unknown')
    if role == 'global-coordinator' or (not role and docket_config().get('coordinator') == terminal):
        return Identity('global-coordinator', checkout(cwd, global_session=True), scope)
    if role not in ('coordinator', 'owner-chat'):
        return Identity('none', scope=scope)
    try:
        root = checkout(cwd)
        launch = Path(row['cwd'])
        if not launch.is_absolute():
            return Identity('unknown')
        if not root or launch.resolve() != root:
            return Identity('conflict', scope=scope)
        listing = json.loads(probe('hc', 'ls', '--label', f'role={role}', '--json', timeout=2))
        return Identity(holder_role(listing['terminals'], terminal, role, root, scope), root, scope)
    except (KeyError, ValueError, TypeError, OSError, RuntimeError):
        return Identity('unknown', scope=scope)


def stop_identity(cwd):
    role, root, _ = identity(cwd)
    if role in ('unknown', 'conflict'):
        print(f'Herdr identity {role}; skipping Stop check.', file=sys.stderr)
    return role, root
