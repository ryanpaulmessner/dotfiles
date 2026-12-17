#!/usr/bin/env python3
"""Read a Claude hook payload. Check literal Git commits without executing shell text."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys

TOOLS = {'clippy.toml', '.clippy.toml', 'rustfmt.toml', '.rustfmt.toml', 'deny.toml',
         'rust-toolchain', 'rust-toolchain.toml', 'mise.toml', '.mise.toml'}
TREES = ('.cargo/', 'guard/', '.github/workflows/')
SCRIPTS = {'scripts/gate.sh', 'scripts/lint_floor.py', 'scripts/guard-text.sh', 'scripts/guard_text.py'}
ASSIGNMENT = re.compile(r'[A-Za-z_][A-Za-z_0-9]*=')


def run(cwd, *args):
    return subprocess.check_output(args, cwd=cwd, stdin=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=5)


def git(cwd, *args):
    return run(cwd, shutil.which('git', path=os.defpath), '--no-replace-objects',
               '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', *args)


def overflow(table, path=()):
    for key, value in table.items():
        if key == 'overflow-checks':
            yield path, value
        elif isinstance(value, dict):
            yield from overflow(value, (*path, key))


def manifest(cwd, mode, oid):
    if mode == '000000':
        return None
    if mode not in ('100644', '100755'):
        raise ValueError('Cargo.toml must be a regular file')
    import tomllib
    data = tomllib.loads(git(cwd, 'cat-file', 'blob', oid).decode())
    workspace = data.get('workspace', {})
    if (not isinstance(workspace, dict) or not isinstance(data.get('profile', {}), dict)
            or not isinstance(workspace.get('lints', {}), dict)
            or not isinstance(data.get('lints', {}), dict)):
        raise ValueError('invalid Cargo tables')
    return workspace.get('lints'), data.get('lints'), sorted(overflow(data.get('profile', {})))


def canonical(value):
    # Unlike Python equality, JSON distinguishes true from 1.
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def tool_path(name):
    # Also protect a file or symlink replacing a protected directory.
    return (Path(name).name in TOOLS or name in SCRIPTS or name.startswith(TREES)
            or name == 'scripts' or any(tree.startswith(name + '/') for tree in TREES))


def protected(cwd, *, strict=False):
    # No rename detection: inspect both endpoints as a deletion and an addition.
    raw = git(cwd, 'diff', '--cached', '--raw', '-z', '--no-relative', '--no-abbrev', '--no-renames',
              '--no-ext-diff', '--no-textconv', '--ignore-submodules=none')
    fields = iter(raw.split(b'\0'))
    changes = []
    for header in fields:
        if not header:
            break
        old, new, before, after, status = header[1:].decode().split()
        name = os.fsdecode(next(fields))
        if status not in ('A', 'M', 'D', 'T'):
            raise ValueError('resolve index conflicts before committing')
        if Path(name).name == 'Cargo.toml':
            prior = manifest(cwd, old, before)
            staged = manifest(cwd, new, after)
            if strict or tool_path(name):
                # Chains need byte equality, as do manifests inside e.g. guard/.
                changes.append((name, new, after))
                continue
            if prior is None:
                workspace, member, checks = staged
                if (workspace is None and member and len(member) == 1 and member.get('workspace') is True
                        and all(value is True for _, value in checks)):
                    continue
            elif old == new and canonical(prior) == canonical(staged):
                continue
            changes.append((name, new, staged))
        elif tool_path(name):
            if name.endswith('.toml') and new in ('100644', '100755'):
                import tomllib
                tomllib.loads(git(cwd, 'cat-file', 'blob', after).decode())
            changes.append((name, new, after))
    return sorted(changes)


def accepted(record, digest):
    return (record.get('kind') == 'confirm' and record.get('status') == 'answered'
            and record.get('answer') == 'accept'
            and re.search(rf'\b{digest}\b', record.get('ask', '')))


def require_approval(main, cwd, changes):
    digest = hashlib.sha256(canonical(changes).encode()).hexdigest()
    names = ', '.join(name if name.isprintable() else ascii(name) for name, _, _ in changes)
    question = (f'Approve lint changes to {names}?\n'
                f'[What changes and why]\nFingerprint: {digest}')
    ask = (f'In {main}, replace both TICKET placeholders with your current ticket ID. '
           'Before filing, replace the bracketed line with what changes and why in plain words.\n'
           'docket question new --ticket TICKET --kind confirm '
           f"--title 'Approve lint configuration?' --ask {shlex.quote(question)} "
           '--recommend yes --evidence TICKET')
    try:
        binary = shutil.which('docket')
        if not binary or not os.path.isabs(binary):
            raise ValueError('Install docket on PATH')
        if cwd.name == '.git':
            top = cwd.parent
        elif (cwd / 'gitdir').is_file() and cwd.parent.name == 'worktrees':
            top = Path((cwd / 'gitdir').read_text().strip()).parent
        else:
            top = Path(os.fsdecode(git(cwd, 'rev-parse', '--show-toplevel')[:-1]))
        for path in (Path(binary), Path(binary).resolve()):
            if path.is_relative_to(main) or path.is_relative_to(top):
                raise ValueError('Use an installed docket outside the repository')
        questions = json.loads(run(main, binary, 'question', 'ls', '--json'))
        if not isinstance(questions, list) or not all(isinstance(q, dict) for q in questions):
            raise ValueError('Invalid docket question list')
        for q in questions:
            if accepted(q, digest):
                key = q['id']
                if not re.fullmatch(r'docket-q-[0-9a-f]{16}', key):
                    raise ValueError('Invalid question id')
                record = json.loads(run(main, binary, 'question', 'show', key, '--json'))
                if record['id'] == key and accepted(record, digest):
                    return
    except Exception as error:
        raise ValueError(f'{error} for {names}.\n{ask}') from error
    sys.exit(f'This commit changes docket lint configuration: {names}. '
             f'That needs owner approval through a docket question.\n{ask}')


def same_worktree(cwd, force):
    # ls-files reads the index and ignore rules, not content through Git's clean filters.
    others = git(cwd, 'ls-files', '-z', '--others', *([] if force else ['--exclude-standard']))
    for raw in others.split(b'\0')[:-1]:
        name = os.fsdecode(raw)
        if tool_path(name) or Path(name).name == 'Cargo.toml':
            return False
    tracked = []
    for entry in git(cwd, 'ls-files', '--stage', '-z').split(b'\0')[:-1]:
        info, raw = entry.split(b'\t', 1)
        name = os.fsdecode(raw)
        if not tool_path(name) and Path(name).name != 'Cargo.toml':
            continue
        mode, oid, stage = info.decode().split()
        path = cwd / name
        if stage != '0' or not path.exists() or path.resolve() != path:
            return False
        bits = path.lstat().st_mode
        if not stat.S_ISREG(bits) or mode != ('100755' if bits & stat.S_IXUSR else '100644'):
            return False
        content = path.read_bytes()
        if b'\r\n' in content:
            return False
        blob = hashlib.new('sha1' if len(oid) == 40 else 'sha256')
        blob.update(f'blob {len(content)}\0'.encode())
        blob.update(content)
        if blob.hexdigest() != oid:
            return False
        tracked.append(name)
    if not tracked:
        return True
    attrs = git(cwd, 'check-attr', '-z', 'filter', 'working-tree-encoding', 'ident', '--', *tracked)
    return all(value in (b'unspecified', b'unset') for value in attrs.split(b'\0')[2::3])


def replaces_index(args):
    # Separate option values from pathspecs and clustered short options (-am, -pm).
    values = {'-m', '-F', '-C', '-c', '-t', '--message', '--file', '--reuse-message',
              '--reedit-message', '--template', '--author', '--date', '--trailer',
              '--fixup', '--squash', '--cleanup'}
    flags = {'--amend', '--no-edit', '--edit', '--allow-empty', '--allow-empty-message',
             '--no-verify', '--signoff', '--no-gpg-sign', '--gpg-sign', '--quiet',
             '--verbose', '--dry-run', '--reset-author', '--no-status', '--status'}
    replace = False
    tokens = iter(args)
    for arg in tokens:
        if arg.startswith('--') and arg != '--' and any(
                name.startswith(arg) for name in ('--interactive', '--patch', '--include')):
            sys.exit('Interactive commits are not supported. Stage separately and commit plainly')
        if arg in values:
            next(tokens)
        elif arg in flags or arg.partition('=')[0] in values:
            continue
        elif arg.startswith('-') and not arg.startswith('--'):
            for i, option in enumerate(arg[1:], 1):
                if option in 'pi':
                    sys.exit('Stage separately instead of using -p or -i')
                if option in 'mFCctS':
                    if i == len(arg) - 1 and option != 'S':
                        next(tokens)
                    break
                replace |= option not in 'qvnes'
        else:
            replace = True
    return replace


def email_settings(env, options):
    # Highest priority first. Stop before opaque sources if the role is settled.
    yield from reversed(options)
    if env.get('GIT_CONFIG_PARAMETERS'):
        raise ValueError
    count = int(env.get('GIT_CONFIG_COUNT') or '0')
    if not 0 <= count <= len(env):
        raise ValueError
    for i in reversed(range(count)):
        yield env[f'GIT_CONFIG_KEY_{i}'], env[f'GIT_CONFIG_VALUE_{i}']
    if ('GIT_CONFIG_GLOBAL' in env or 'GIT_CONFIG_SYSTEM' in env
            or any(env.get(key) != os.environ.get(key) for key in ('HOME', 'XDG_CONFIG_HOME'))):
        raise ValueError


def role_email(target, env, options, role):
    variable = f'GIT_{role.upper()}_EMAIL'
    if variable in env:
        return os.fsencode(env[variable])
    # Even a checkout role setting beats a command-line user.email.
    fallback = None
    for key, value in email_settings(env, options):
        key = key.lower()
        if not key or '$' in key or '`' in key or key == 'include.path' or key.startswith('includeif.'):
            raise ValueError
        if key == role + '.email':
            return os.fsencode(value)
        if key == 'user.email' and fallback is None:
            fallback = os.fsencode(value)
    try:
        return git(target, 'config', '--get', role + '.email').removesuffix(b'\n')
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:
            raise
    if fallback is not None:
        return fallback
    return git(target, 'config', '--get', 'user.email').removesuffix(b'\n')


def commit_author(target, env, options, args):
    # Git accepts options after paths, but not after -- or inside messages.
    author = None
    amend = reuse = reset = False
    tokens = iter(args)
    for arg in tokens:
        if arg == '--':
            break
        if arg.startswith('--'):
            name, equal, value = arg.partition('=')
            if '--author'.startswith(name):
                author = value if equal else next(tokens, '')
            elif name in ('--amend', '--no-amend'):
                amend = name == '--amend'
            elif '--reset-author'.startswith(name) or name == '--no-reset-author':
                reset = name != '--no-reset-author'
            elif name in ('--reuse-message', '--reedit-message', '--message', '--file',
                          '--template', '--date', '--trailer', '--fixup', '--squash', '--cleanup'):
                reuse |= name in ('--reuse-message', '--reedit-message')
                if not equal:
                    next(tokens, None)
        elif arg.startswith('-'):
            for i, option in enumerate(arg[1:], 1):
                if option in 'mFCctS':
                    reuse |= option in 'Cc'
                    if i == len(arg) - 1 and option != 'S':
                        next(tokens, None)
                    break
    if author is not None:
        match = re.fullmatch(r'[^<>$`\n]+<([^<>]+)>', author)
        if not match:
            raise ValueError
        return os.fsencode(match[1])
    if (amend or reuse) and not reset:
        return None
    return role_email(target, env, options, 'author')


def check_work_email(main, target, env, options, args):
    if not main.is_relative_to((Path.home() / 'dev/work').resolve()):
        return
    config = Path(__file__).resolve().parents[2] / 'gitconfig'
    try:
        expected = git(target, 'config', '--file', config, '--no-includes', '--get', 'user.email').removesuffix(b'\n')
        if not expected.strip() or role_email(target, env, options, 'committer') != expected:
            raise ValueError
        if commit_author(target, env, options, args) in (None, expected):
            return
    except (KeyError, ValueError, OSError, subprocess.SubprocessError):
        pass
    sys.exit('Work email is missing, mismatched or unverifiable. Check user.email in the dotfiles '
             'gitconfig and remove conflicting checkout settings, environment overrides or command-line '
             'includes. Retry with plain git commit. Only the owner should use --author for a colleague.')


def is_docket(main, cwd):
    # Identify linked worktrees by the main checkout and renamed clones by their
    # committed prefix. A staged deletion or edit must not switch off the guard.
    if main.name == 'docket':
        return True
    try:
        metadata = git(cwd, 'cat-file', 'blob', 'HEAD:docket.toml')
    except subprocess.CalledProcessError:
        config = main / 'docket.toml'
        if not config.is_file() or config.is_symlink():
            return False
        metadata = config.read_bytes()
    return bool(re.search(rb'^prefix\s*=\s*"docket"', metadata, re.M))


def segments(command):
    lexer = shlex.shlex(command, posix=True, punctuation_chars=';&|()\n')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    words = []
    for token in lexer:
        if re.fullmatch('[;&|()\n]+', token):
            if words:
                yield words
                words = []
        else:
            words.append(token)
    if words:
        yield words


def resolve(base, path):
    return (base / os.path.expandvars(os.path.expanduser(path))).resolve()


def checkout_root(target, override):
    if override:
        sys.exit('Use the checkout directly and stage separately')
    return Path(os.fsdecode(git(target, 'rev-parse', '--show-toplevel')[:-1]))


def check(command, cwd):
    current = Path(cwd)
    overrides = os.environ.copy()
    # Never pass caller-controlled Git configuration or index selection to probes.
    for key in overrides:
        if key.startswith('GIT_'):
            del os.environ[key]
    added = force = changed = False
    config_override = False
    commits = []
    for words in segments(command):
        if words[0] in ('cd', 'pushd'):
            current = resolve(current, words[-1] if len(words) > 1 else '~')
            continue
        env = overrides.copy()
        for i, token in enumerate(words):
            if ASSIGNMENT.match(token):
                key, value = token.split('=', 1)
                env[key] = value
            elif Path(token).name == 'git':
                break
        else:
            if words[0] == 'export' or all(map(ASSIGNMENT.match, words)):
                overrides = env
            continue
        target = current
        directory = env.get('GIT_DIR')
        options = []
        args = iter(words[i + 1:])
        for arg in args:
            if arg.startswith('-C'):
                target = resolve(target, arg[2:] or next(args))
            elif arg.startswith('-c'):
                config_override = True
                key, _, value = (arg[2:] or next(args)).partition('=')
                options.append((key, value))
            elif arg == '--config-env' or arg.startswith('--config-env='):
                config_override = True
                setting = next(args) if arg == '--config-env' else arg.split('=', 1)[1]
                key, _, name = setting.rpartition('=')
                options.append((key, env.get(name, '')))
            elif arg in ('--work-tree', '--namespace'):
                config_override = True
                next(args)
            elif arg.startswith('--work-tree='):
                config_override = True
            elif arg == '--git-dir':
                directory = next(args)
            elif arg.startswith('--git-dir='):
                directory = arg.split('=', 1)[1]
            elif not arg.startswith('-'):
                break
        else:
            continue
        index_override = bool(set(env) & {
            'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY',
            'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE', 'GIT_REPLACE_REF_BASE'})
        override = bool(directory or config_override or set(env) & {
            'GIT_WORK_TREE', 'GIT_CONFIG_COUNT', 'GIT_CONFIG_PARAMETERS'})
        if arg == 'add':
            added = True
            config_override |= override or index_override
            for option in args:
                if option == '--':
                    break
                if option.startswith('--'):
                    # Git accepts unambiguous long-option prefixes.
                    flag = option.partition('=')[0]
                    force |= '--force'.startswith(flag)
                    changed |= any(name.startswith(flag) for name in (
                        '--chmod', '--patch', '--interactive', '--edit'))
                elif option.startswith('-'):
                    force |= 'f' in option
                    changed |= any(letter in option for letter in 'pie')
            continue
        if arg != 'commit':
            changed |= arg not in ('status', 'diff', 'log', 'show', 'rev-parse')
            continue
        try:
            if directory:
                location = resolve(target, directory)
                target = Path(os.fsdecode(git(target, 'rev-parse', '--resolve-git-dir', str(location))[:-1]))
            main = Path(os.fsdecode(git(target, 'rev-parse', '--path-format=absolute', '--git-common-dir')[:-1])).parent
        except (OSError, subprocess.CalledProcessError):
            sys.exit("The commit's target directory could not be determined from the command. "
                     'Run the commit as a separate command with a literal path.')
        args = list(args)
        check_work_email(main, target, env, options, args)
        if not is_docket(main, target):
            continue
        if changed or index_override:
            sys.exit('Stage separately and run plain git commit without Git overrides or paths')
        commits.append((main, target, replaces_index(args) or added, override, force))

    # A later commit sees a different HEAD. Only allow chains when no step can
    # change protected bytes, even if a single commit would have approval.
    if not commits:
        return
    if len(commits) > 1:
        roots = {}
        for _, target, _, override, forced in commits:
            top = checkout_root(target, override)
            roots[top] = roots.get(top, False) or forced
        for top, forced in roots.items():
            if protected(top, strict=True) or not same_worktree(top, forced):
                sys.exit('This command has more than one commit and docket lint configuration differs. '
                         'Run one commit per command.')
        return

    main, target, restage, override, forced = commits[0]
    if restage and not same_worktree(checkout_root(target, override), forced):
        sys.exit('Protected worktree files differ or cannot be verified. '
                 'Stage separately and use plain git commit')
    changes = protected(target)
    if changes:
        require_approval(main, target, changes)


if __name__ == '__main__':
    try:
        payload = json.load(sys.stdin)
        tool = payload['tool_input']
        check(tool.get('command') or tool['cmd'], payload.get('cwd') or os.getcwd())
    except Exception as error:
        sys.exit(f'Cannot verify docket lint approval. Check the index and configuration.\n{error}')
