"""Interactive stages for first-run.sh. All scheduled work stays in routine.py."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import routine


TIMER = 'routine-backup.timer'


def stage(number, purpose):
    print(f'\n[{number}/8] {purpose}')


def confirm(question):
    if input(f'{question} [y/N] ').strip().lower() not in ('yes', 'y'):
        print('Paused. Run the guide again to resume.')
        raise SystemExit(0)


def stop(message):
    raise SystemExit(message)


def private(path, mode):
    info = path.lstat()
    if (path.resolve() != path or info.st_uid != os.getuid() or
            info.st_mode != mode or (stat.S_ISREG(mode) and info.st_nlink != 1)):
        stop(f'Check ownership and permissions on {path.name} (expected {mode & 0o777:04o}).')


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
        stop('Keep the password file outside the vault and its encrypted store.')
    if not os.path.lexists(path):
        if progress.exists():
            stop('Restore the original password file from your off-machine copy before continuing.')
        print('No password file yet. Keep a copy of your new passphrase off this machine.')
        confirm('Create the private password file and save setup progress?')
        if path.parent.resolve() != path.parent:
            stop('Use a private directory without symlinks for the password file.')
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        private(path.parent, stat.S_IFDIR | 0o700)
        # Publish only a successful, nonempty response, without replacing a racing file.
        with tempfile.NamedTemporaryFile(dir=path.parent) as secret:
            subprocess.run(['systemd-ask-password', '--echo=no', '-n', 'New backup passphrase'],
                           stdout=secret, check=True)
            if not os.fstat(secret.fileno()).st_size:
                stop('Empty passphrase. Restart the guide to try again.')
            os.link(secret.name, path)
    private(path, stat.S_IFREG | 0o600)
    if not path.stat().st_size:
        stop('The private password file is empty. Check it before restarting.')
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


def backup(config, state, progress):
    stage(6, 'Preview the changes before writing the first backup.')
    if (progress / 'backup').exists():
        print('First backup already verified.')
        return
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
    print('Review the counts and available space above. Changed media files are replaced in place.')
    confirm('Write and verify the backup on both drives?')
    if routine.run(config, state, True, interactive=True):
        stop('Backup incomplete. Fix the failed job above before restarting the guide.')
    record(progress / 'backup', sample.name)


def drill(config, index, progress):
    receipt = progress / f'restored-{index}'
    if receipt.exists():
        print(f'Drive {index + 1}: full check and restore already passed.')
        return
    sample = Path.home() / f'.routine-backup-test-{progress.name}'
    confirm(f'Drive {index + 1}: run the full check and restore the test file in memory?')
    with routine.mounted(config['drives'][index]) as root:
        restic(config, root, 'check', '--read-data')
        if restic(config, root, 'dump', 'latest', str(sample)) != (progress.name + '\n').encode():
            stop('Restore mismatch. Inspect the backup before continuing.')
    record(receipt, 'Full check passed; restored test file matched.\n')
    print(f'Drive {index + 1}: restored file matches.')


def scheduled():
    return all(subprocess.run(['systemctl', '--user', verb, '--quiet', TIMER]).returncode == 0
               for verb in ('is-enabled', 'is-active'))


def guide(settings, state):
    data = settings.read_bytes()
    config = tomllib.loads(data.decode())
    routine.exclusions(config)
    progress = state / 'first-run' / hashlib.sha256(data).hexdigest()[:20]
    order = choose_drives(config, progress)
    password_file(config, progress)
    for number, index in enumerate(order, 4):
        stage(number, f'Prepare backup drive {index + 1} for encrypted snapshots.')
        prepare(config, index, progress)
    backup(config, state, progress)
    stage(7, 'Read every pack and verify a restore from each drive.')
    for index in order:
        drill(config, index, progress)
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
    with settings.open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        guide(settings, state)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nPaused. Run the guide again to resume.')
    except BlockingIOError:
        stop('Another setup or backup is running. Retry when it finishes.')
    except routine.Failure as error:
        stop(f'Check your settings and mounts: {error}.')
    except subprocess.CalledProcessError as error:
        stop(f'{error.cmd[0]} failed. Resolve the error before restarting.')
    except (OSError, ValueError, TypeError, KeyError) as error:
        stop(f'Check the private config and permissions ({type(error).__name__}).')
