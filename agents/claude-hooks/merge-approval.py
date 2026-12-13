#!/usr/bin/env python3
"""Check literal gh pr merge commands without running any of the supplied shell text."""
import json
import os
import re
import shlex
import subprocess
import sys

REPO = r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+"
PR = rf"https://github\.com/({REPO})/pull/([1-9][0-9]*)"
ASK = ("Ask in the command's repo: docket question new --ticket TICKET --kind confirm "
       "--title 'Merge PR?' --ask 'Merge this pull request?' --recommend yes --evidence ")


def read_json(cwd, *args):
    try:
        return json.loads(subprocess.check_output(args, cwd=cwd, stdin=subprocess.DEVNULL,
                                                  stderr=subprocess.DEVNULL, timeout=5))
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise ValueError(f"{' '.join(args)} failed or returned invalid JSON ({error}).") from error


def require_approval(url, cwd):
    try:
        questions = read_json(cwd, 'docket', 'question', 'ls', '--json')
        if not isinstance(questions, list) or not all(isinstance(q, dict) for q in questions):
            raise ValueError('Invalid docket question list.')
        # Mirror docket_core Question::approves: never match free text or history.
        for q in questions:
            if (q.get('kind') == 'confirm' and q.get('status') == 'answered'
                    and q.get('answer') == 'accept' and isinstance(q.get('evidence'), list)
                    and url in q['evidence']):
                return
        raise ValueError(f'No accepted confirm question for {url}.')
    except ValueError as error:
        sys.exit(f'{error}\n{ASK}{url}')


def target(args, cwd):
    repo = selector = None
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
        elif flag in ('-A', '--author-email', '-b', '--body', '-F', '--body-file',
                      '--match-head-commit', '-t', '--subject'):
            if not equals and next(words, None) is None:
                raise ValueError(f'Missing value for {flag}.')
        elif re.fullmatch(r'(-[dmrs]+|--(admin|auto|delete-branch|disable-auto|merge|rebase|squash))(=(true|false))?', word):
            continue
        elif word.startswith('-') or selector is not None:
            raise ValueError('Unsupported flags or ambiguous pull request.')
        else:
            selector = word

    match = re.fullmatch(PR, selector or '')
    if match:
        if repo and repo.lower() != match[1].lower():
            raise ValueError('Repository flag conflicts with pull request URL.')
        return selector
    if not re.fullmatch('[1-9][0-9]*', selector or ''):
        raise ValueError('Cannot identify pull request. Specify its number or GitHub URL.')
    if not repo:
        # Let gh choose the default (including GH_REPO and fork configuration), not git origin.
        result = read_json(cwd, 'gh', 'repo', 'view', '--json', 'url')
        url = result.get('url') if isinstance(result, dict) else None
        if not isinstance(url, str) or not re.fullmatch(rf'https://github\.com/{REPO}', url):
            raise ValueError('Cannot identify repository. Specify the GitHub pull request URL.')
        return f'{url}/pull/{selector}'
    return f'https://github.com/{repo}/pull/{selector}'


def check(command, cwd):
    # Keep newlines as command boundaries, including multiple merges in one tool call.
    command = command.replace('\\\n', '')
    if not re.search(r'\bgh\b', command) or not re.search(r'\bpr\b', command):
        return
    if '`' in command:
        raise ValueError('Run the merge separately without backticks.')
    lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|()\n')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    lexer.commenters = ''
    segment = []
    for offset, token in enumerate([*lexer, ';']):
        if not re.fullmatch(r'[;&|()\n]+', token):
            segment.append(token)
            continue
        words, segment = segment, []
        if not words:
            continue
        if (offset == 2 and words[0] == 'cd' and len(words) == 2 and token == '&&'
                and re.fullmatch(r'[\w./ -]+', words[1]) and not words[1].startswith('-')):
            cwd = os.path.realpath(os.path.join(cwd, words[1]))
            continue
        if any(w in ('cd', 'pushd', 'popd') or w.startswith(('GH_REPO=', 'GH_HOST=', 'GIT_DIR=')) for w in words):
            raise ValueError('Ambiguous repository. Run the merge separately in its repo.')
        for i, word in enumerate(words):
            if re.search(r'\bgh\s+pr\s+merge\b', word):
                raise ValueError('Run the merge directly, not inside a shell string.')
            if os.path.basename(word) != 'gh':
                continue
            tail = words[i+1:]
            if 'merge' not in tail or 'pr' not in tail:
                continue
            pos = tail.index('pr')
            if tail[pos:pos+2] != ['pr', 'merge']:
                raise ValueError('Use gh pr merge with an explicit pull request.')
            if any('$' in arg for arg in tail):
                raise ValueError('Use literal merge arguments, not shell expansions.')
            require_approval(target(tail[:pos] + tail[pos+2:], cwd), cwd)


payload = json.load(sys.stdin)
tool = payload['tool_input']
try:
    check(tool.get('command') or tool['cmd'], payload.get('cwd') or os.getcwd())
except ValueError as error:
    sys.exit(f'{error}\n{ASK}PR_URL')
