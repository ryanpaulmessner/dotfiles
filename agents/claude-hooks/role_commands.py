"""Classify executable words from the shell guard's shfmt walk, never message text."""
from functools import cache
import os
import re

from coordinator import identity, terminal_info


MERGE = object()
SCRIPTS = {'launch.py': {'prepare', 'fill', 'start', 'go', 'restart', 'round', 'design'},
           'closeout.py': {'publish', 'retire', 'records', 'install', 'regate'}}


def operands(args, values=()):
    i = 0
    while i < len(args) and args[i].startswith('-'):
        option = args[i]
        i += 1
        if option == '--':
            break
        if option in values:
            i += 1
    return args[i:]


def coordinator_command(args):
    """False for ordinary commands, MERGE, True for other dispatch, or an hc target."""
    name, *rest = args
    program = os.path.basename(name)
    if program == 'uv' and rest[:1] == ['run']:
        rest = operands(rest[1:], ('--python', '--project', '--directory', '--with'))
        if not rest:
            return False
        program, rest = os.path.basename(rest[0]), rest[1:]
    if re.fullmatch(r'python[\d.]*', program):
        if rest and rest[0] in ('-c', '-m'):
            return False
        script = operands(rest, ('-W', '-X', '--check-hash-based-pycs'))
        if not script:
            return False
        program, rest = os.path.basename(script[0]), script[1:]
    help_requested = '--help' in rest or '-h' in rest
    if program not in ('hc', 'gh') and help_requested:
        return False
    if program in SCRIPTS:
        return bool(rest and rest[0] in SCRIPTS[program])
    if program == 'git':
        rest = operands(rest, ('-C', '-c', '--git-dir', '--work-tree', '--namespace', '--config-env'))
        return rest[:1] == ['push']
    if program == 'gh':
        rest = operands(rest, ('-R', '--repo', '--hostname'))
        if rest[:1] != ['pr']:
            return False
        rest = operands(rest[1:], ('-R', '--repo'))
        if rest[:1] == ['merge']:
            # A flag value such as --subject --help is not a help request.
            if help_requested:
                words = iter(rest[1:])
                for word in words:
                    if word in ('-A', '--author-email', '-b', '--body', '-F', '--body-file', '-t', '--subject'):
                        next(words, None)
                    elif word in ('-h', '--help'):
                        return False
            return MERGE
        return bool(not help_requested and rest and rest[0] in ('create', 'edit'))
    if program == 'docket':
        rest = [word for word in rest if word != '--json']
        if not rest:
            return False
        return (rest[0] in ('hold', 'release', 'close') or rest[:2] == ['step', 'create'] or
                rest[0] == 'update' and any(w.split('=', 1)[0] == '--status' for w in rest[1:]))
    if program == 'hc':
        rest = operands(rest)
        if not rest or rest[0] not in ('run', 'send', 'keys', 'kill', 'rm'):
            return False
        tail = operands(rest[1:], ('--if', '--timeout'))
        if any(flag in ('-h', '--help') for flag in rest[1:len(rest)-len(tail)]):
            return False
        if rest[0] == 'run':
            return True
        return tail[0] if tail and tail[0] else True
    return False


REQUEST_REFUSAL = ("Only the owner's chat session can file an owner request. "
                   'File the ticket normally with docket new.')


def request_source(source, tree):
    """Exclude single-quoted message values only from the expansion fallback."""
    import json
    masked = bytearray(source)

    def visit(node):
        if node.get('Type') != 'CallExpr':
            return node
        spans = [slice(a['Pos']['Offset'], a['End']['Offset']) for a in node.get('Args', [])]
        words = [source[s] for s in spans]
        for i, word in enumerate(words):
            if os.path.basename(word) not in (b'docket', b'docket-cli'):
                continue
            for j in range(i + 1, len(words)):
                note = j == i + 3 and words[i + 1] == b'note'
                separate = note or words[j - 1] in (b'--body', b'--reason', b'--ask', b'--title')
                if (separate and re.fullmatch(rb"'[^']*'", words[j]) or
                        re.fullmatch(rb"--(?:body|reason|ask|title)='[^']*'", words[j])):
                    masked[spans[j]] = b' ' * len(words[j])
            break
        return node

    json.loads(tree, object_hook=visit)
    return b'owner-request' in masked


def checker(cwd, request=False):
    # One snapshot per shell invocation, including nested calls and substitutions.
    current = cache(identity)
    target = cache(terminal_info)

    def check(args, indirect=False):
        if request and os.path.basename(args[0]) in ('docket', 'docket-cli'):
            literal = any(a.split('=', 1)[0] == '--owner-request' for a in args[1:])
            if literal or indirect:
                session = current(cwd)
                if session.role != 'owner-chat' or not session.root:
                    raise SystemExit(REQUEST_REFUSAL)
        if 'HC_TERMINAL_ID' not in os.environ:
            return
        action = coordinator_command(args)
        if not action:
            return
        session = current(cwd)
        if action is MERGE and session.scope is not None:
            raise SystemExit('Only the repo coordinator merges. Hand the approved pull request to it with a docket note.')
        if session.role not in ('owner-chat', 'conflict', 'unknown'):
            return
        if isinstance(action, str):
            row = target(action)
            if row and 'ticket' not in row['labels']:
                return
        if session.role == 'unknown':
            raise SystemExit('Herdr identity unknown: lookup timed out or failed; retry the command.')
        raise SystemExit('coordinator-only: write an instruction note on the ticket instead')

    return check
