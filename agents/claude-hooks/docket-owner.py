#!/usr/bin/env python3
"""Read a shell hook payload. Never evaluate submitted shell text. Nonzero means refuse."""
import ast
from functools import cache
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

# Both start through mise shims, which a loaded machine can delay by seconds. Waits only time
# out to refuse, so they are generous but leave room in the 15-second hook budget for git,
# branch-ticket.py and the shell wrapper: one docket query, one parser limit per run.
PATHS_LIMIT = 4
PARSER_LIMIT = 3
# Every git lookup in a run shares this limit. rev-parse answers in milliseconds, so the limit
# only ends a hang, and a run with several targets cannot add up to the hook's timeout.
GIT_LIMIT = 2


def config_home():
    path = Path(os.getenv('XDG_CONFIG_HOME', ''))
    return path if path.is_absolute() else Path.home() / '.config'


class QueryFailure(ValueError):
    def __init__(self):
        super().__init__('Check docket guard paths --json and run task docket:install if outdated.')


class GitTimeout(QueryFailure):
    # A QueryFailure, so block-file-write.py shows the message; main() keeps the exit status apart.
    def __init__(self):
        ValueError.__init__(self, f'git did not answer within {GIT_LIMIT} seconds, so the guard could not tell '
                                  'whether this path is a docket record. Try again once git responds.')


@cache
def git_deadline():
    return time.monotonic() + GIT_LIMIT


def git(directory, *args):
    remaining = git_deadline() - time.monotonic()
    if remaining <= 0:
        raise GitTimeout
    try:
        # Don't let a calling commit hook redirect git to its own checkout.
        return subprocess.check_output(
            ['git', '-C', str(directory), *args],
            env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')},
            stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=remaining, text=True).rstrip('\n')
    except subprocess.TimeoutExpired:
        raise GitTimeout from None


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise QueryFailure
    return result


# Built-in protections: the whole list when the query fails, and added to every live answer,
# so an older docket's shorter inventory is accepted but cannot grant access.
MINIMUM = {
    'git_common': {'docket/approvals', 'docket/go', 'docket/hold', 'docket/jev', 'docket/build-limit', 'docket/migrated',
                   'docket/kept', 'docket/questions', 'docket/review', 'docket/steps', 'docket/work-branch'},
    'checkout': {'questions', 'steps'},
    'data': {'approvals', 'signed-approval', 'pulls', 'remote', 'requests.json', 'sent-back', 'records'},
    'owner_flags': {'--owner', '--ryan'}, 'owner_commands': {'build-limit', 'capacity order', 'capacity set', 'work-branch'},
    'owner_ui_send': {'answer', 'go', 'ungo'},
}


PROJECT_CONFIG_FILES = {'projects': 'projects.toml', 'projects_local': 'projects.local.toml'}


GUARD_PATHS_KEYS = {*MINIMUM, 'config', 'data_root', *PROJECT_CONFIG_FILES}
CONTRACT_VERSION = 1


def unknown_guard_paths_keys(keys):
    return set(keys) - GUARD_PATHS_KEYS


def declaration_path():
    return Path.home() / '.config/docket/consumer-contract/guard-hook.json'


def declare_contract(contract):
    from tempfile import NamedTemporaryFile
    keys = contract.get('guard_paths_keys') if isinstance(contract, dict) else None
    if (not isinstance(keys, list) or not keys
            or any(not isinstance(key, str) or not key for key in keys)):
        raise ValueError('Docket consumer contract has no valid guard_paths_keys list')
    unknown = unknown_guard_paths_keys(keys)
    if unknown:
        raise ValueError(f'Guard hook does not understand Docket guard_paths_keys: {", ".join(sorted(unknown))}')
    version = contract.get('version')
    if type(version) is not int or version != CONTRACT_VERSION:
        raise ValueError(f'Guard hook supports Docket consumer contract v{CONTRACT_VERSION}, not {version!r}')

    path = declaration_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(f'{{"version":{version}}}\n')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path


def docket_checkout():
    return Path(os.getenv('DOCKET_DIR') or Path.home() / 'dev/utils/docket')


def read_contract():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    source = 'docket contract --json'
    try:
        raw = subprocess.check_output(['docket', 'contract', '--json'], env=env, stdin=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL, timeout=PATHS_LIMIT)
    except (OSError, subprocess.SubprocessError):
        source = docket_checkout() / 'crates/docket-core/src/consumer_contract.json'
        try:
            raw = source.read_bytes()
        except OSError as error:
            raise ValueError(f'Cannot read docket contract --json or the checkout contract: {error}') from error
    try:
        return json.loads(raw, object_pairs_hook=unique_object)
    except (ValueError, RecursionError) as error:
        raise ValueError(f'Invalid Docket consumer contract from {source}') from error


def check_declaration():
    path = declaration_path()
    try:
        if path.is_file():
            with path.open('rb') as file:
                raw = file.read(257)
            if len(raw) <= 256:
                fields = json.loads(raw.decode('utf-8'), object_pairs_hook=tuple)
                if (isinstance(fields, tuple) and len(fields) == 1 and fields[0][0] == 'version'
                        and type(fields[0][1]) is int and fields[0][1] == CONTRACT_VERSION):
                    return
    except (OSError, ValueError, RecursionError):
        pass
    raise ValueError(f'Missing or mismatched Docket guard hook declaration at {path} '
                     f'(expected v{CONTRACT_VERSION}; run task docket:declare-guard)')


def contract_command(mode):
    from shutil import which

    try:
        if mode == '--check-contract':
            if which('docket') is None:
                print('  Skipping Docket guard hook declaration check: docket is not on PATH')
                return 0
            check_declaration()
            print(f'  ✅ Docket guard hook declares consumer contract v{CONTRACT_VERSION}')
        else:
            if which('docket') is None and not docket_checkout().is_dir():
                print('Skipping Docket guard hook declaration: docket is not on PATH and the checkout is missing')
                return 0
            path = declare_contract(read_contract())
            print(f'Declared Docket guard hook consumer contract v{CONTRACT_VERSION}: {path}')
    except (OSError, ValueError) as error:
        print(f'Docket: {error}', file=sys.stderr)
        return 1
    return 0


def project_config_paths(config):
    return {key: config.parent / name for key, name in PROJECT_CONFIG_FILES.items()}


@cache
def inventory():
    # Cache the outcome, not an exception: nested commands must not retry a timeout.
    try:
        return read_inventory()
    except QueryFailure:
        return None


@cache
def facts():
    result = inventory()
    if result is not None:
        return result
    print('Docket: guard paths unavailable; using built-in protections.', file=sys.stderr)
    config = config_home() / 'docket/config.toml'
    return dict(MINIMUM, config=config, data_root=data_home() / 'docket', **project_config_paths(config))


def read_inventory():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(XDG_CONFIG_HOME=str(config_home()), XDG_DATA_HOME=str(data_home()))
    try:
        raw = subprocess.check_output(['docket', 'guard', 'paths', '--json'], env=env,
                                      stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=PATHS_LIMIT)
    except (OSError, subprocess.SubprocessError) as error:
        raise QueryFailure from error
    try:
        result = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)
    except (ValueError, RecursionError) as error:
        raise QueryFailure from error
    if not isinstance(result, dict):
        raise QueryFailure
    keys = GUARD_PATHS_KEYS - (PROJECT_CONFIG_FILES.keys() - result.keys())
    expected = {'config': config_home() / 'docket/config.toml', 'data_root': data_home() / 'docket'}
    # Docket that keeps owner records under the data root renames git_common to legacy_git_common.
    if set(result) == keys - {'git_common'} | {'legacy_git_common', 'owner_records', 'owner_record_names'}:
        result['git_common'] = result.pop('legacy_git_common')
        name_list(result.pop('owner_record_names'), NAME)
        expected['owner_records'] = expected['data_root'] / 'records'
    elif set(result) != keys:
        raise QueryFailure
    # Older docket versions do not list project settings. New ones must name the same files.
    projects = project_config_paths(expected['config'])
    for key, path in projects.items():
        result.setdefault(key, str(path))
    for key, path in (expected | projects).items():
        if result[key] != str(path):
            raise QueryFailure
        result[key] = path
    # Data's built-in 'records' entry protects everything under owner_records.
    result.pop('owner_records', None)
    for key, minimum in MINIMUM.items():
        pattern = {'owner_commands': r'[\w-]+(?: [\w-]+)*', 'owner_flags': r'--[\w-]+',
                   'owner_ui_send': r'[\w-]+'}.get(key, NAME)
        result[key] = name_list(result[key], pattern) | minimum
    return result


NAME = r'[\w.-]+(?:/[\w.-]+)*'


def name_list(values, pattern):
    if not isinstance(values, list) or any(
            not isinstance(v, str) or not re.fullmatch(pattern, v) or {'.', '..'} & set(v.split('/'))
            for v in values):
        raise QueryFailure
    return set(values)


def alternatives(names):
    return '(?:' + '|'.join(map(re.escape, names)) + ')'


@cache
def store_name():
    # Approval paths have a stricter, root-aware rule, even in scratch repos.
    return alternatives(facts()['git_common'] - {'docket/approvals'})


def store(context):
    return re.search(rf'/{store_name()}(?:/|$)', context)


def owner_text(text):
    return any(flag in text for flag in facts()['owner_flags'])


@cache
def common(directory):
    return Path(git(directory, 'rev-parse', '--path-format=absolute', '--git-common-dir')).resolve(strict=True)


@cache
def configured():
    import tomllib
    with facts()['config'].open('rb') as file:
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


DOCKET = {'docket', 'docket-cli', '--package=docket-cli', '-pdocket-cli'}


def docket_operand(prefix):
    """Only exempt clear operands. An unknown wrapper may execute its argument."""
    if not prefix:
        return False
    program = os.path.basename(prefix[0])
    if program == 'command' and len(prefix) > 1 and prefix[1] in ('-v', '-V'):
        return True
    if program == 'hc' and prefix[-1] == '--cwd':
        return True
    if program == 'timeout' and len(prefix) > 2 and not prefix[1].startswith('-'):
        program = os.path.basename(prefix[2])
    if 'cargo' in prefix:
        cargo = prefix[prefix.index('cargo') + 1:]
        return bool(cargo and cargo[0] in ('build', 'check', 'test', 'clippy', 'fmt', 'install', 'mutants', 'tree'))
    if program in ('find', 'fd', 'rg'):
        return not set(prefix).intersection({'-exec', '-execdir', '-x', '-X', '--exec', '--pre'})
    return program in ('cd', 'pushd', 'ls', 'cat', 'echo', 'printf', 'test', '[', 'which', 'type',
                       'grep', 'git', 'gh', 'cp', 'mv', 'mkdir', 'touch', 'ln', 'rm', 'tee', 'stat',
                       'readlink', 'realpath', 'pgrep', 'coredumpctl', 'chmod')


@cache
def check_ambiguous(command):
    # On outage only, separate executable words from comments, heredoc prose and
    # redirects. Keep the normal token walk for owner flags and destinations.
    source = command.encode()

    def visit(node):
        if node.get('Type') == 'CallExpr':
            words = []
            for arg in node.get('Args', []):
                raw = source[arg['Pos']['Offset']:arg['End']['Offset']].decode()
                word = ''.join(shlex.split(raw))
                if os.path.basename(word) in DOCKET and not docket_operand(words):
                    raise QueryFailure
                words.append(word)
        return node

    shell_tree(source, visit)


@cache
def parser_deadline():
    return time.monotonic() + PARSER_LIMIT


def shell_tree(source, visit=None):
    for dialect in ('bash', 'zsh'):
        try:
            # Every parse in this hook run shares one limit, so a second dialect cannot double the wait.
            remaining = parser_deadline() - time.monotonic()
            if remaining <= 0:
                raise QueryFailure
            tree = subprocess.check_output(['shfmt', '-ln', dialect, '--to-json'], input=source, timeout=remaining,
                                           cwd=Path(__file__).resolve().parent, stderr=subprocess.DEVNULL)
            parsed = json.loads(tree, object_hook=visit)
            if parsed.get('Type') != 'File':
                raise QueryFailure
            return parsed
        except subprocess.CalledProcessError:
            continue
        except QueryFailure:
            raise
        except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, RecursionError, AttributeError):
            raise QueryFailure
    raise QueryFailure


def message_data(command):
    # Only replace literal data in the owner walk. Other guards see the original
    # command, including substitutions, redirections and subsequent statements.
    if not (re.search(r'\bcat\s*>>?[^\n]*<<', command) or
            ('docket' in command and ('`' in command or '$(' in command)
             and re.search(r"--(?:body|reason|ask|title|owner-request)(?:=|\s+)'|\bnote\s+\S+\s+'", command))):
        return command
    source = command.encode()
    spans = []

    def raw(node):
        return source[node['Pos']['Offset']:node['End']['Offset']].decode()

    def operator(node):
        # shfmt before 3.14 emits version-dependent token numbers. Read the
        # operator at the parser's byte offset, not a prefix of e.g. |& or <<<.
        if isinstance(node['Op'], str):
            return node['Op']
        start = node['OpPos']['Offset']
        if 'Word' in node:
            return source[start:node['Word']['Pos']['Offset']].strip().decode()
        match = re.match(rb'&&|\|\||\|(?!&)', source[start:start + 2])
        return match[0].decode() if match else None

    def request_data(node):
        if node.get('Type') != 'CallExpr':
            return node
        args = node.get('Args', [])
        words = list(map(raw, args))
        # Only redact literal request data, never operands of a writer or a
        # standalone option (even a single-quoted '--owner' is still a flag).
        for i, word in enumerate(words):
            program = os.path.basename(word)
            if program in ('command', 'env') or word == '--' or re.match(r'^[A-Za-z_]\w*=', word):
                continue
            if program not in ('docket', 'docket-cli'):
                break
            for j in range(i + 1, len(words)):
                if (re.fullmatch(r"--owner-request='[^']*'", words[j]) or
                        words[j - 1] == '--owner-request' and re.fullmatch(r"'(?!-)[^']*'", words[j])):
                    arg = args[j]
                    spans.append((arg['Pos']['Offset'], arg['End']['Offset'], b'message'))
            break
        return node

    # Unlike request_data's bottom-up visitor, follow only statement edges,
    # never substitutions inside arguments or redirects.
    pending = [(stmt, True) for stmt in shell_tree(source, request_data).get('Stmts', [])]
    while pending:
        stmt, top_level = pending.pop()
        cmd = stmt.get('Cmd', {})
        if cmd.get('Type') == 'BinaryCmd' and operator(cmd) in ('&&', '||', '|'):
            pending.extend(((cmd['X'], False), (cmd['Y'], False)))
            continue
        if cmd.get('Type') in ('Block', 'Subshell'):
            pending.extend((child, False) for child in cmd.get('Stmts', []))
            continue
        if cmd.get('Type') != 'CallExpr':
            continue
        args = cmd.get('Args', [])
        words = list(map(raw, args))
        if words[:1] == ['docket']:
            for i, arg in enumerate(args[1:], 1):
                note = words[1:2] == ['note'] and i == 3 and not words[2].startswith('-')
                attached = re.fullmatch(r"--(?:body|reason|ask|title)='[^']*'", words[i])
                separate = note or words[i - 1] in ('--body', '--reason', '--ask', '--title')
                if attached or (separate and re.fullmatch(r"'(?!-)[^']*'", words[i])):
                    spans.append((arg['Pos']['Offset'], arg['End']['Offset'], b'message'))
        if not top_level or words != ['cat']:
            continue
        redirs = stmt.get('Redirs', [])
        if len(redirs) != 2 or operator(redirs[0]) not in ('>', '>>') or operator(redirs[1]) != '<<':
            continue
        output, doc = redirs
        if not re.fullmatch(r"'\w+'", raw(doc['Word'])):
            continue
        path = raw(output['Word'])
        if not re.fullmatch(r'''(?:[\w./-]+|'[\w./-]+'|"[\w./-]+")''', path):
            raise UnknownDestination
        if 'tickets/' in path or 'docket/config.toml' in path:
            continue
        # Preserve the redirect and legacy write hints, even after a cd.
        hints = re.findall(rb'\b(?:go|global|builds)\b', raw(doc).encode())
        # A second command can sit between the delimiter word and its body.
        spans.append((doc['Pos']['Offset'], doc['Word']['End']['Offset'], b' ' + b' '.join(hints)))
        spans.append((doc['Hdoc']['Pos']['Offset'], doc['End']['Offset'], b''))
    for start, end, replacement in sorted(spans, reverse=True):
        source = source[:start] + replacement + source[end:]
    return source.decode()


def invocation(words, cwd, command):
    for i, word in enumerate(words):
        name = os.path.basename(word)
        if name in ('sh', 'bash', 'dash', 'zsh', 'ksh'):
            for j in range(i + 1, len(words) - 1):
                if re.fullmatch('-[a-zA-Z]*c[a-zA-Z]*', words[j]):
                    body = words[j + 1]
                    if any(a.startswith(('-C', '--chdir')) for a in words[:i]) and (
                            owner_text(body) or re.search(r'ui\s+send\s+' + alternatives(facts()['owner_ui_send']), body)):
                        check_targets(words[:i], cwd)
                    check(body, cwd)
                    break
        if name not in DOCKET:
            continue
        args = [w for w in words[i + 1:] if w != '--json']
        if name != 'docket' and '--' in args:
            args = args[args.index('--') + 1:]
        if inventory() is None:
            if not i and '=' not in word and command.lstrip().startswith(word):
                raise QueryFailure
            check_ambiguous(command)
        rules = facts()
        window = len(args) >= 3 and args[:2] == ['ui', 'send'] and args[2] in rules['owner_ui_send']
        # Listed commands also have non-owner forms. Flags count even on unknown verbs.
        flags = alternatives(rules['owner_flags'])
        if not window and not any(re.match(rf'{flags}(?:=|$)', a) for a in args):
            continue
        limit = args[:1] == ['build-limit']
        check_targets(words, cwd, limit)
        if window and not isolated(words[:i], 'XDG_RUNTIME_DIR', os.getenv('XDG_RUNTIME_DIR'), cwd):
            raise ValueError
        if limit and '--repo' not in args:
            if not isolated(words[:i], 'XDG_CONFIG_HOME', config_home(), cwd):
                raise ValueError


WRITERS = set('touch mkdir tee mv rm rmdir unlink truncate install ln dd patch ed ex vim nvim '
              'rsync sponge shred chmod chown git find apply_patch trash trash-put'.split())
SCRIPT = r'python[\d.]*|ruby|perl|node'


class UnknownDestination(ValueError):
    pass


def argument(call, index, name):
    if index < len(call.args):
        return call.args[index]
    return next((kw.value for kw in call.keywords if kw.arg == name), None)


def call_name(call):
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    if isinstance(call.func, ast.Name):
        return call.func.id


def path_string(node):
    if isinstance(node, ast.Call) and call_name(node) == 'Path' and len(node.args) == 1:
        node = node.args[0]
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value


def literal_operands(node):
    # Include argv lists, but don't mistake inputs of nested calls for their
    # return values. The AST walk checks those calls independently.
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        for item in node.elts:
            yield from literal_operands(item)
    elif isinstance(node, ast.Call) and call_name(node) == 'Path':
        yield node
    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
        yield node


READ_MODES = ('r', 'rt', 'rb', 'br', 'tr')


def targets(call):
    """Yield mutated operands, including the source of a move but not a copy."""
    name = call_name(call)
    receiver = call.func.value if isinstance(call.func, ast.Attribute) else None
    module = receiver.id if isinstance(receiver, ast.Name) else None
    if name == 'open':
        method = receiver is not None and module not in ('io', 'builtins', 'os')
        mode = argument(call, 0 if method else 1, 'mode')
        if mode is None and not any(kw.arg is None for kw in call.keywords):
            return  # Default is read-only.
        if path_string(mode) in READ_MODES:
            return
        yield receiver if method else argument(call, 0, 'file')
    elif name in ('copy', 'copyfile', 'move') and (module == 'shutil' or receiver is None):
        if name == 'move':
            yield argument(call, 0, 'src')
        yield argument(call, 1, 'dst')
    elif name in ('rename', 'replace') and (module == 'os' or receiver is None):
        yield argument(call, 0, 'src')
        yield argument(call, 1, 'dst')
    elif name in ('remove', 'unlink', 'mkdir') and (module == 'os' or receiver is None):
        yield argument(call, 0, 'path')
    elif name in ('write_text', 'write_bytes', 'unlink', 'rename', 'replace', 'touch', 'mkdir'):
        # str.replace(old, new) is common in report generation, not a file move.
        if name == 'replace' and len(call.args) >= 2:
            return
        yield receiver
        if name in ('rename', 'replace'):
            yield argument(call, 0, 'target')
    elif name in ('print', 'Path', 'read_text', 'read_bytes', 'exists', 'is_file', 'is_dir',
                  'stat', 'read', 'str', 'repr'):
        return
    elif receiver is not None and name in ('write', 'writelines'):
        return  # File contents, not paths. The open call is checked separately.
    elif isinstance(receiver, ast.Constant) and isinstance(receiver.value, str) and hasattr(str, name):
        return
    elif ((module == 'os' and name == 'system') or
          (module == 'subprocess' and name == 'run' and path_string(argument(call, 0, 'args')) is not None)):
        yield None  # A command string is not a literal file operand.
    else:
        # Unknown calls (including aliases) cannot be assumed to be reads.
        for operand in (receiver, *call.args, *(kw.value for kw in call.keywords)):
            yield from literal_operands(operand)


READ_PIPES = {'show', 'ls', 'ready', 'stalled', 'check', 'question show', 'question ls',
              'step list', 'step ls', 'hold --list', 'pull show', 'pull checkout', 'guard paths',
              'doc path', 'coordinator'}


def read_pipe(words):
    if not words or words[0] != 'docket' or inventory() is None:
        return False
    args = [w for w in words[1:] if w != '--json']
    command = ' '.join(args)
    if any(command == verb or command.startswith(verb + ' ') for verb in facts()['owner_commands']):
        return False
    if args[:1] == ['hold']:
        return args == ['hold', '--list']
    return any(' '.join(args[:n]) in READ_PIPES for n in (1, 2))


def json_lookups(tree):
    # Only a direct lookup on a name just loaded from stdin. Don't exempt
    # arbitrary methods named get, or a path supplied as the default value.
    load = ast.parse('json.load(sys.stdin)', mode='eval').body
    for previous, stmt in zip(tree.body, tree.body[1:]):
        if not (isinstance(previous, ast.Assign) and len(previous.targets) == 1
                and isinstance(previous.targets[0], ast.Name) and ast.compare(previous.value, load)):
            continue
        for call in ast.walk(stmt):
            match call:
                case ast.Call(func=ast.Attribute(value=ast.Name(id=name), attr='get'),
                              args=[ast.Constant(value=key), *rest], keywords=[]):
                    if (name == previous.targets[0].id and key in ('questions', 'steps', 'hold')
                            and (not rest or (len(rest) == 1 and isinstance(rest[0], ast.Name)))):
                        yield call


def read_only_python(tree, piped):
    """Recognize simple data filters, not arbitrary Python without known writers."""
    value_syntax = (ast.Module, ast.Expr, ast.Constant, ast.Load, ast.Store,
                    ast.List, ast.Tuple, ast.Dict, ast.IfExp, ast.BoolOp, ast.And, ast.Or,
                    ast.Compare, ast.Eq, ast.NotEq, ast.Subscript, ast.Slice, ast.ListComp, ast.DictComp)
    reserved = {'json', 'sys', 'open', 'print', 'isinstance', 'dict', 'list'}
    nodes = list(ast.walk(tree))
    bindings = {node.id for node in nodes if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
    if bindings & reserved:
        return False
    # Recognize attributes only in the calls that use them. A value obtained
    # from arbitrary attribute access or an unknown call isn't plain data.
    attributes = set()
    for node in nodes:
        match node:
            case ast.Call(func=ast.Name(id='print'), keywords=[]):
                pass
            case ast.Call(func=ast.Name(id='isinstance'),
                          args=[_, ast.Name(id='dict' | 'list')], keywords=[]):
                pass
            case ast.Call(func=ast.Name(id='open'), args=[_], keywords=[]):
                pass
            case (ast.Call(func=ast.Name(id='open'), args=[_, ast.Constant(value=mode)], keywords=[]) |
                  ast.Call(func=ast.Name(id='open'), args=[_],
                           keywords=[ast.keyword(arg='mode', value=ast.Constant(value=mode))])):
                if mode not in READ_MODES:
                    return False
            case ast.Call(func=ast.Attribute(value=ast.Name(id=name), attr='get') as method,
                          args=[_, *rest], keywords=[]) if name in bindings and len(rest) <= 1:
                attributes.add(method)
            case ast.Call(func=ast.Attribute(value=ast.Name(id='json'), attr='load') as method,
                          args=[reader], keywords=[]):
                match reader:
                    case ast.Attribute(value=ast.Name(id='sys'), attr='stdin') if piped:
                        attributes.add(reader)
                    case ast.Call(func=ast.Name(id='open')):
                        pass  # The walk checks the open's arguments separately.
                    case _:
                        return False
                attributes.add(method)
            case ast.Name(id=name) if name in bindings or name in reserved:
                pass
            case ast.Assign(targets=[ast.Name()]):
                pass
            case ast.comprehension(target=ast.Name(), is_async=0):
                pass
            case ast.Import(names=modules) if all(m.name in ('json', 'sys') and m.asname is None for m in modules):
                pass
            case ast.alias() | ast.keyword() | ast.Attribute():
                pass  # The enclosing import or call checks aliases and keywords.
            case _ if isinstance(node, value_syntax):
                pass
            case _:
                return False
    return all(not isinstance(node, ast.Attribute) or node in attributes for node in nodes)


# On macOS cd resolves /tmp to /private/tmp. Normalize only that prefix:
# links inside the Claude tree must still be visible to the checks below.
REAL_TMP = Path('/tmp').resolve()
SCRATCH_BASE = Path('/tmp') / f'claude-{os.getuid()}' / 's'
REAL_BASE = REAL_TMP / SCRATCH_BASE.relative_to('/tmp')


def scratch_path(path):
    if REAL_BASE != SCRATCH_BASE and path.is_relative_to(REAL_BASE):
        return SCRATCH_BASE / path.relative_to(REAL_BASE)
    return path


def scratch_root(path):
    path = scratch_path(path)
    uid = os.getuid()
    base = SCRATCH_BASE
    if not path.is_relative_to(base):
        return None
    parts = path.relative_to(base).parts
    if len(parts) < 2 or not re.fullmatch('[0-9]{12}', parts[0]) or parts[1] != 'scratchpad':
        return None
    root = base / parts[0] / parts[1]
    for folder in (base.parent, base, root.parent, root):
        if folder.is_symlink() or not folder.is_dir():
            return None
        info = folder.stat()
        if info.st_uid != uid or info.st_mode & 0o022:
            return None
    return root


def scratch_literal(tree, target):
    # No control flow, shadowing, computed values or directory changes.
    if not isinstance(target, ast.Name):
        return None
    if (any(not isinstance(stmt, (ast.Assign, ast.Expr, ast.AugAssign)) for stmt in tree.body)
            or any(isinstance(node, ast.Lambda) for node in ast.walk(tree))):
        return None
    bindings = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == target.id
                and isinstance(n.ctx, ast.Store)]
    if len(bindings) != 1:
        return None
    for stmt in tree.body:
        if (isinstance(stmt, ast.Assign) and stmt.targets == bindings
                and (stmt.end_lineno, stmt.end_col_offset) < (target.lineno, target.col_offset)
                and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)):
            return stmt.value.value


def script_destinations(source, cwd, piped, scratch_cd):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        yield None
        return
    if not any(char in source for char in '$`') and read_only_python(tree, piped):
        return
    lookups = set(json_lookups(tree)) if piped else set()
    calls = [call for call in ast.walk(tree) if isinstance(call, ast.Call) and call not in lookups]
    root = scratch_root(cwd) if cwd else None
    paths = []
    for call in calls:
        for target in targets(call):
            path = path_string(target)
            if path is None:
                bound = scratch_literal(tree, target)
                if bound and not root:
                    root = scratch_root(Path(bound))
                if root:
                    path = bound
            elif not root:
                root = scratch_root(Path(path))
            paths.append(path)
    if root and paths:
        if any(call_name(call) in ('chdir', 'fchdir', 'exec', 'eval')
               or any(kw.arg in ('dir_fd', 'src_dir_fd', 'dst_dir_fd', 'opener', None) for kw in call.keywords)
               for call in calls):
            raise UnknownDestination
        for path in paths:
            if not path or (not scratch_cd and not Path(path).is_absolute()):
                raise UnknownDestination
            candidate = cwd / path if cwd else Path(path)
            resolved = Path(os.path.realpath(candidate, strict=os.path.ALLOW_MISSING))
            if not scratch_path(candidate).is_relative_to(root) or not resolved.is_relative_to(root.resolve(strict=True)):
                raise UnknownDestination
    yield from paths


def mentions_record(source, cwd):
    if (re.search(rf'\b{store_name()}\b', source) or 'docket/config.toml' in source
            or (inventory() is not None and any('docket/' + name in source for name in facts()['data']))
            or ('tickets/' in source and re.search(r'\bgo\b', source))):
        return True
    project_names = alternatives({'docket', *PROJECT_CONFIG_FILES.values()})
    quoted_path = rf'''["']([^"'\n]*\b{project_names})["']'''
    bare_path = rf'([\w./~${{}}-]*\b{project_names})(?![\w./-])'
    for match in re.finditer(f'{quoted_path}|{bare_path}', source):
        path = Path(expand_home(match[1] or match[2]))
        if cwd is not None:
            path = cwd / path
        if project_config_target(Path(os.path.normpath(path))) or project_config_target(path.resolve()):
            return True
    names = alternatives(facts()['checkout'])
    for match in re.finditer(rf'(?<![\w.-])([\w./-]*\b{names})\b', source):
        if cwd is None or checkout_record(os.path.normpath(os.path.join(cwd, match[1]))):
            return True
    return False


def inline_scripts(words):
    for i, word in enumerate(words):
        name = os.path.basename(word)
        if not re.fullmatch(SCRIPT, name):
            continue
        for j in range(i + 1, len(words)):
            option = words[j]
            if option in ('-c', '-e', '--eval') or re.fullmatch('-[a-zA-Z]+c', option):
                if j + 1 < len(words):
                    yield name, words[j + 1]
                break
            if option.startswith(('-c', '-e')):
                yield name, option[2:]
                break


# Keep the body out of shell tokenization. A following command or a redirection
# on the interpreter line must still pass through the ordinary shell checks.
HEREDOC = re.compile(
    rf'(?m)(?P<header>\b(?:{SCRIPT})\b[^\n;<|&]*?)?<<(?P<tabs>-)?[ \t]*'
    r'''(?P<quote>['"]?)(?P<tag>\w+)(?P=quote)'''
    rf'(?(header)|(?P<pipe>[ \t]*\|[ \t]*(?:[\w./-]+/)?(?:{SCRIPT})\b))'
    r'(?P<tail>[^\n]*)\n'
    r'(?P<body>[\s\S]*?)^(?(tabs)\t*)(?P=tag)$')


def inline_heredoc(match, quoted):
    body = match['body']
    if match['tabs']:
        body = '\n'.join(line.lstrip('\t') for line in body.split('\n'))
    if match['quote']:
        # Quoted delimiters disable shell substitutions, even Markdown backticks.
        # NUL cannot occur in a shell command, so the placeholder cannot collide.
        key = f'\0{len(quoted)}'
        quoted[key] = body
        body = key
    interpreter = match['header'] or match['pipe']
    return interpreter + ' -c ' + shlex.quote(body) + ' ' + match['tail']


def copy_destination(args):
    """The cp or mv destination operand, or None.

    With -t the final operand is an input. Otherwise skip trailing flags and
    redirects when finding the destination.
    """
    destination = None
    options = True
    for j, arg in enumerate(args):
        if options and arg == '--':
            options = False
            continue
        if options and arg in ('-t', '--target-directory') and j + 1 < len(args):
            return args[j + 1]
        if options and arg.startswith(('-t', '--target-directory=')):
            return arg.removeprefix('--target-directory=').removeprefix('-t') or None
        if arg.isdecimal() and j + 1 < len(args) and args[j + 1].startswith(('>', '<')):
            continue
        if not arg.startswith(('-', '>', '<', '&')) and not (j and re.fullmatch(r'[<>&|]+', args[j - 1])):
            destination = arg
    return destination


# Programs whose arguments are data, never a command to run. The writers and removers
# take paths; find runs its -exec command and is handled in heads().
OPERANDS = set('echo printf grep egrep fgrep rg ag ack cat bat less head tail wc sort uniq cut tr jq ls tree '
               'stat file readlink realpath basename dirname which type test [ diff cmp cp sed fd'.split())
# Wrappers that run the command after their options: (options taking a value, options without one).
# Value options follow the shell guard's option_values. An option in neither set leaves the rest
# unclassified, as do ssh, watch and parallel, which join a command string.
WRAPPERS = {
    'sudo': ({'-u', '-g', '-C', '-D', '-h', '-p', '-T', '-U', '-r', '-t', '--user', '--group', '--chdir',
              '--host', '--prompt', '--close-from', '--command-timeout', '--other-user', '--role', '--type'},
             {'-A', '-b', '-E', '-H', '-i', '-k', '-n', '-P', '-S', '-s', '-B', '-N', '--askpass', '--background',
              '--bell', '--preserve-env', '--set-home', '--login', '--non-interactive', '--stdin', '--shell'}),
    'doas': ({'-C', '-u'}, {'-n', '-s'}),
    'env': ({'-u', '-C', '--unset', '--chdir'}, {'-', '-i', '-0', '-v', '--ignore-environment', '--null', '--debug'}),
    'xargs': ({'-n', '-I', '-L', '-P', '-s', '-a', '-d', '-E', '--max-args', '--max-lines', '--max-procs',
               '--max-chars', '--arg-file', '--delimiter', '--process-slot-var'},
              {'-0', '-r', '-t', '-p', '-x', '-o', '--null', '--no-run-if-empty', '--verbose', '--interactive',
               '--exit', '--open-tty'}),
    'nice': ({'-n', '--adjustment'}, set()),
    'timeout': ({'-k', '-s', '--kill-after', '--signal'}, {'-v', '--verbose', '--preserve-status', '--foreground'}),
    'command': (set(), {'-p'}),
    'exec': ({'-a'}, {'-c', '-l'}),
    'nohup': (set(), set()),
    'time': ({'-f', '-o', '--format', '--output'}, {'-p', '-v', '-a', '--portability', '--verbose', '--append'}),
}
ASSIGNMENT = re.compile(r'[A-Za-z_]\w*=')


def wrapped_command(name, words, i):
    """Index of the command a wrapper runs, or None for an option this cannot classify."""
    values, flags = WRAPPERS[name]
    while i < len(words) and words[i].startswith('-'):
        option = words[i]
        i += 1
        if option == '--':
            break
        if option in values:
            i += 1
        elif not (option in flags or option.split('=', 1)[0] in values
                  or (option[1:2] != '-' and option[:2] in values)
                  or (name == 'nice' and re.fullmatch(r'-\d+', option))):
            return None
    while name in ('env', 'sudo') and i < len(words) and ASSIGNMENT.match(words[i]):
        i += 1
    return i + 1 if name == 'timeout' else i  # Skip the duration.


def heads(words, start=0):
    """Indices of words in command position: the program, and any command a known wrapper or
    find -exec runs. After a program this cannot classify, every later word counts, so an unknown
    wrapper cannot hide a remover."""
    i = start
    while i < len(words) and ASSIGNMENT.match(words[i]):
        i += 1
    if i >= len(words):
        return
    yield i
    name = os.path.basename(words[i])
    args = words[i + 1:]
    if name in WRAPPERS and not (name == 'command' and args[:1] in (['-v'], ['-V'])):
        command = wrapped_command(name, words, i + 1)
        yield from range(i + 1, len(words)) if command is None else heads(words, command)
    elif name == 'find':
        for j in range(i + 1, len(words)):
            if words[j] in ('-exec', '-execdir', '-ok', '-okdir'):
                yield from heads(words, j + 1)
    elif name == 'rg' and any(a == '--pre' or a.startswith('--pre=') for a in args):
        yield from range(i + 1, len(words))
    elif name == 'fd' and {'-x', '-X', '--exec', '--exec-batch'} & set(args):
        yield from range(i + 1, len(words))
    elif name not in OPERANDS | WRITERS | REMOVERS | {'command'}:
        yield from range(i + 1, len(words))


def destinations(words):
    """Literal output operands. Do not mistake a protected input for a write."""
    for i, word in enumerate(words):
        if re.fullmatch(r'[;&|()\n]*>[>|]?', word) and i + 1 < len(words):
            yield words[i + 1]
    for i in heads(words):
        name = os.path.basename(words[i])
        args = words[i + 1:]
        if not args:
            continue
        if name == 'cp':
            destination = copy_destination(args)
            if destination is not None:
                yield destination
        elif name in ('sed', 'perl', 'ruby'):
            if any(re.match(r'-[a-zA-Z]*i|--in-place', a) for a in args):
                yield from args
        elif name in WRITERS:
            if name == 'git' and not {'rm', 'mv', 'restore', 'checkout', 'apply'} & set(args):
                continue
            if name == 'find' and not {'-delete', '-exec', '-execdir', '-ok', '-okdir'} & set(args):
                continue
            yield from args


REMOVERS = {'rm', 'rmdir', 'unlink', 'shred', 'trash', 'trash-put'}


def removals(words):
    """Operands a command deletes or moves away. A folder among them takes everything inside with it."""
    positions = list(heads(words))
    for i in positions:
        name = os.path.basename(words[i])
        args = words[i + 1:]
        if 'git' in map(os.path.basename, words[:i]):
            return  # Git's rm and mv never touch the Git folder.
        if name in REMOVERS:
            yield from args
        elif name == 'mv':
            sources = list(args)
            destination = copy_destination(args)
            if destination is not None:
                # Moving into a folder leaves the folder in place.
                del sources[len(sources) - 1 - sources[::-1].index(destination)]
            yield from sources
        elif name == 'find' and ('-delete' in args or any(
                k > i and os.path.basename(words[k]) in REMOVERS | {'mv'} for k in positions)):
            # A command run by -exec gets each match, so it can remove a start point too.
            # Start points follow the -H/-L/-P/-D/-O options and come before the first expression.
            j = 0
            while j < len(args) and (args[j] in ('-H', '-L', '-P', '-D') or re.fullmatch(r'-O\d*', args[j])):
                j += 2 if args[j] == '-D' else 1
            for arg in args[j:]:
                if arg.startswith(('-', '!', '(')):
                    break
                yield arg


@cache
def configured_stores():
    """Git stores of every configured repo, or None without a readable repo list."""
    try:
        commons = configured()
    except GitTimeout:
        raise
    except (KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError):
        return None
    return git_stores(commons)


def git_stores(commons):
    stores = {c / name for c in commons for name in facts()['git_common']}
    return stores | {store.resolve() for store in stores}


def check_holder(path):
    """Refuse a removal target that is, or contains, the data root or a configured repo's Git store."""
    if not path.is_dir():
        return  # Paths at or inside a store have their own checks; only a folder can hold one.
    root = facts()['data_root']
    stores = configured_stores()
    if stores is None:
        # Without the repo list, protect the repo the target sits in, as a write there would be.
        folder = path
        while not folder.is_dir() and folder != folder.parent:
            folder = folder.parent
        try:
            stores = git_stores({common(folder)})
        except (OSError, subprocess.SubprocessError):
            stores = set()
    if any(store.is_relative_to(path) for store in {root, root.resolve(), *stores}):
        raise ValueError


def checkout_record(context, *, follow=True):
    """True if the path is in a checkout's top-level questions or steps folder.

    Source folders that happen to be named questions are not records. If the
    checkout cannot be found, fall back to the wider match.
    """
    names = facts()['checkout']
    if not re.search('/' + alternatives(names) + r'(/|$)', context):
        return False
    parent = Path(context).parent
    while not parent.is_dir() and parent != parent.parent:
        parent = parent.parent
    try:
        top = git(parent, 'rev-parse', '--show-toplevel')
    except (OSError, subprocess.CalledProcessError):
        return True
    location = os.path.realpath(context) if follow else Path(context).parent.resolve() / Path(context).name
    relative = os.path.relpath(location, os.path.realpath(top))
    return any(Path(relative).is_relative_to(name) for name in names)


def outputs(words, cwd, piped, scratch_cd):
    for name, source in inline_scripts(words):
        paths = script_destinations(source, cwd, piped, scratch_cd) if name.startswith('python') else [None]
        for target in paths:
            if target is not None:
                # Even truncation can change the global builds setting.
                yield target, 'builds ' + source
            elif re.search(r'''\bdocket(?:/|['"]\s*[/,]\s*['"])approvals\b''', source):
                raise ApprovalWrite
            elif piped or mentions_record(source, cwd):
                raise UnknownDestination
    for word in destinations(words):
        if word and not word.startswith('-'):
            yield word.removeprefix('of='), ' '.join(words)
        elif word.startswith('--target-directory='):
            yield word.split('=', 1)[1], ' '.join(words)
        elif word.startswith('-t') and len(word) > 2:
            yield word[2:], ' '.join(words)


def require_scratch_parent(path):
    # New records and their parent folders may not exist yet.
    parent = path.parent
    while not parent.is_dir() and parent != parent.parent:
        parent = parent.parent
    require_scratch(parent)


class ApprovalWrite(ValueError):
    def __init__(self):
        super().__init__("Approvals come only from the owner selecting Approve on docket's Pull requests screen. "
                         "Do not ask for approval.")


def data_home():
    path = Path(os.getenv('XDG_DATA_HOME', ''))
    return path if path.is_absolute() else Path.home() / '.local/share'


def expand_home(word):
    prefix, _, rest = word.partition('/')
    if prefix in ('$HOME', '${HOME}', '~'):
        return str(Path.home() / rest.lstrip('/'))
    if prefix in ('$XDG_DATA_HOME', '${XDG_DATA_HOME}'):
        return str(data_home() / rest.lstrip('/'))
    if prefix in ('$XDG_CONFIG_HOME', '${XDG_CONFIG_HOME}'):
        return str(config_home() / rest.lstrip('/'))
    return word


def check_approval_path(path):
    # Match the store, not source trees or fixtures named docket/approvals.
    if 'approvals' not in path.parts:
        return
    for folder in (path, *path.parents):
        if folder.name != 'approvals' or folder.parent.name != 'docket':
            continue
        root = folder.parent.parent
        if root.name == '.git' or root == data_home() or root == data_home().resolve():
            raise ApprovalWrite
        # Bare and separate Git directories need not be named .git. Linked
        # worktrees also have a private Git directory pointing at the common one.
        if (root / 'HEAD').is_file() and (common(root) == root or (root / 'commondir').is_file()):
            raise ApprovalWrite


def check_data_path(path):
    root = facts()['data_root']
    for name in facts()['data'] - {'approvals'}:
        record = root / name
        if path.is_relative_to(record) or path.is_relative_to(record.resolve()):
            raise ValueError


@cache
def protected_project_config():
    rules = facts()
    paths = {rules['config'].parent, *(rules[key] for key in PROJECT_CONFIG_FILES)}
    return paths | {path.resolve() for path in paths}


def project_config_target(path, *, removal=False):
    protected = protected_project_config()
    return path in protected or (removal and any(target.is_relative_to(path) for target in protected))


class BuildEdit(SystemExit):
    """A message for the session. Pi's checker prints it as is; block-file-write.py turns it into a refusal."""


def nearest_checkout(path):
    for folder in (path, *path.parents):
        if os.path.lexists(folder / '.git'):
            return folder
    return None


def check_build_edit(target):
    """Keep a build's file edits out of its repo's main checkout, except its own builds/<ticket>/ folder."""
    terminal = os.getenv('HC_TERMINAL_ID')
    if not terminal:
        return
    root = nearest_checkout(target)
    # A linked worktree has a .git file. Only edits inside a main checkout need a Herdr lookup.
    if root is None or not (root / '.git').is_dir():
        return
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from coordinator import build_tickets, terminal_info
    row = terminal_info(terminal)
    if row is None:
        raise BuildEdit('Herdr identity unknown: lookup timed out or failed; retry the edit.')
    tickets = build_tickets(row)
    if not tickets:
        return
    launch = nearest_checkout(Path(row.get('cwd') or '/').resolve())
    if launch is not None and launch.samefile(root):
        return  # This build was started in the main checkout, so it has no other place to work.
    folders = [root / 'builds' / ticket for ticket in tickets]
    # The ticket repo can differ from the code repo. Its build folder identifies it.
    own = launch is not None and common(launch) == common(root) or any(map(Path.is_dir, folders))
    if own and not any(target.is_relative_to(folder) for folder in folders):
        raise BuildEdit(f'Builds edit only their own worktree{f" ({launch})" if launch else ""} and builds/<ticket>/ in '
                        f'the main checkout, not {target}. Report other changes to the coordinator.')


def file_write(path, cwd):
    """Check a file tool's destination without interpreting its contents as shell input."""
    path = Path(cwd) / path
    if not path.is_absolute():
        raise ValueError
    check_approval_path(Path(os.path.normpath(path)))
    config = facts()['config']
    resolved = Path(os.path.realpath(path, strict=os.path.ALLOW_MISSING))
    check_approval_path(resolved)
    for target in {Path(os.path.normpath(path)), resolved}:
        if target == config or target == config.resolve() or project_config_target(target):
            raise ValueError
        check_data_path(target)
        check_build_edit(target)
        if store(str(target)):
            require_scratch_parent(target)
        # Check the record folder itself, even when it or a child links outside the repo.
        for folder in (target, *target.parents):
            if (any(folder.match(name) for name in facts()['checkout'])
                    and checkout_record(str(folder), follow=False)):
                require_scratch_parent(folder)


def writes(words, cwd, piped, scratch_cd):
    removed = set(removals(words))
    for word, text in outputs(words, cwd, piped, scratch_cd):
        context = os.path.normpath(word if word.startswith('/') else f'{cwd}/{word}')
        candidate = Path(expand_home(word))
        if cwd is not None:
            candidate = cwd / candidate
        if 'docket/approvals' in context and (not candidate.is_absolute() or '$' in str(candidate)):
            raise ApprovalWrite
        lexical, resolved = Path(os.path.normpath(candidate)), candidate.resolve()
        check_approval_path(lexical)
        check_approval_path(resolved)
        check_data_path(lexical)
        check_data_path(resolved)
        removing = word in removed
        if project_config_target(lexical, removal=removing) or project_config_target(resolved, removal=removing):
            raise ValueError
        if removing:
            check_holder(lexical)
            check_holder(resolved)
        # A literal cat redirect may name an ordinary-looking link to a record.
        if words[:1] == ['cat'] and lexical.is_absolute() and lexical != resolved:
            file_write(candidate, '/')
        record = checkout_record(context)
        legacy = '/tickets/' in context and re.search(r'\bgo\b', text)
        if not (record or legacy or store(context) or context.endswith('/docket/config.toml')):
            continue
        path = literal(word, cwd)
        if context.endswith('/docket/config.toml'):
            if (path == facts()['config'].resolve()
                    and re.search(r'\b(global|builds)\b', text)):
                raise ValueError
            continue
        require_scratch_parent(path)


@cache
def require_no_command_substitutions(command):
    has_substitution = False

    def visit(node):
        nonlocal has_substitution
        if node.get('Type') == 'CmdSubst':
            has_substitution = True
        return node

    try:
        shell_tree(command.encode(), visit)
    except QueryFailure as error:
        raise ValueError('Cannot classify shell substitutions') from error
    if has_substitution:
        raise ValueError('Ambiguous token in a command with substitutions')


def check(command, cwd, original=None):
    # Nested tokens lose quoting; only the original source distinguishes a
    # command substitution from literal text inside single quotes.
    if original is None:
        command = message_data(command)
    command = command.replace('\\\n', '')
    if original is None:
        original = command
    plain = command.translate(str.maketrans('', '', "'\"\\"))
    # Even a command with no record names may write through a symlink.
    # Recognize the standard common-dir idiom without running substitutions.
    command = re.sub(r'\$\(git rev-parse (?:--path-format=absolute )?--git-(?:common-)?dir\)', '.git', command)
    command = re.sub(r'\$\(git rev-parse (?:--path-format=absolute )?--git-path ([\w./-]+)\)',
                     r'.git/\1', command)
    quoted = {}
    if '<<' in command:
        command = HEREDOC.sub(lambda match: inline_heredoc(match, quoted), command)
        if re.search(rf'\b(?:{SCRIPT})\b[^\n\'";]*<<', command) and mentions_record(command, cwd):
            raise UnknownDestination
    lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|()\n`<>')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    lexer.commenters = ''
    stack = []
    words = []
    piped = scratch_cd = False
    try:
        tokens = list(lexer)
    except ValueError:
        if re.search(rf'\b(?:{SCRIPT})\b', plain) and mentions_record(command, cwd):
            raise UnknownDestination
        if 'docket' in plain and (owner_text(plain) or 'ui send' in plain):
            raise
        return
    for token in [*tokens, ';']:
        if not re.fullmatch(r'[;&|()\n`]+', token):
            if '$(' in token or '`' in token:
                if token == command:
                    # shlex can return a mixed redirect/backtick token unchanged.
                    # Stop at this fixed point only for substitution-free source.
                    require_no_command_substitutions(original)
                else:
                    check(token, cwd, original)
            words.append(quoted.get(token, token))
            continue
        if words[:1] == ['cd']:
            try:
                cwd = literal(expand_home(words[-1]), cwd) if len(words) > 1 else Path.home()
            except ValueError:
                cwd = None
        for char in token:
            if char == '(':
                # Resume the surrounding invocation after a command substitution.
                stack.append((cwd, words))
                words = []
                continue
            invocation(words, cwd, original)
            writes(words, cwd, piped, scratch_cd)
            if words:
                piped = token == '|' and read_pipe(words)
                scratch_cd = (token == '&&' and len(words) == 2 and words[0] == 'cd'
                              and cwd is not None and scratch_path(Path(words[1])) == scratch_path(cwd))
            words = []
            if char == ')' and stack:
                cwd, words = stack.pop()
    if stack and owner_text(plain):
        raise ValueError


def main():
    payload = json.load(sys.stdin)
    tool = payload.get('tool_input') or {}
    try:
        check(tool.get('command') or tool.get('cmd') or '', Path(payload.get('cwd') or os.getcwd()))
    except GitTimeout as error:
        print(error, file=sys.stderr)
        return 6  # The shell wrapper says git did not answer; it does not pass this stderr through.
    except QueryFailure as error:
        print(error, file=sys.stderr)
        return 5
    except ApprovalWrite as error:
        print(error, file=sys.stderr)
        return 4
    except UnknownDestination:
        return 3  # The shell wrapper supplies the recovery instructions.
    except (KeyError, ValueError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
        print('Docket: ask the owner through a docket question.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    if sys.argv[1:] in (['--declare-contract'], ['--check-contract']):
        sys.exit(contract_command(sys.argv[1]))
    sys.exit(main())
