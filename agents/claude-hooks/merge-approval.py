#!/usr/bin/env python3
"""Check literal gh pr merge commands without running any of the supplied shell text."""
from datetime import date
import json
import link_guard
import os
from pathlib import Path
import re
import subprocess
import sys

REPO = r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+"
PR = rf"https://github\.com/({REPO})/pull/([1-9][0-9]*)"
APPROVAL = ("Only the owner can approve this PR by selecting Approve on docket's Pull requests screen. "
            "Do not ask for approval.")
RUN_ALONE = ('Get the SHA: gh pr view <number> --repo <owner/name> --json headRefOid\n'
             'In the PR repository, run this command alone: '
             'gh pr merge <number> --merge --repo <owner/name> --match-head-commit <sha>')


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('Duplicate JSON key.')
    return obj


def read_json(cwd, *args, timeout=5):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    if args[0] == 'docket':
        for key in ('XDG_CONFIG_HOME', 'XDG_DATA_HOME'):
            if not Path(env.get(key, '')).is_absolute():
                env.pop(key, None)
    try:
        output = subprocess.check_output(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, timeout=timeout)
        return json.loads(output.decode('utf-8'), object_pairs_hook=unique_object)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError) as error:
        raise ValueError(f"{' '.join(args)} failed or returned invalid JSON ({error}).") from error


def checkout(url, cwd):
    failure = f'Check docket pull checkout {url} --json and run task docket:install if outdated.'
    try:
        result = read_json(cwd, 'docket', 'pull', 'checkout', url, '--json', timeout=2)
    except ValueError:
        refuse(failure)
    if not isinstance(result, dict) or set(result) != {'checkout', 'reason'}:
        refuse(failure)
    path, reason = result['checkout'], result['reason']
    if path is None and reason in ('watch_only', 'unconfigured', 'ambiguous', 'wrong_pull', 'unavailable'):
        refuse(f'No tracked checkout for {url} ({reason}). Check docket repos and GitHub origins.')
    if reason != 'tracked' or not isinstance(path, str) or '\0' in path or not Path(path).is_absolute():
        refuse(failure)
    return Path(path)


def valid_approved_at(value):
    if value is None:
        return True
    if not isinstance(value, str) or not re.fullmatch(
            r'\d{4}-\d{2}-\d{2}[Tt](?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d+)?'
            r'(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)', value, re.ASCII):
        return False
    try:
        date.fromisoformat(value[:10])
    except ValueError:
        return False
    return True


def require_approval(url, cwd, pin):
    try:
        record = read_json(cwd, 'docket', 'pull', 'show', url, '--json')
    except ValueError:
        refuse(f'Could not read approval for {url}. Check docket pull show {url} --json in {cwd} and retry.')

    failure = f'Unexpected approval response for {url}. Check the installed docket version and PR URL.'
    if not isinstance(record, dict):
        refuse(failure)
    reason = record.get('reason')
    required = {'version', 'pull', 'head', 'approved', 'reason'}
    if reason == 'approval_carried':
        # Docket verifies the intervening clean merges; the pin still binds to the current head.
        required.add('approved_head')
        approved_head = record.get('approved_head')
        if not isinstance(approved_head, str) or not re.fullmatch('[0-9a-f]{40}', approved_head):
            refuse(failure)
    elif reason == 'blocked':
        required.add('blockers')
    if (set(record) - {'approved_at'} != required or not valid_approved_at(record.get('approved_at'))
            or type(record['version']) is not int or record['version'] != 1 or record['pull'] != url):
        refuse(failure)
    if reason == 'blocked':
        blockers = record['blockers']
        if (record['approved'] is not False or 'approved_at' not in record or record['approved_at'] is not None
                or not isinstance(blockers, list) or not blockers
                or not all(isinstance(ticket, str) and ticket.strip() and ticket.isprintable()
                           for ticket in blockers)):
            refuse(failure)
        refuse(f'{url} is blocked. Close or resolve the blocking tickets: {", ".join(blockers)}. '
               'Then retry with a fresh pin.')
    # Docket also allows records_only, type_personal, type_prototyping and approval_carried merges.
    # Upstream accepts them. Here only the owner's approval of this exact head counts.
    if record['approved'] is not True or reason != 'owner_approved':
        refuse(f'No approval on record for {url}. Wait for owner approval of the current head.')
    if record['head'] != pin:
        refuse(f'Wrong head pin for {url}. Check the current head and retry with a fresh pin.')


def target(args, cwd, pin_required=True):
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
        elif re.fullmatch(r'--(squash|rebase)(=(true|false))?|-[dmrs]*[sr][dmrs]*', word):
            raise ValueError(f'Use --merge, not {word}. Squash and rebase rewrite the pull request commits.')
        elif re.fullmatch(r'(-[dm]+|--(admin|delete-branch|disable-auto|merge))(=(true|false))?', word):
            continue
        elif word.startswith('-') or selector is not None:
            raise ValueError('Unsupported flags or ambiguous pull request.')
        else:
            selector = word

    if pin_required and not re.fullmatch('[0-9a-f]{40}', pin or ''):
        raise ValueError('Require --match-head-commit with the full 40-hex SHA.')
    match = re.fullmatch(PR, selector or '')
    if match:
        if repo and repo.lower() != match[1].lower():
            raise ValueError('Repository flag conflicts with pull request URL.')
        return selector, checkout(selector, cwd), pin
    if not re.fullmatch('[1-9][0-9]*', selector or ''):
        raise ValueError('Cannot identify pull request. Specify its number or GitHub URL.')
    if not repo:
        # Let gh choose the default (including GH_REPO and fork configuration), not git origin.
        result = read_json(cwd, 'gh', 'repo', 'view', '--json', 'url')
        url = result.get('url') if isinstance(result, dict) else None
        if not isinstance(url, str) or not re.fullmatch(rf'https://github\.com/{REPO}', url):
            raise ValueError('Cannot identify repository. Specify the GitHub pull request URL.')
        repo = url.removeprefix('https://github.com/')
    url = f'https://github.com/{repo}/pull/{selector}'
    return url, checkout(url, cwd), pin


def refuse(reason):
    sys.exit(f'{reason}\n{RUN_ALONE}\n{APPROVAL}')


def base_check(url, checkout, cwd):
    """A linked code repo merges only into its work branch. Approval is checked separately."""
    try:
        link = link_guard.code_link(checkout)
    except link_guard.Refusal as error:
        sys.exit(str(error))
    if link is None:
        return
    try:
        result = read_json(cwd, 'gh', 'pr', 'view', url, '--json', 'baseRefName')
    except ValueError:
        sys.exit(f'Could not read the base branch of {url}. Check gh pr view {url} and retry.')
    if not isinstance(result, dict) or result.get('baseRefName') != link.work_branch:
        sys.exit(link_guard.LINKED_BASE)


def checker(command, cwd, enforce=True):
    # Without the approval switch, only a linked checkout needs this walker (it still checks the base).
    if not enforce and not link_guard.links_possible():
        return None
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
            url, checkout, pin = target(tail[:pos] + tail[pos+2:], cwd, enforce)
            base_check(url, checkout, cwd)
            if enforce:
                require_approval(url, checkout, pin)
        except ValueError as error:
            refuse(error)

    return check
