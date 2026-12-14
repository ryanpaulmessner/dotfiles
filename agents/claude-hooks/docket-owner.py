#!/usr/bin/env python3
"""Read a shell hook payload. Never evaluate submitted shell text. Nonzero means refuse."""
from functools import cache
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys


def config_home():
    path = Path(os.getenv('XDG_CONFIG_HOME', ''))
    return path if path.is_absolute() else Path.home() / '.config'


@cache
def common(directory):
    # Don't let a calling commit hook redirect git to its own checkout.
    result = subprocess.check_output(
        ['git', '-C', directory, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')},
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3, text=True)
    return Path(result.rstrip('\n')).resolve(strict=True)


@cache
def configured():
    import tomllib
    with (config_home() / 'docket/config.toml').open('rb') as file:
        repos = tomllib.load(file)['repos']
    if not isinstance(repos, list) or not repos:
        raise ValueError
    paths = [Path(p).expanduser() for p in repos]
    if not all(p.is_absolute() for p in paths):
        raise ValueError
    return {common(p) for p in paths}


def literal(word, cwd):
    if word.startswith('$HOME/'):
        word = '~' + word[5:]
    if not word or any(c in word for c in '$`*?{}'):
        raise ValueError
    path = Path(word).expanduser()
    if not path.is_absolute():
        if cwd is None:
            raise ValueError
        path = cwd / path
    return path.resolve()


def require_scratch(directory):
    if directory is None or common(directory) in configured():
        raise ValueError


def isolated(words, key, original, cwd):
    # Only a literal, per-command override selects another global store or socket.
    values = [w.split('=', 1)[1] for w in words if w.startswith(key + '=')]
    if len(values) != 1 or not values[0].startswith('/'):
        return False
    path = literal(values[0], cwd)
    return path.is_dir() and original and path != Path(original).resolve()


def check_targets(words, cwd, limit=False):
    require_scratch(cwd)
    for j, arg in enumerate(words):
        if arg in ('-C', '--repo', '--chdir'):
            if arg == '--repo' and limit:
                continue  # Boolean switch, not a path.
            require_scratch(literal(words[j + 1] if j + 1 < len(words) else '', cwd))
        elif arg.startswith(('--repo=', '--chdir=', '-C')):
            path = arg[2:] if arg.startswith('-C') else arg.split('=', 1)[1]
            require_scratch(literal(path, cwd))


def invocation(words, cwd):
    for i, word in enumerate(words):
        name = os.path.basename(word)
        if name in ('sh', 'bash', 'dash', 'zsh', 'ksh'):
            for j in range(i + 1, len(words) - 1):
                if re.fullmatch('-[a-zA-Z]*c[a-zA-Z]*', words[j]):
                    body = words[j + 1]
                    if re.search(r'--(?:owner|ryan)|ui\s+send\s+(?:answer|go|ungo)', body) and any(
                            a.startswith(('-C', '--chdir')) for a in words[:i]):
                        check_targets(words[:i], cwd)
                    check(body, cwd)
                    break
        if name not in ('docket', 'docket-cli', '--package=docket-cli', '-pdocket-cli'):
            continue
        args = [w for w in words[i + 1:] if w != '--json']
        if name != 'docket' and '--' in args:
            args = args[args.index('--') + 1:]
        window = len(args) >= 3 and args[:2] == ['ui', 'send'] and args[2] in ('answer', 'go', 'ungo')
        if not window and not any(re.match(r'--(?:owner|ryan)(?:=|$)', a) for a in args):
            continue
        check_targets(words, cwd, args[:1] == ['build-limit'])
        if window and not isolated(words[:i], 'XDG_RUNTIME_DIR', os.getenv('XDG_RUNTIME_DIR'), cwd):
            raise ValueError
        if args[:1] == ['build-limit'] and '--repo' not in args:
            if not isolated(words[:i], 'XDG_CONFIG_HOME', config_home(), cwd):
                raise ValueError


WRITERS = set('touch mkdir tee mv rm rmdir unlink truncate install ln dd patch ed ex vim nvim '
              'rsync sponge shred chmod chown git find apply_patch'.split())
STORE = re.compile(r'/docket/(?:go|build-limit|migrated)(?:/|$)')


def destinations(words):
    """Literal output operands. Do not mistake a protected input for a write."""
    for i, word in enumerate(words):
        if re.fullmatch(r'&?>[>|]?', word) and i + 1 < len(words):
            yield words[i + 1]
    for i, word in enumerate(words):
        name = os.path.basename(word)
        args = words[i + 1:]
        if not args:
            continue
        if name == 'cp':
            yield args[-1]
            if '-t' in args:
                yield from args
        elif name in ('sed', 'perl', 'ruby'):
            if any(re.match(r'-[a-zA-Z]*i|--in-place', a) for a in args):
                yield from args
        elif name in WRITERS:
            if name == 'git' and not {'rm', 'mv', 'restore', 'checkout', 'apply'} & set(args):
                continue
            if name == 'find' and not {'-delete', '-exec'} & set(args):
                continue
            yield from args
        elif re.match(r'python[\d.]*$', name):
            for arg in args:
                if re.search(r'write|unlink|rename|[\'\"][wax][+b]*[\'\"]', arg):
                    yield from re.findall(r'''["']([^"'\n]+)["']''', arg)


def question_record(context):
    """True if the path is in a checkout's own top-level questions folder.

    Source folders that happen to be named questions are not records. If the
    checkout cannot be found, fall back to the wider match.
    """
    if not re.search(r'/questions(/|$)', context):
        return False
    parent = Path(context).parent
    while not parent.is_dir() and parent != parent.parent:
        parent = parent.parent
    try:
        top = subprocess.check_output(
            ['git', '-C', str(parent), 'rev-parse', '--show-toplevel'],
            env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')},
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3, text=True).rstrip('\n')
    except (OSError, subprocess.SubprocessError):
        return True
    records = os.path.join(os.path.realpath(top), 'questions')
    real = os.path.realpath(context)
    return real == records or real.startswith(records + os.sep)


def writes(words, cwd):
    for word in destinations(words):
        if word.startswith('-') or not word:
            continue
        if word.startswith('of='):
            word = word[3:]
        context = os.path.normpath(word if word.startswith('/') else f'{cwd}/{word}')
        record = question_record(context)
        legacy = '/tickets/' in context and re.search(r'\bgo\b', ' '.join(words))
        if not (record or legacy or STORE.search(context) or context.endswith('/docket/config.toml')):
            continue
        path = literal(word, cwd)
        if context.endswith('/docket/config.toml'):
            if (path == (config_home() / 'docket/config.toml').resolve()
                    and re.search(r'\b(global|builds)\b', ' '.join(words))):
                raise ValueError
            continue
        # New records and their parent folders may not exist yet.
        parent = path.parent
        while not parent.is_dir() and parent != parent.parent:
            parent = parent.parent
        require_scratch(parent)


def check(command, cwd):
    command = command.replace('\\\n', '')
    plain = command.translate(str.maketrans('', '', "'\"\\"))
    if not any(key in f'{cwd}/{plain}' for key in ('docket', 'questions', 'tickets')):
        return
    # Recognize the standard common-dir idiom without running substitutions.
    command = re.sub(r'\$\(git rev-parse (?:--path-format=absolute )?--git-common-dir\)', '.git', command)
    if '<<' in command and 'python' in command:
        writes(['python', command], cwd)
    lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|()\n`<>')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    lexer.commenters = ''
    stack = []
    words = []
    try:
        tokens = list(lexer)
    except ValueError:
        if 'docket' in plain and ('--owner' in plain or '--ryan' in plain or 'ui send' in plain):
            raise
        return
    for token in [*tokens, ';']:
        if not re.fullmatch(r'[;&|()\n`]+', token):
            if '$(' in token or '`' in token:
                check(token, cwd)
            words.append(token)
            continue
        if words[:1] == ['cd']:
            try:
                cwd = literal(words[-1], cwd) if len(words) > 1 else Path.home()
            except ValueError:
                cwd = None
        for char in token:
            if char == '(':
                # Resume the surrounding invocation after a command substitution.
                stack.append((cwd, words))
                words = []
                continue
            invocation(words, cwd)
            writes(words, cwd)
            words = []
            if char == ')' and stack:
                cwd, words = stack.pop()
    if stack and ('--owner' in plain or '--ryan' in plain):
        raise ValueError


def main():
    payload = json.load(sys.stdin)
    tool = payload.get('tool_input') or {}
    try:
        check(tool.get('command') or tool.get('cmd') or '', Path(payload.get('cwd') or os.getcwd()))
    except (KeyError, ValueError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
        print('Docket: ask the owner through a docket question.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
