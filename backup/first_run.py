"""Interactive stages for first-run.sh. All scheduled work stays in routine.py."""

from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import routine


TIMER = 'routine-backup.timer'
BACKUP_OK = 'First backup verified.\n'
RESTORE_OK = 'Full check passed; restored test file matched.\n'


def stage(number, purpose):
    print(f'\n[{number}/8] {purpose}')


def confirm(question):
    if input(f'{question} [y/N] ').strip().lower() not in ('yes', 'y'):
        print('Paused. Run the guide again to resume.')
        raise SystemExit(0)


def stop(message):
    raise SystemExit(message)


def private(path, mode, label=None):
    info = path.lstat()
    if (path.resolve() != path or info.st_uid != os.getuid() or
            info.st_mode != mode or (stat.S_ISREG(mode) and info.st_nlink != 1)):
        stop(f'Check ownership and permissions on {label or path.name} (expected {mode & 0o777:04o}).')


def choose_drives(config, progress):
    drives = config['drives']
    if len(drives) != 2 or len({d['uuid'] for d in [config['media'], *drives]}) != 3:
        stop('Check the private config: the library and both backups need distinct drives.')
    for index, drive in enumerate([config['media'], *drives]):
        role = f'  {index}' if index else 'Library (source only)'
        try:
            with routine.mounted(drive, source=True) as root:
                if index:
                    prepared(root, progress / f'repository-{index - 1}')
                info = subprocess.check_output(['findmnt', '-J', '-o', 'SIZE,LABEL', '-M', drive['path']])
                disk, = json.loads(info)['filesystems']
        except (OSError, routine.Failure, subprocess.CalledProcessError):
            stop(f'{role}: connect the configured drive at {drive["path"]} and check its mount and UUID.')
        print(f'{role}: {disk["size"]}  {disk["label"] or "unlabelled"!r}  {drive["path"]!r}')
    print('Both backups get home and the encrypted store. Media is split between them.')
    for index in (0, 1):
        if (progress / f'repository-{index}').is_file():
            print('Resuming your saved setup.')
            return index, 1 - index
    first = input('Pick the first backup drive (1 or 2): ').strip()
    if first not in ('1', '2'):
        raise SystemExit(0)
    return (0, 1) if first == '1' else (1, 0)


def password_file(config, progress):
    stage(3, 'Protect the home snapshots with one passphrase for both drives.')
    path = Path(config['password_file'])
    if any(path.is_relative_to(config[key]) for key in ('cipher', 'unlocked')):
        stop('Set password_file to a file outside the vault and its encrypted store.')
    if not os.path.lexists(path):
        if progress.exists():
            stop('Restore the original password_file from your off-machine copy before continuing.')
        print('No password file yet. Keep a copy of your new passphrase off this machine.')
        confirm('Create the private password file and save setup progress?')
        if path.parent.resolve() != path.parent:
            stop('Use a private directory without symlinks for password_file.')
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        private(path.parent, stat.S_IFDIR | 0o700, 'the password_file folder')
        # Publish only a successful, nonempty response, without replacing a racing file.
        with tempfile.NamedTemporaryFile(dir=path.parent) as secret:
            subprocess.run(['systemd-ask-password', '--echo=no', '-n', 'New backup passphrase'],
                           stdout=secret, check=True)
            if not os.fstat(secret.fileno()).st_size:
                stop('Empty passphrase. Restart the guide to try again.')
            os.link(secret.name, path)
    private(path, stat.S_IFREG | 0o600, 'password_file')
    if not path.stat().st_size:
        stop('password_file is empty. Restore the passphrase before restarting.')
    print('Private password file ready (0600).')


def restic(config, root, *args):
    command = ['restic', '--repo', './home-restic', '--password-file', config['password_file']]
    return subprocess.check_output([*command, *args], cwd=root,
                                   env={k: v for k, v in os.environ.items() if not k.startswith('RESTIC_')})


def repository_id(root):
    repo = root / 'home-restic'
    if (repo.is_symlink() or not repo.is_dir() or any(p.is_symlink() for p in repo.iterdir())
            or not (repo / 'config').is_file()):
        stop('Inspect the incomplete repository. Nothing will be overwritten.')
    return hashlib.sha256((repo / 'config').read_bytes()).hexdigest()


def record(path, value):
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
        tmp.write(value.encode())
        tmp.flush()
        os.link(tmp.name, path)


def prepared(root, receipt):
    marker = root / '.routine-backup'
    if receipt.is_file():
        if marker.is_symlink() or not marker.is_file() or receipt.read_text() != repository_id(root):
            stop('Marker or repository changed. Inspect this drive before continuing.')
        return True
    if os.path.lexists(marker) or os.path.lexists(root / 'home-restic'):
        stop('Existing marker or repository. Inspect this drive; the guide will not overwrite it.')
    return False


def prepare(config, index, progress):
    drive = config['drives'][index]
    receipt = progress / f'repository-{index}'
    with routine.mounted(drive, source=True) as root:
        if prepared(root, receipt):
            print('Already prepared by this guide.')
            return
        print(f'No marker or repository at {drive["path"]!r}.')
        confirm('Create both here and save progress?')
        (root / '.routine-backup').touch(exist_ok=False)
        (root / 'home-restic').mkdir()
        restic(config, root, 'init')
        record(receipt, repository_id(root))
        print('Repository initialized.')


def preview(config, state, progress):
    stage(6, 'Preview the changes before writing the first backup.')
    sample = Path.home() / f'.routine-backup-test-{progress.name}'
    print('Home exclusions: unlocked view, encrypted store, password file, plus:')
    for pattern in config['exclude']:
        print(f'  {pattern!r}')
    print('The guide uses a tiny test file in home to prove both restores work.')
    confirm('Prepare the test file and run a logged preview?')
    if not os.path.lexists(sample):
        record(sample, progress.name + '\n')
    if sample.is_symlink() or not sample.is_file() or sample.read_bytes() != (progress.name + '\n').encode():
        stop('The restore test file changed. Inspect it before continuing.')
    if routine.run(config, state, False, interactive=True):
        stop('Preview incomplete. Fix the failed job above before restarting the guide.')


def backup(config, state, progress):
    print('Review the counts and available space above. Changed media files are replaced in place.')
    confirm('Write and verify the backup on both drives?')
    if routine.run(config, state, True, interactive=True):
        stop('Backup incomplete. Fix the failed job above before restarting the guide.')
    record(progress / 'backup', BACKUP_OK)


def drill(config, index, progress):
    receipt = progress / f'restored-{index}'
    sample = Path.home() / f'.routine-backup-test-{progress.name}'
    confirm(f'Drive {index + 1}: run the full check and restore the test file in memory?')
    with routine.mounted(config['drives'][index]) as root:
        restic(config, root, 'check', '--read-data')
        if restic(config, root, 'dump', 'latest', str(sample)) != (progress.name + '\n').encode():
            stop('Restore mismatch. Inspect the backup before continuing.')
    record(receipt, RESTORE_OK)
    print(f'Drive {index + 1}: restored file matches.')


def scheduled():
    return all(subprocess.run(['systemctl', '--user', verb, '--quiet', TIMER]).returncode == 0
               for verb in ('is-enabled', 'is-active'))


def schedule(settings, data):
    stage(8, 'Schedule nightly backups at 03:30 with catch-up at login.')
    if not scheduled():
        print('The timer needs setup.')
        confirm('Install the backup job and enable the timer now?')
        if settings.read_bytes() != data:
            stop('The private config changed. Restart the guide.')
        subprocess.run(['task', 'dot:backup-enable'], check=True)
        if not scheduled():
            stop('Check the timer: systemctl --user status routine-backup.timer')
    print('Backup verified, both restores passed, timer enabled and active.')
    subprocess.run(['systemctl', '--user', 'list-timers', TIMER], check=True)


# A successful effect adds its name to done. Only repository, backup and
# restore receipts survive a restart: an unfinished backup needs a fresh preview.
REPOSITORIES = {'repository-0', 'repository-1'}
RESTORES = {'restored-0', 'restored-1'}


def step(done, order):
    if ('backup' in done and not REPOSITORIES <= done) or (done & RESTORES and 'backup' not in done):
        return 'inconsistent'
    first, second = order
    transitions = (
        ('password', True),
        (f'repository-{first}', 'password' in done),
        (f'repository-{second}', f'repository-{first}' in done),
        ('preview', REPOSITORIES <= done and 'backup' not in done),
        ('backup', 'preview' in done),
        (f'restored-{first}', 'backup' in done),
        (f'restored-{second}', f'restored-{first}' in done),
        ('timer', RESTORES <= done),
    )
    return next((effect for effect, ready in transitions if ready and effect not in done), None)


def offer_password_file(settings, lock, data, config, stack):
    print('password_file is a placeholder. Use an absolute file path under home, outside both vault folders.')
    confirm('Save password_file as a file named passphrase beside config.toml?')
    private(settings.parent, stat.S_IFDIR | 0o700, 'the settings folder for password_file')
    default = settings.parent / 'passphrase'
    config['password_file'] = str(default)
    routine.exclusions(config)
    if any(default.is_relative_to(config[key]) for key in ('cipher', 'unlocked')):
        stop('Set password_file manually to a file outside both vault folders.')

    # Preserve comments and formatting. Refuse ambiguous edits rather than reserialize private TOML.
    line = rb'''(?m)^([ \t]*password_file[ \t]*=[ \t]*)(["'])<[^<>\r\n]*>\2'''
    value = json.dumps(str(default), ensure_ascii=False).encode()
    updated, count = re.subn(line, lambda match: match[1] + value, data)
    if count != 1 or tomllib.loads(updated.decode()) != config:
        stop('Set password_file manually in config.toml and restart the guide.')

    # Hold both inode locks through the rest of setup, including the atomic replacement.
    folder = stack.enter_context(tempfile.TemporaryDirectory(dir=settings.parent))
    path = Path(folder) / 'config.toml'
    replacement = stack.enter_context(path.open('xb'))
    fcntl.flock(replacement, fcntl.LOCK_EX | fcntl.LOCK_NB)
    replacement.write(updated)
    replacement.flush()
    private(settings, stat.S_IFREG | 0o600)
    if not os.path.samefile(lock.fileno(), settings) or settings.read_bytes() != data:
        stop('The private config changed. Restart the guide.')
    path.replace(settings)
    return updated


def guide(settings, state, data, config):
    progress = state / 'first-run' / hashlib.sha256(data).hexdigest()[:20]
    order = choose_drives(config, progress)
    done = {key for key in REPOSITORIES if (progress / key).is_file()}
    for key in RESTORES | {'backup'}:
        receipt = progress / key
        if os.path.lexists(receipt):
            private(receipt, stat.S_IFREG | 0o600)
            if receipt.read_text() != (BACKUP_OK if key == 'backup' else RESTORE_OK):
                stop('Inconsistent setup records. Inspect the first-run directory before continuing.')
            done.add(key)
    if 'backup' in done:
        print('First backup already verified.')
    for index in order:
        if f'restored-{index}' in done:
            print(f'Drive {index + 1}: full check and restore already passed.')
    while effect := step(done, order):
        match effect:
            case 'password':
                try:
                    password_file(config, progress)
                except (OSError, ValueError):
                    stop('Check password_file: use a regular file (0600) in a private folder (0700) '
                         'you own, without symlinks. Check that you can access the folder.')
            case 'repository-0' | 'repository-1':
                index = int(effect[-1])
                stage(4 + order.index(index), f'Prepare backup drive {index + 1} for encrypted snapshots.')
                prepare(config, index, progress)
            case 'preview':
                preview(config, state, progress)
            case 'backup':
                backup(config, state, progress)
            case 'restored-0' | 'restored-1':
                stage(7, 'Check all backup data and verify a restore.')
                drill(config, int(effect[-1]), progress)
            case 'timer':
                schedule(settings, data)
            case _:
                stop('Inconsistent setup records. Inspect the first-run directory before continuing.')
        done.add(effect)


def main():
    if not os.getuid() or not os.geteuid():
        stop('Run as your regular user.')
    os.umask(0o077)
    stage(2, 'Match your private settings to the mounted drives.')
    settings = Path(os.getenv('XDG_CONFIG_HOME') or Path.home() / '.config') / 'routine-backup/config.toml'
    state = Path(os.getenv('XDG_STATE_HOME') or Path.home() / '.local/state') / 'routine-backup'
    if not settings.is_file():
        stop(f'Restore your private config.toml to {settings} before restarting.')
    private(settings, stat.S_IFREG | 0o600)
    with ExitStack() as stack:
        lock = stack.enter_context(settings.open('rb'))
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not os.path.samefile(lock.fileno(), settings):
            stop('The private config changed. Restart the guide.')
        data = lock.read()
        config = tomllib.loads(data.decode())
        if re.fullmatch(r'<[^<>]*>', str(config.get('password_file'))):
            data = offer_password_file(settings, lock, data, config, stack)
        else:
            routine.exclusions(config)
        guide(settings, state, data, config)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nPaused. Run the guide again to resume.')
    except BlockingIOError:
        stop('Another setup or backup is running. Retry when it finishes.')
    except routine.Failure as error:
        for key, purpose in [('unlocked', 'the unlocked vault folder'), ('cipher', 'the encrypted store folder'),
                             ('password_file', 'a private passphrase file outside both vault folders')]:
            if str(error) == f'unsafe-{key}':
                stop(f'Set {key} in config.toml to an absolute path under home for {purpose}. '
                     r'Do not use .., *, ?, [, \ or $.')
        if str(error) == 'unsafe-exclude':
            stop('Set exclude to a list of nonempty patterns relative to home, without .. components.')
        stop(f'Check your settings and mounts: {error}.')
    except subprocess.CalledProcessError as error:
        stop(f'{error.cmd[0]} failed. Resolve the error before restarting.')
    except (OSError, ValueError, TypeError, KeyError) as error:
        stop(f'Check the private config and permissions ({type(error).__name__}).')
