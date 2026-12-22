"""Shell guard rules for Docket ticket folders that link to a separate code repo.

The local Docket config lists ticket folders. A listed folder whose committed docket.toml sets code_repo
and work_branch links the code repo it names. Repos with no link keep the guard's existing rules.
Anything that cannot be resolved refuses wherever a link could apply.
"""
from functools import cache
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tomllib
from typing import NamedTuple

PUSH_REFUSAL = ('linked code repo: a direct git push is refused. Push through closeout.py publish '
                'from the repo coordinator.')
PUBLISH_REFUSAL = 'closeout.py publish for a linked ticket folder runs only from the repo coordinator.'
LINKED_BASE = 'This linked code repo merges only into its work branch. Merge into that branch instead.'
UNKNOWN_CHECKOUT = ('cannot tell which checkout this command targets while a Docket ticket folder links '
                    'a code repo.')
CONFIG_UNREADABLE = 'Docket config is unreadable, so the guard cannot tell whether a repo is linked.'
LISTED_MISSING = 'a folder listed in the Docket config is missing or unreadable.'
FOLDER_UNREADABLE = 'the committed docket.toml of a listed ticket folder is unreadable.'
INVALID_LINK = 'a ticket folder docket.toml sets code_repo without a valid work_branch (invalid link).'
CODE_MISSING = 'a linked code repo is missing or unreadable.'
# Every git call in a run shares this limit, inside block-dangerous-shell.sh's 15-second budget.
GIT_LIMIT = 2
GIT_SLOW = (f'git did not answer within {GIT_LIMIT} seconds, so the guard could not tell whether a repo is linked. '
            'Try again once git responds.')
AMBIGUOUS = 'two ticket folders link this checkout. Fix the links so each code repo has one ticket folder.'


class Refusal(Exception):
    """The guard cannot decide. The message is the refusal."""


class Link(NamedTuple):
    folder: Path
    folder_common: str
    code_common: str
    work_branch: str


@cache
def _git_deadline():
    return time.monotonic() + GIT_LIMIT


def _remaining():
    remaining = _git_deadline() - time.monotonic()
    if remaining <= 0:
        raise Refusal(GIT_SLOW)
    return remaining


def _env():
    return {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}


def _common_dir(path):
    try:
        out = subprocess.check_output(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                                      cwd=str(path), env=_env(), stdin=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL, text=True, timeout=_remaining()).strip()
    except subprocess.TimeoutExpired as error:
        raise Refusal(GIT_SLOW) from error
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return str(Path(out).resolve()) if out else None


def _config_file():
    base = os.environ.get('XDG_CONFIG_HOME', '')
    root = Path(base) if Path(base).is_absolute() else Path.home() / '.config'
    return root / 'docket' / 'config.toml'


def _parse(text, refusal):
    try:
        return tomllib.loads(text)
    except ValueError as error:
        raise Refusal(refusal) from error


def _committed_docket(folder):
    try:
        result = subprocess.run(['git', 'cat-file', 'blob', 'HEAD:docket.toml'], cwd=str(folder), env=_env(),
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                timeout=_remaining())
    except subprocess.TimeoutExpired as error:
        raise Refusal(GIT_SLOW) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise Refusal(FOLDER_UNREADABLE) from error
    if result.returncode != 0:
        # No committed docket.toml: docket treats the folder as unlinked.
        return None
    try:
        return result.stdout.decode('utf-8')
    except UnicodeDecodeError as error:
        raise Refusal(FOLDER_UNREADABLE) from error


def _folder_link(folder):
    if not folder.is_dir():
        raise Refusal(LISTED_MISSING)
    text = _committed_docket(folder)
    if text is None:
        return None
    data = _parse(text, FOLDER_UNREADABLE)
    code = data.get('code_repo')
    if code is None:
        return None
    branch = data.get('work_branch')
    if not (isinstance(code, str) and code.strip() and isinstance(branch, str) and branch.strip()):
        raise Refusal(INVALID_LINK)
    checkout = (folder / code).resolve()
    if not checkout.is_dir():
        raise Refusal(CODE_MISSING)
    code_common = _common_dir(checkout)
    folder_common = _common_dir(folder)
    if code_common is None or folder_common is None:
        raise Refusal(CODE_MISSING)
    return Link(folder, folder_common, code_common, branch)


def links():
    """Every link the Docket config declares. Raises Refusal when any part cannot be read."""
    try:
        text = _config_file().read_text(encoding='utf-8')
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(CONFIG_UNREADABLE) from error
    repos = _parse(text, CONFIG_UNREADABLE).get('repos', [])
    if not isinstance(repos, list) or not all(isinstance(entry, str) for entry in repos):
        raise Refusal(CONFIG_UNREADABLE)
    found = []
    for entry in repos:
        folder = Path(entry).expanduser()
        if not folder.is_absolute():
            raise Refusal(CONFIG_UNREADABLE)
        link = _folder_link(folder)
        if link:
            found.append(link)
    return found


def links_possible():
    try:
        return bool(links())
    except Refusal:
        return True


def _match(directory, field):
    found = links()
    common = _common_dir(directory) if directory is not None else None
    if common is None:
        if found:
            raise Refusal(UNKNOWN_CHECKOUT)
        return None
    hits = [link for link in found if getattr(link, field) == common]
    if len(hits) > 1:
        raise Refusal(AMBIGUOUS)
    return hits[0] if hits else None


def code_link(directory):
    """The link whose code repo is this checkout, or None when unlinked."""
    return _match(Path(directory) if directory is not None else None, 'code_common')


def ticket_link(directory):
    """The link whose ticket folder is this checkout, or None when unlinked."""
    return _match(Path(directory) if directory is not None else None, 'folder_common')


def _cd(cwd, rest):
    if cwd is None or len(rest) != 1 or '\0' in rest[0] or rest[0].startswith('-'):
        return None
    return os.path.realpath(os.path.join(cwd, os.path.expanduser(rest[0])))


def _push(cwd, rest, env_assigned):
    directory, unknown, words = cwd, env_assigned, list(rest)
    while words and words[0].startswith('-'):
        flag = words.pop(0)
        if flag == '-C':
            value = words.pop(0) if words else ''
            if '\0' in value or not value or cwd is None:
                unknown = True
            else:
                directory = os.path.realpath(os.path.join(cwd, value))
        elif flag in ('-c', '--git-dir', '--work-tree', '--namespace', '--config-env'):
            # These can redirect the repository, so the target is unknown. Their values are not subcommands.
            unknown = True
            if words:
                words.pop(0)
        elif flag.startswith(('--git-dir=', '--work-tree=', '--namespace=', '--config-env=')):
            unknown = True
    if words[:1] != ['push']:
        return
    if unknown or directory is None:
        if links():
            raise Refusal(UNKNOWN_CHECKOUT)
        return
    if code_link(directory):
        raise Refusal(PUSH_REFUSAL)


def _publish(cwd):
    if cwd is None:
        if links():
            raise Refusal(UNKNOWN_CHECKOUT)
        return
    if ticket_link(cwd) is None:
        return
    import coordinator
    session = coordinator.identity(cwd)
    if session.role == 'coordinator' and session.scope is None:
        return
    raise Refusal(PUBLISH_REFUSAL)


def checker(cwd, command):
    """Return check(args, shell) for the shell walker.

    Refuses direct git pushes that resolve to a linked code repo, and closeout.py publish from a linked
    ticket folder unless the repo coordinator runs it. Commands that do not resolve refuse only when a link exists.
    """
    state = {'cwd': cwd}
    env_assigned = bool(re.search(r'\bGIT_[A-Z_]*=', command))

    def check(args, shell=False):
        if not args:
            return
        name, *rest = args
        try:
            program = os.path.basename(name)
            if name == 'cd':
                state['cwd'] = _cd(state['cwd'], rest)
            elif program == 'git':
                _push(state['cwd'], rest, env_assigned)
            elif any(os.path.basename(a) == 'closeout.py' and b == 'publish' for a, b in zip(args, args[1:])):
                # Wrappers (uv run, python, env, nice) put the script after their own options.
                _publish(state['cwd'])
        except Refusal as error:
            sys.exit(str(error))

    return check
