#!/usr/bin/env python3
"""Check literal gh pr merge commands without running any of the supplied shell text."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REPO = r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+"
REMOTE = rf'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)({REPO})/?'
PR = rf"https://github\.com/({REPO})/pull/([1-9][0-9]*)"
APPROVAL = ("Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. "
            "Do not ask for approval.")
RUN_ALONE = ('Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid\n'
             'In the PR repository, run this command alone: '
             'gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>')


def read_json(cwd, *args):
    try:
        return json.loads(subprocess.check_output(args, cwd=cwd, stdin=subprocess.DEVNULL,
                                                  stderr=subprocess.DEVNULL, timeout=5))
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise ValueError(f"{' '.join(args)} failed or returned invalid JSON ({error}).") from error


def checkout(repo):
    import tomllib
    home = Path(os.getenv('XDG_CONFIG_HOME', ''))
    config = (home if home.is_absolute() else Path.home() / '.config') / 'docket/config.toml'
    try:
        with config.open('rb') as file:
            repos = tomllib.load(file)['repos']
        if not isinstance(repos, list):
            raise ValueError
        paths = {Path(p).expanduser() for p in repos}
        if not all(path.is_absolute() for path in paths):
            raise ValueError
        paths = {path.resolve() for path in paths}
    except (OSError, KeyError, TypeError, ValueError, RuntimeError):
        refuse(f'Could not read configured checkouts from {config} for {repo}. Check the repos list.')

    matches = []
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    for path in paths:
        if not (path / '.git').exists():
            continue
        try:
            result = subprocess.run(['git', '-C', path, 'remote', 'get-url', 'origin'], env=env,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL, timeout=3, text=True)
        except (OSError, subprocess.SubprocessError, UnicodeError):
            refuse(f'Could not check GitHub origin at {path} from {config}. Verify the remote.')
        remote = re.fullmatch(REMOTE, result.stdout.strip(), re.IGNORECASE)
        if result.returncode == 0 and remote and remote[1].lower().removesuffix('.git') == repo.lower():
            matches.append(path)
    if len(matches) != 1:
        count = 'Multiple configured checkouts' if matches else 'No configured checkout'
        refuse(f'{count} for {repo} in {config} (GitHub origin). Configure exactly one checkout.')
    return matches[0]


def require_approval(url, cwd, pin=None):
    try:
        pr = read_json(cwd, 'gh', 'pr', 'view', url, '--json', 'headRefOid,state')
    except ValueError:
        refuse(f'Could not read {url}. Check gh authentication and connectivity, then retry.')
    head = pr.get('headRefOid') if isinstance(pr, dict) else None
    if not isinstance(head, str) or not re.fullmatch('[0-9a-f]{40}', head):
        refuse(f'Invalid head for {url}. Check gh pr view and retry.')
    if pr.get('state') != 'OPEN':
        refuse(f'Cannot confirm {url} is OPEN. Check the PR state before retrying.')
    require_record(url, head, cwd)
    if pin is not None and pin != head:
        refuse(f'Wrong head pin for {url}. Use the current head {head}.')


def require_record(url, head, cwd):
    try:
        questions = read_json(cwd, 'docket', 'question', 'ls', '--json')
        if not isinstance(questions, list) or not all(isinstance(q, dict) for q in questions):
            raise ValueError('Invalid approval list.')
    except ValueError:
        refuse(f'Could not read merge approvals for {url}. Check docket in {cwd} and retry.')

    reason = 'No approval on record'
    for q in questions:
        if not (q.get('kind') == 'confirm' and q.get('status') == 'answered'
                and q.get('answer') == 'accept' and isinstance(q.get('evidence'), list)
                and url in q['evidence']):
            continue
        history = q.get('history')
        last = history[-1] if isinstance(history, list) and history else None
        if not isinstance(last, dict) or not last.get('head'):
            reason = 'No recorded head on the approval'
        elif last.get('action') != 'accept':
            reason = 'No final acceptance in the approval history'
        elif last['head'] != head:
            reason = 'The approved head differs from the current head'
        else:
            return
    refuse(f'{reason} for {url}. Checked {cwd}. The owner must approve again on the Pull requests screen.')


def target(args, cwd):
    repo = selector = pin = None
    words = iter(args)
    for word in words:
        flag, equals, value = word.partition('=')
        if flag in ('-R', '--repo') or word.startswith('-R'):
            if repo is not None:
                raise ValueError('Multiple repository flags.')
            if word.startswith('-R') and not equals and len(word) > 2:
                repo = word[2:]
            else:
                repo = value if equals else next(words, '')
            if not repo.startswith('github.com/') and os.getenv('GH_HOST', 'github.com') != 'github.com':
                raise ValueError('Specify a full github.com repository or PR URL.')
            repo = repo.removeprefix('github.com/')
            if not re.fullmatch(REPO, repo):
                raise ValueError('Unidentifiable GitHub repository.')
        elif flag == '--match-head-commit':
            if pin is not None:
                raise ValueError('Duplicate head pin. Supply exactly one.')
            pin = value if equals else next(words, '')
        elif flag == '--auto':
            raise ValueError('Remove --auto. Use an immediate pinned merge.')
        elif flag in ('-A', '--author-email', '-b', '--body', '-F', '--body-file', '-t', '--subject'):
            if not equals and next(words, None) is None:
                raise ValueError(f'Missing value for {flag}.')
        elif re.fullmatch(r'(-[dmrs]+|--(admin|delete-branch|disable-auto|merge|rebase|squash))(=(true|false))?', word):
            continue
        elif word.startswith('-') or selector is not None:
            raise ValueError('Unsupported flags or ambiguous pull request.')
        else:
            selector = word

    if not re.fullmatch('[0-9a-f]{40}', pin or ''):
        raise ValueError('Require --match-head-commit with the full 40-hex SHA.')
    match = re.fullmatch(PR, selector or '')
    if match:
        if repo and repo.lower() != match[1].lower():
            raise ValueError('Repository flag conflicts with pull request URL.')
        return selector, checkout(match[1]), pin
    if not re.fullmatch('[1-9][0-9]*', selector or ''):
        raise ValueError('Cannot identify pull request. Specify its number or GitHub URL.')
    if not repo:
        # Let gh choose the default (including GH_REPO and fork configuration), not git origin.
        result = read_json(cwd, 'gh', 'repo', 'view', '--json', 'url')
        url = result.get('url') if isinstance(result, dict) else None
        if not isinstance(url, str) or not re.fullmatch(rf'https://github\.com/{REPO}', url):
            raise ValueError('Cannot identify repository. Specify the GitHub pull request URL.')
        return f'{url}/pull/{selector}', cwd, pin
    return f'https://github.com/{repo}/pull/{selector}', checkout(repo), pin


def refuse(reason):
    sys.exit(f'{reason}\n{RUN_ALONE}\n{APPROVAL}')


def checker(command, cwd):
    # The shared shfmt walker supplies executable words, with NUL for expansions.
    ambiguous = bool(re.search(r'\b(?:GH_REPO|GH_HOST|GIT_DIR)=', command))
    leading_cd = re.match(r'''\s*cd\s+(?:"[^"]*"|'[^']*'|[^\s;&]+)\s*&&''', command)

    def check(args, shell):
        nonlocal cwd, ambiguous, leading_cd
        name, *tail = args
        if name in ('cd', 'pushd', 'popd'):
            if (name == 'cd' and leading_cd and len(tail) == 1 and not tail[0].startswith('-')
                    and re.fullmatch(r'[\w./ -]+', tail[0])):
                cwd = os.path.realpath(os.path.join(cwd, tail[0]))
            else:
                ambiguous = True
            leading_cd = None
        if os.path.basename(name) != 'gh':
            return
        words = iter(tail)
        for arg in words:
            if arg in ('-R', '--repo', '--hostname'):
                next(words, None)
            elif arg.startswith('-') or arg == 'pr':
                continue
            elif '\0' in arg:
                refuse('Use literal subcommands, e.g. gh pr merge with a PR URL.')
            else:
                break
        if 'merge' not in tail or 'pr' not in tail:
            return
        if shell:
            refuse('Run gh pr merge directly, not inside a shell string.')
        if '`' in command:
            refuse('Run gh pr merge separately without backticks.')
        pos = tail.index('pr')
        if ambiguous or any('\0' in arg for arg in tail[:pos]):
            refuse('Ambiguous repository.')
        if tail[pos:pos+2] != ['pr', 'merge']:
            refuse('Use gh pr merge with an explicit pull request.')
        if any('\0' in arg for arg in tail):
            refuse('Use literal merge arguments, not shell expansions.')
        try:
            require_approval(*target(tail[:pos] + tail[pos+2:], cwd))
        except ValueError as error:
            refuse(error)

    return check
