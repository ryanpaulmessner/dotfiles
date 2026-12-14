"""Omarchy user backup. Only --apply permits destination writes."""

import argparse
import contextlib
import fcntl
import json
import os
import re
import shutil
import stat
import subprocess
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path


# A failure never cancels unrelated jobs, and later success cannot erase it.
# The final transition produces at most one desktop notification per run.
TRANSITIONS = {
    'running': {'ok': ('running', None), 'error': ('incomplete', None), 'finish': ('done', None)},
    'incomplete': {'ok': ('incomplete', None), 'error': ('incomplete', None), 'finish': ('failed', 'notify')},
}


def step(state, event):
    return TRANSITIONS[state][event]


ITEM_LIMIT = 5


class Failure(Exception):
    """Only constant, non-personal messages may be logged."""

    def __init__(self, reason, unreadable=0, *, items=()):
        super().__init__(reason)
        self.unreadable = unreadable
        self.items = items  # Interactive diagnosis only. Never put it in a log or notification.


def notify():
    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
        subprocess.run(['/usr/bin/omarchy-notification-send', '-u', 'critical',
                        'Routine backup incomplete', 'Check the routine-backup logs and mounts.'],
                       timeout=10, capture_output=True)


def mount_uuid(path, fd):
    result = subprocess.run(['findmnt', '-nro', 'ID,UUID', '-R', '-M', str(path)],
                            capture_output=True, text=True)
    if result.returncode:
        raise Failure('not-mounted')
    # Match the opened directory to the exact mount. Reject nested mounts that
    # could redirect part of the backup to a different filesystem.
    fields = result.stdout.split()
    info = Path(f'/proc/self/fdinfo/{fd}').read_text().splitlines()
    if len(fields) != 2 or f'mnt_id:\t{fields[0]}' not in info:
        raise Failure('unsafe-mount')
    return fields[1]


@contextlib.contextmanager
def mounted(drive, *, source=False):
    path = Path(drive['path'])
    if not path.is_absolute() or path.resolve() != path or not path.is_dir():
        raise Failure('not-mounted')
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if mount_uuid(path, fd) != drive['uuid']:
            raise Failure('identity-mismatch')
        root = Path(f'/proc/self/fd/{fd}')
        marker = root / '.routine-backup'
        if not source and (marker.is_symlink() or not marker.is_file()):
            raise Failure('missing-marker')
        # Children chdir through this pinned descriptor before exec. No fallback
        # to the underlying directory if a mount is detached during the job.
        yield root
    finally:
        os.close(fd)


def rsync(root, args, *, files=None, source_fd=None):
    # No names in stdout. The media list goes via stdin, not argv or a file.
    command = ['rsync', '-ltx', '--modify-window=-1', '--out-format=%i %l']
    data = None
    if files is None:
        command.append('-r')
    else:
        command.extend(['--from0', '--files-from=-', '--no-recursive'])
        data = b''.join(os.fsencode(path) + b'\0' for path in files)
    result = subprocess.run([*command, *args], cwd=root, capture_output=True, input=data,
                            pass_fds=() if source_fd is None else (source_fd,),
                            env={**os.environ, 'LC_ALL': 'C'})
    if result.returncode:
        raise Failure(f'rsync-exit-{result.returncode}', result.stderr.count(b'Permission denied'))
    sizes = [int(row.split()[1]) for row in result.stdout.splitlines() if row[1:2] in (b'f', b'L')]
    return len(sizes), sum(sizes)


def vault(config, root, apply, stamp):
    source = Path(config['cipher'])
    unlocked = Path(config['unlocked'])
    if (not source.is_absolute() or source.is_relative_to(unlocked) or
            source.resolve() != source or source.is_mount()):
        raise Failure('unsafe-store')
    header = source / 'gocryptfs.conf'
    if header.is_symlink() or not header.is_file():
        raise Failure('missing-store')
    target = root / 'vault-cipher'
    versions = f'versions-{stamp}-cipher'
    if target.is_symlink() or (target.exists() and not target.is_dir()) or os.path.lexists(root / versions):
        raise Failure('unsafe-target')
    src, dest = f'{source}/', 'vault-cipher/'
    extra = (0, 0)
    if target.exists():
        # --backup-dir protects displaced files, not an empty directory that
        # rsync replaces with a file. Reject type changes before copying.
        for directory, dirs, files in os.walk(source):
            relative = Path(directory).relative_to(source)
            for name in dirs + files:
                entry = relative / name
                try:
                    current = (target / entry).lstat()
                except FileNotFoundError:
                    continue
                if stat.S_IFMT(current.st_mode) != stat.S_IFMT((source / entry).lstat().st_mode):
                    raise Failure('cipher-type-conflict')
        extra = rsync(root, ['--dry-run', '--ignore-existing', dest, src])
    options = ['--backup', f'--backup-dir=../{versions}'] if apply else ['--dry-run']
    count, size = rsync(root, [*options, src, dest])
    if apply and rsync(root, ['--dry-run', '--checksum', src, dest]) != (0, 0):
        raise Failure('checksum-mismatch')
    return (f'files={count} bytes={size} would-delete={extra[0]} retained-bytes={extra[1]} '
            f'verify={"passed" if apply else "not-run"}')


def exclusions(config):
    home = Path.home()
    paths = []
    for key in ('unlocked', 'cipher', 'password_file'):
        if not isinstance(config.get(key), str):
            raise Failure(f'unsafe-{key}')
        path = Path(config[key])
        if not path.is_relative_to(home) or path == home or '..' in path.parts or re.search(r'[*?\[\\$]', str(path)):
            raise Failure(f'unsafe-{key}')
        paths.append(path)
    for pattern in config['exclude']:
        if not pattern or Path(pattern).is_absolute() or '..' in Path(pattern).parts:
            raise Failure('unsafe-exclude')
        paths.append(home / pattern)
    return paths


def restic(config, root, apply):
    repo = root / 'home-restic'
    if repo.is_symlink() or not repo.is_dir() or any(p.is_symlink() for p in repo.iterdir()):
        raise Failure('initialize-repository')
    password = Path(config['password_file'])
    if (password.resolve() != password or not password.is_file() or
            password.stat().st_mode & 0o077 or password.stat().st_uid != os.getuid()):
        raise Failure('unsafe-password-file')
    command = ['restic', '--json', '--repo', './home-restic', '--password-file', str(password)]
    if not apply:
        command.extend(['--no-lock', '--no-cache'])

    def invoke(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith('RESTIC_')}
        result = subprocess.run([*command, *args], cwd=root, capture_output=True, env=env)
        if result.returncode:
            errors = 0
            items = []
            for line in (result.stderr + b'\n' + result.stdout).splitlines():
                if re.search(rb'"message_type"\s*:\s*"error"', line):
                    errors += 1
                    # Keep one extra distinct name to signal truncation, but count every error.
                    if args[0] == 'backup' and len(items) <= ITEM_LIMIT:
                        with contextlib.suppress(ValueError, AttributeError):
                            item = json.loads(line).get('item')
                            if isinstance(item, str) and item and item not in items:
                                items.append(item)
            raise Failure(f'restic-{args[0]}-exit-{result.returncode}',
                          max(errors, int(result.returncode == 3)), items=items)
        if args[0] == 'snapshots':
            return json.loads(result.stdout)
        return json.loads(result.stdout.splitlines()[-1])

    options = [f'--exclude={path}' for path in exclusions(config)]
    if not apply:
        options.append('--dry-run')
    summary = invoke('backup', '--one-file-system', *options, str(Path.home()))
    if summary['message_type'] != 'summary' or (apply and not summary.get('snapshot_id')):
        raise Failure('missing-snapshot')
    files = summary['files_new'] + summary['files_changed']
    result = f'files={files} bytes={summary["data_added"]}'
    if not apply:
        return result + ' would-delete=unknown verify=not-run'
    part = datetime.now().date().toordinal() % 30 + 1
    check = invoke('check', f'--read-data-subset={part}/30')
    if check['message_type'] != 'summary' or check['num_errors']:
        raise Failure('repository-errors')
    snapshots = invoke('snapshots', '--latest', '2')
    removed = 0
    if len(snapshots) == 2:
        before, after = sorted(snapshots, key=lambda item: item['time'])
        diff = invoke('diff', before['id'], after['id'])
        removed = diff['removed']['files']
    return f'{result} would-delete={removed} verify=check+{part}/30'


def inventory(root):
    """Media trees must be plain files and directories, including on receivers."""
    entries = {}
    unreadable = 0

    def denied(_):
        nonlocal unreadable
        unreadable += 1

    for directory, dirs, files in os.walk(root, onerror=denied):
        for name in dirs + files:
            path = Path(directory) / name
            if path.is_symlink():
                raise Failure('unsafe-media-link')
        for name in files:
            path = Path(directory) / name
            if not path.is_file():
                raise Failure('unsafe-media-entry')
            if not os.access(path, os.R_OK):
                unreadable += 1
            info = path.stat()
            entries[path.relative_to(root)] = info.st_size, info.st_mtime_ns
    if unreadable:
        raise Failure('incomplete-inventory', unreadable)
    return entries


def available(root, drive, config):
    free = shutil.disk_usage(root).free
    reserve = drive.get('reserve_bytes')
    if reserve is None:
        reserve = 32 * 1024**3
        if not (root / 'home-restic/config').is_file():
            reserve += config['estimated_home_bytes'] + config['estimated_cipher_bytes']
    if not isinstance(reserve, int) or reserve < 0:
        raise Failure('invalid-reserve')
    return free, reserve


def plan_media(source, copies, room):
    # Account for existing updates first. Keep space for rsync's temporary file
    # even if it replaces an equally large file. No writes until both plans fit.
    plans = [[], []]
    new = []
    for path, metadata in sorted(source.items()):
        present = False
        for i, copy in enumerate(copies):
            if path in copy:
                present = True
                if copy[path] != metadata:
                    plans[i].append(path)
                    room[i] -= metadata[0]
        if not present:
            new.append(path)
    for path in new:
        i = 0 if room[0] >= room[1] else 1
        plans[i].append(path)
        room[i] -= source[path][0]
    if min(room) < 0:
        raise Failure('insufficient-space')
    return plans


def transfer_media(source, root, paths, apply):
    if not paths:
        return
    # rsync can remove a file to create an implied directory even without
    # --delete. A type conflict is never an approved media refresh.
    for path in paths:
        target = root / 'media' / path
        if target.is_dir() or target.is_symlink():
            raise Failure('media-type-conflict')
        for parent in path.parents:
            directory = root / 'media' / parent
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                raise Failure('media-type-conflict')
    args = [f'{source}/', 'media/']
    options = dict(files=paths, source_fd=int(source.name))
    rsync(root, args if apply else ['--dry-run', *args], **options)
    if apply and rsync(root, ['--dry-run', '--checksum', *args], **options) != (0, 0):
        raise Failure('checksum-mismatch')


def media(config, apply, job):
    with contextlib.ExitStack() as stack:
        plans = None
        with job('both', 'media-plan') as report:
            source = stack.enter_context(mounted(config['media'], source=True))
            roots = [stack.enter_context(mounted(d)) for d in config['drives']]
            room = []
            copies = []
            for i, (root, drive) in enumerate(zip(roots, config['drives']), 1):
                free, reserve = available(root, drive, config)
                report.append(f'free{i}={free} reserve{i}={reserve}')
                room.append(free - reserve)
                target = root / 'media'
                if target.is_symlink() or (target.exists() and not target.is_dir()):
                    raise Failure('unsafe-media-target')
                copies.append(inventory(target) if target.exists() else {})
            files = inventory(source)
            plans = plan_media(files, copies, room)
            report.append('planned')
        if plans is None:
            return
        for i, (root, copy, paths) in enumerate(zip(roots, copies, plans), 1):
            with job(i, 'media') as report:
                changed = sum(path in copy for path in paths)
                extra = copy.keys() - files.keys()
                report.append(f'files={len(paths)} bytes={sum(files[p][0] for p in paths)} '
                              f'changed={changed} would-delete={len(extra)} retained-bytes={sum(copy[p][0] for p in extra)}')
                transfer_media(source, root, paths, apply)
                report.append('verify=passed' if apply else 'verify=not-run')


def guide_summary(index, name, parts):
    fields = dict(field.split('=', 1) for part in parts for field in part.split() if '=' in field)
    if fields.get('error') in ('missing-store', 'unsafe-store'):
        return ('Check cipher: use the encrypted store folder containing gocryptfs.conf, '
                'outside unlocked, without symlinks or a mount point.')
    if 'error' in fields:
        return f'Drive {index}, {name}: failed ({fields["error"]}).'
    if name == 'media-plan':
        return 'Media space after reserve: ' + ', '.join(
            f'drive {i}: {(int(fields[f"free{i}"]) - int(fields[f"reserve{i}"])) / 1024**3:.1f} GiB'
            for i in (1, 2))
    size = int(fields['bytes']) / 1024**2
    result = f'Drive {index}, {name}: {fields["files"]} new or changed ({size:,.1f} MiB)'
    if fields.get('changed'):
        result += f', {fields["changed"]} replacements'
    if fields['would-delete'] != 'unknown':
        result += f', {fields["would-delete"]} retained'
    if fields['verify'] != 'not-run':
        result += ', verified'
    return result


def run(config, state, apply, *, interactive=False):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    status = 'running'
    home_items = {}

    @contextlib.contextmanager
    def job(index, name):
        nonlocal status
        start = time.monotonic()
        parts = [f'{"apply" if apply else "preview"} drive={index} job={name}']
        unreadable = 0
        try:
            yield parts
        except (Failure, OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            status, _ = step(status, 'error')
            reason = str(exc) if isinstance(exc, Failure) else type(exc).__name__
            unreadable = getattr(exc, 'unreadable', int(isinstance(exc, PermissionError)))
            if interactive and name == 'home' and isinstance(exc, Failure):
                home_items.update(dict.fromkeys(exc.items))
            parts.append(f'incomplete error={reason} verify=failed')
        else:
            status, _ = step(status, 'ok')
        parts.append(f'unreadable={unreadable} seconds={time.monotonic() - start:.2f}')
        line = ' '.join(parts)
        print(line, file=log, flush=True)
        print(guide_summary(index, name, parts) if interactive else line, flush=True)

    with (state / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        drives = config['drives']
        if len(drives) != 2 or len({d['uuid'] for d in [*drives, config['media']]}) != 3:
            raise Failure('invalid-drives')
        with (state / f'run-{stamp}.log').open('x') as log:
            for index, drive in enumerate(drives, 1):
                with job(index, 'cipher') as report, mounted(drive) as root:
                    report.append(vault(config, root, apply, stamp))
                with job(index, 'home') as report, mounted(drive) as root:
                    report.append(restic(config, root, apply))
            if home_items:
                for item in list(home_items)[:ITEM_LIMIT]:
                    print(f'Check access to {item!r} as your regular user.')
                if len(home_items) > ITEM_LIMIT:
                    print(f'Only the first {ITEM_LIMIT} unreadable items are shown.')
                print('If these items should belong to you, use sudo to take ownership. '
                      'To skip them instead, add their paths relative to home to exclude in config.toml. '
                      'Changing config.toml starts a new setup record; inspect existing repositories first.')
            media(config, apply, job)
        logs = sorted(p for p in state.iterdir() if re.fullmatch(r'run-\d{8}T\d{6}\.\d{6}Z\.log', p.name))
        for old in logs[:-30]:
            old.unlink()
    status, effect = step(status, 'finish')
    if effect == 'notify':
        notify()
    return int(status == 'failed')


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    config_dir = Path(os.getenv('XDG_CONFIG_HOME') or Path.home() / '.config')
    state_dir = Path(os.getenv('XDG_STATE_HOME') or Path.home() / '.local/state')
    try:
        with (config_dir / 'routine-backup/config.toml').open('rb') as stream:
            config = tomllib.load(stream)
        return run(config, state_dir / 'routine-backup', args.apply)
    except (Failure, OSError, ValueError, KeyError, TypeError):
        print('Backup unavailable: check configuration, state directory and concurrent runs.')
        notify()
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
