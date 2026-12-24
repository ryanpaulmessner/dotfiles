"""Split a shell command into words for the commit checks, leaving out text that is only data."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess

PARSER_LIMIT = 3
PUNCTUATION = ';&|()<>\n'
# These read a heredoc as text. Any other program keeps its body in the walk.
READERS = {'cat', 'tee', 'git', 'gh', 'docket', 'jq', 'python', 'python3'}
# With one of these anywhere in the command, a heredoc might be run, so every body stays in the walk.
RUNNERS = {'sh', 'bash', 'zsh', 'dash', 'ksh', 'ash', 'fish', 'eval', 'source', '.', 'ssh', 'xargs',
           'parallel', 'sudo', 'doas', 'su', 'at', 'batch', 'watch'}
SYSTEM_BINS = {'/bin', '/usr/bin', '/usr/local/bin', '/opt/homebrew/bin'}


def data_spans(source):
    """Byte ranges of comments and of heredoc bodies that no shell can run."""
    comments, bodies = [], []
    runs_text = False

    def literal(arg):
        # None for a word whose value depends on an expansion.
        if any(part['Type'] not in ('Lit', 'SglQuoted', 'DblQuoted') for part in arg['Parts']):
            return None
        raw = source[arg['Pos']['Offset']:arg['End']['Offset']].decode()
        return None if '$' in raw or '`' in raw else ''.join(shlex.split(raw))

    def visit(node):
        nonlocal runs_text
        for comment in node.get('Comments') or []:
            comments.append((comment['Pos']['Offset'], comment['End']['Offset']))
        if node.get('Type') == 'CallExpr' and node.get('Args'):
            words = [literal(arg) for arg in node['Args']]
            name = words[0]
            node['name'] = name
            runs_text |= (name is None or '/' in name and os.path.dirname(name) not in SYSTEM_BINS
                          or any(word and os.path.basename(word) in RUNNERS for word in words))
        for redirect in node.get('Redirs') or []:
            body = redirect.get('Hdoc')
            reader = os.path.basename((node.get('Cmd') or {}).get('name') or '')
            # An unquoted heredoc runs its command substitutions.
            if body and reader in READERS and '"Type": "CmdSubst"' not in json.dumps(body):
                bodies.append((body['Pos']['Offset'], redirect['End']['Offset']))
        return node

    for dialect in ('bash', 'zsh'):
        comments.clear()
        bodies.clear()
        runs_text = False
        try:
            # The hook directory lets mise and asdf find the pinned shfmt.
            tree = subprocess.check_output(['shfmt', '-ln', dialect, '--to-json'], input=source,
                                           timeout=PARSER_LIMIT, cwd=Path(__file__).resolve().parent,
                                           stderr=subprocess.DEVNULL)
            json.loads(tree, object_hook=visit)
            return comments if runs_text else comments + bodies
        except subprocess.CalledProcessError:
            continue
        except subprocess.TimeoutExpired:
            raise ValueError(f'shfmt did not answer within {PARSER_LIMIT} seconds. Try again.')
        except (OSError, KeyError, TypeError, RecursionError) as error:
            raise ValueError(f'shfmt could not read the command: {error}')
    # Stray quotes in unread text can pair up and hide a commit, so never guess.
    raise ValueError('shfmt could not read the command. Check its quotes, or run the commit separately.')


def segments(command):
    """Yield the words of each simple command. Raise ValueError when the command cannot be read."""
    if '<<' in command or '#' in command:
        source = command.encode()
        for start, end in sorted(data_spans(source), reverse=True):
            source = source[:start] + source[end:]
        command = source.decode()
    # The shell drops an unescaped backslash-newline before it splits words.
    command = re.sub(r'(?<!\\)((?:\\\\)*)\\\n', r'\1', command)
    lexer = shlex.shlex(command, posix=True, punctuation_chars=PUNCTUATION)
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    # shlex would also drop the rest of the line after a '#' inside a word.
    lexer.commenters = ''
    words = []
    for token in lexer:
        # Keep redirects such as 2>&1 and &>log inside their command.
        if re.fullmatch(f'[{PUNCTUATION}]+', token) and (re.search('[;|()\n]', token) or set(token) == {'&'}):
            if words:
                yield words
                words = []
        else:
            words.append(token)
    if words:
        yield words
