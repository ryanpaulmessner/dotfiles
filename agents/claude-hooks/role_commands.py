"""Classify executable words from the shell guard's shfmt walk, never message text."""
from datetime import datetime
from functools import cache
import json
import os
from pathlib import Path
import re
import stat

from coordinator import identity, probe, terminal_info


MERGE = object()
SCRIPTS = {'launch.py': {'prepare', 'fill', 'start', 'round', 'design'},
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


def newest_file(folder, pattern):
    times = []
    for path in folder.iterdir():
        if path.match(pattern):
            info = path.stat()
            if stat.S_ISREG(info.st_mode):
                times.append(info.st_mtime_ns)
    return max(times, default=None)


def deliberate_stop(loop, address, brief):
    prefix = '- Stage log: '
    try:
        with loop.open(encoding='utf-8') as record:
            for line in record:
                if not line.startswith(prefix):
                    continue
                try:
                    row = json.loads(line[len(prefix):])
                    if (not isinstance(row, dict) or row.get('kind') != 'event' or row.get('event') != 'recovery'
                            or row.get('evidence') != f'hc kill {address}' or not isinstance(row.get('reason'), str)
                            or not row['reason'].strip()):
                        continue
                    at = row.get('at')
                    if not isinstance(at, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', at):
                        continue
                    # loop_record.py records whole UTC seconds, not the loop file's mtime.
                    if int(datetime.fromisoformat(at).timestamp()) * 1_000_000_000 > brief:
                        return True
                except (ValueError, RecursionError):
                    continue
    except FileNotFoundError:
        return False
    except (OSError, UnicodeError):
        raise SystemExit(f'Could not read deliberate stop record: {loop}.') from None
    return False


def check_build_kill(address, row):
    if row is None:
        raise SystemExit(f'Could not read Herdr terminal {address} to check whether it has reported.')
    labels = row['labels']
    if 'ticket' not in labels or labels.get('role') == 'issue-chat' or labels.get('scratch') == '1':
        return
    # Dispatch stores a multi-ticket build under the first ticket's ID.
    ticket = labels['ticket'].partition(',')[0] if isinstance(labels['ticket'], str) else ''
    try:
        cwd = Path(row['cwd'])
        terminal = row['address']
        if not cwd.is_absolute() or '/' in terminal or not re.fullmatch(r'[A-Za-z0-9][\w.-]*', ticket):
            raise ValueError
        report = Path(json.loads(probe('docket', 'doc', 'path', 'report', ticket, '--json', cwd=cwd, timeout=2))['path'])
        if not report.is_absolute():
            raise ValueError
    except (KeyError, TypeError, ValueError, RecursionError):
        raise SystemExit(f'Could not resolve the main checkout and build folder for {ticket} from Herdr terminal {address}.') from None
    folder = report.parent
    try:
        latest_report = newest_file(folder, 'report*.md')
        brief = newest_file(folder, 'brief*.md')
        if brief is None:
            raise FileNotFoundError('no brief*.md')
    except OSError:
        raise SystemExit(f'Could not read build folder or current brief for {ticket}: {folder}.') from None
    if (latest_report is not None and latest_report > brief) or deliberate_stop(folder / 'loop.md', terminal, brief):
        return
    raise SystemExit('This build has not reported yet. Wait for its [<ticket> report] message, '
                     'or stop it deliberately with a reason in loop_record.py event.')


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
        if session.role in ('owner-chat', 'conflict', 'unknown'):
            row = target(action) if isinstance(action, str) else None
            if not row or 'ticket' in row['labels']:
                if session.role == 'unknown':
                    raise SystemExit('Herdr identity unknown: lookup timed out or failed; retry the command.')
                raise SystemExit('coordinator-only: write an instruction note on the ticket instead')
        if (isinstance(action, str) and '\0' not in action and os.path.basename(args[0]) == 'hc'
                and operands(args[1:])[:1] == ['kill'] and args[-1] not in ('--help', '-h')):
            check_build_kill(action, target(action))

    return check
