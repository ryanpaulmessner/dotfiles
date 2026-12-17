import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import routine


class BackupTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.store = self.root / 'cipher'
        self.store.mkdir()
        (self.store / 'gocryptfs.conf').write_bytes(b'fixture')
        self.a, self.b = self.root / 'one', self.root / 'two'
        for drive in (self.a, self.b):
            drive.mkdir()
            (drive / '.routine-backup').touch()
        self.config = {
            'cipher': str(self.store),
            'drives': [{'path': str(path), 'uuid': path.name} for path in (self.a, self.b)],
        }
        self.state = self.root / 'state'
        self.source = self.root / 'library'
        self.source.mkdir()
        self.config.update(media={'path': str(self.source), 'uuid': self.source.name},
                           unlocked=str(self.root / 'locked'), exclude=['cache', 'work/**/target'],
                           password_file=str(self.root / 'fixture-password'))
        for drive in self.config['drives']:
            drive['reserve_bytes'] = 0
        self.enterContext(patch.object(Path, 'home', return_value=self.root))
        self.restic = self.enterContext(patch.object(routine, 'restic', return_value='verify=mock'))
        self.mount = self.enterContext(patch.object(routine, 'mount_uuid', side_effect=lambda path, fd: path.name))
        self.notify = self.enterContext(patch.object(routine, 'notify'))

    def run_job(self, apply=True):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = routine.run(self.config, self.state, apply)
        self.assertNotIn(str(self.root), out.getvalue())
        return status, out.getvalue()

    def test_apply_cannot_be_abbreviated(self):
        with (patch('sys.argv', ['routine', '--a']), patch.object(routine, 'run') as run,
              patch.object(Path, 'open', return_value=io.BytesIO()),
              patch.object(routine.os, 'umask'), contextlib.redirect_stderr(io.StringIO()),
              self.assertRaises(SystemExit) as exc):
            routine.main()
        self.assertEqual(2, exc.exception.code)
        run.assert_not_called()

    def test_cipher_never_replaces_a_directory_with_a_file(self):
        conflict = self.a / 'vault-cipher/gocryptfs.conf'
        conflict.mkdir(parents=True)
        status, log = self.run_job()
        self.assertEqual(1, status, log)
        self.assertTrue(conflict.is_dir())

    def test_wrong_id_skips_only_that_drive_and_notifies(self):
        self.config['drives'][0]['uuid'] = 'unexpected'
        status, log = self.run_job()
        self.assertNotEqual(0, status)
        self.assertIn('identity-mismatch', log)
        self.assertFalse((self.a / 'vault-cipher').exists())
        self.assertTrue((self.b / 'vault-cipher/gocryptfs.conf').is_file())
        self.notify.assert_called_once()

    def test_swap_after_identity_does_not_write_to_replacement(self):
        original = self.root / 'original'
        with routine.mounted(self.config['drives'][0]) as pinned:
            self.a.rename(original)
            self.a.mkdir()
            routine.vault(self.config, pinned, True, 'scratch')
        self.assertTrue((original / 'vault-cipher/gocryptfs.conf').exists())
        self.assertFalse((self.a / 'vault-cipher').exists())

    def test_missing_drive_or_marker(self):
        self.a.rename(self.root / 'absent')
        (self.b / '.routine-backup').unlink()
        status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('not-mounted', log)
        self.assertIn('missing-marker', log)
        self.assertFalse(self.a.exists())
        self.assertFalse((self.b / 'vault-cipher').exists())

    def test_unmounted_directory_and_symlink_marker(self):
        self.mount.side_effect = None
        self.mount.return_value = None
        self.assertEqual(1, self.run_job()[0])
        self.assertFalse((self.a / 'vault-cipher').exists())
        self.mount.side_effect = lambda path, fd: path.name
        marker = self.a / '.routine-backup'
        marker.unlink()
        marker.symlink_to(self.b / marker.name)
        (self.b / 'vault-cipher').symlink_to(self.root)
        status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('missing-marker', log)
        self.assertIn('unsafe-target', log)
        self.assertFalse((self.root / 'gocryptfs.conf').exists())

    def test_preview_incremental_and_restore_both(self):
        private = self.store / 'never-log-this'
        private.write_bytes(b'first')
        status, log = self.run_job(False)
        self.assertEqual(0, status)
        self.assertEqual(2, log.count('files=2 bytes=12'))
        self.assertFalse((self.a / 'vault-cipher').exists())
        self.assertEqual(0, self.run_job()[0])
        for drive in (self.a, self.b):
            restored = self.root / 'restore'
            restored.write_bytes((drive / 'vault-cipher' / private.name).read_bytes())
            self.assertEqual(private.read_bytes(), restored.read_bytes())
        status, log = self.run_job()
        self.assertEqual(2, log.count('job=cipher files=0 bytes=0'))
        private.write_bytes(b'revised')
        (self.a / 'vault-cipher/extra').write_bytes(b'keep')
        status, log = self.run_job()
        self.assertEqual(0, status)
        self.assertIn('would-delete=1 retained-bytes=4', log)
        self.assertEqual(b'keep', (self.a / 'vault-cipher/extra').read_bytes())
        for drive in (self.a, self.b):
            old, = drive.glob('versions-*-cipher/never-log-this')
            self.assertEqual(b'first', old.read_bytes())
            self.assertEqual(b'revised', (drive / 'vault-cipher' / private.name).read_bytes())
        for record in self.state.glob('*.log'):
            self.assertNotIn(private.name, record.read_text())
        self.notify.assert_not_called()

    def test_verification_detects_same_size_same_timestamp_corruption(self):
        self.assertEqual(0, self.run_job()[0])
        target = self.a / 'vault-cipher/gocryptfs.conf'
        timestamp = target.stat().st_mtime_ns
        target.write_bytes(b'corrupt')
        routine.os.utime(target, ns=(timestamp, timestamp))
        status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('checksum-mismatch', log)
        self.notify.assert_called_once()

    def test_log_rotation_spares_unrelated_files(self):
        self.state.mkdir()
        for index in range(31):
            (self.state / f'run-20000101T000000.{index:06d}Z.log').touch()
        note = self.state / 'run-not-mine.log'
        note.touch()
        self.assertEqual(0, self.run_job(False)[0])
        self.assertEqual(31, len(list(self.state.glob('*.log'))))
        self.assertTrue(note.exists())

    def test_media_existing_copies_new_placement_and_retention(self):
        for drive in (self.a, self.b):
            library = drive / 'media'
            library.mkdir()
            (library / 'same').write_bytes(b'old')
            (library / 'extra').write_bytes(b'keep')
        (self.source / 'same').write_bytes(b'changed')
        (self.source / 'new').mkdir()
        (self.source / 'new/odd\nname').write_bytes(b'12345')
        (self.source / 'next').write_bytes(b'1234')
        with patch.object(routine, 'available', side_effect=lambda root, drive, cfg: (101 if drive['uuid'] == 'two' else 100, 0)):
            status, log = self.run_job(False)
            self.assertEqual(0, status)
            self.assertFalse((self.b / 'media/new').exists())
            status, log = self.run_job()
        self.assertEqual(0, status, log)
        self.assertEqual(2, log.count('changed=1'))
        self.assertEqual(2, log.count('would-delete=1'))
        self.assertTrue((self.b / 'media/new/odd\nname').exists())
        self.assertTrue((self.a / 'media/next').exists())
        for drive in (self.a, self.b):
            self.assertEqual(b'changed', (drive / 'media/same').read_bytes())
            self.assertEqual(b'keep', (drive / 'media/extra').read_bytes())
        self.assertNotIn('odd', log)

    def test_media_detects_corruption_after_transfer(self):
        (self.source / 'file').write_bytes(b'clean')
        real = routine.rsync

        def corrupt(root, args, **options):
            result = real(root, args, **options)
            if options.get('files') and '--dry-run' not in args:
                (root / 'media/file').write_bytes(b'wrong')
            return result

        with patch.object(routine, 'rsync', side_effect=corrupt):
            status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('checksum-mismatch', log)
        self.notify.assert_called_once()

    def test_media_no_space_or_missing_peer_stops_before_copy(self):
        (self.source / 'first').write_bytes(b'12')
        (self.source / 'second').write_bytes(b'1234')
        with patch.object(routine, 'available', return_value=(3, 0)):
            status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('insufficient-space', log)
        (self.a / '.routine-backup').unlink()
        self.assertEqual(1, self.run_job()[0])
        for drive in (self.a, self.b):
            self.assertFalse((drive / 'media').exists())

    def test_media_never_displaces_an_unrelated_path(self):
        (self.source / 'sub').mkdir()
        (self.source / 'sub/file').touch()
        for drive in (self.a, self.b):
            (drive / 'media').mkdir()
            (drive / 'media/sub').write_bytes(b'retain')
        status, log = self.run_job()
        self.assertEqual(1, status, log)
        for drive in (self.a, self.b):
            self.assertEqual(b'retain', (drive / 'media/sub').read_bytes())

    def test_reserve_before_and_after_initialization(self):
        drive = self.config['drives'][0]
        del drive['reserve_bytes']
        self.config.update(estimated_home_bytes=500, estimated_cipher_bytes=20)
        self.assertEqual(32 * 1024**3 + 520, routine.available(self.a, drive, self.config)[1])
        (self.a / 'home-restic').mkdir()
        (self.a / 'home-restic/config').touch()
        self.assertEqual(32 * 1024**3, routine.available(self.a, drive, self.config)[1])

    def test_media_survives_home_and_vault_failures(self):
        self.restic.side_effect = routine.Failure('home-incomplete', 2)
        (self.store / 'gocryptfs.conf').unlink()
        (self.source / 'copy').touch()
        status, log = self.run_job()
        self.assertEqual(1, status)
        self.assertIn('unreadable=2', log)
        self.assertIn('missing-store', log)
        self.assertTrue(any((d / 'media/copy').exists() for d in (self.a, self.b)))

    def test_unreadable_name_only_appears_in_guide(self):
        self.restic.side_effect = routine.Failure('home-incomplete', 1, items=['private-name'])
        self.assertNotIn('private-name', self.run_job(False)[1])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(1, routine.run(self.config, self.state, False, interactive=True))
        self.assertIn("Check access to 'private-name'", out.getvalue())
        for log in self.state.glob('*.log'):
            self.assertNotIn('private-name', log.read_text())

    def test_restic_arguments_and_unreadable_failure(self):
        password = Path(self.config['password_file'])
        password.touch(mode=0o600)
        (self.a / 'home-restic').mkdir()
        summary = json.dumps(dict(message_type='summary', files_new=3, files_changed=2,
                                  data_added=789, snapshot_id='abc')).encode()
        calls = []
        def fake(args, **kwargs):
            calls.append(args)
            output = summary
            if 'snapshots' in args:
                output = b'[{"id":"old","time":"1"},{"id":"new","time":"2"}]'
            elif 'diff' in args:
                output = b'{"removed":{"files":4}}'
            elif 'check' in args:
                output = b'{"message_type":"summary","num_errors":0}'
            return subprocess.CompletedProcess(args, 0, output, b'')
        with patch.object(routine.subprocess, 'run', side_effect=fake):
            result = real_restic(self.config, self.a, True)
        self.assertIn('files=5 bytes=789 would-delete=4', result)
        backup = next(args for args in calls if 'backup' in args)
        for path in ['locked', 'cipher', 'cache', 'work/**/target', password.name]:
            self.assertIn('--exclude=' + str(self.root / path), backup)
        self.assertTrue(any('check' in args and any(a.startswith('--read-data-subset=') for a in args) for args in calls))
        error = b'{"message_type":"error","item":"private"}\n'
        with patch.object(routine.subprocess, 'run', return_value=subprocess.CompletedProcess([], 3, b'', error)):
            with self.assertRaises(routine.Failure) as caught:
                real_restic(self.config, self.a, True)
        self.assertEqual(1, caught.exception.unreadable)
        self.assertEqual(['private'], caught.exception.items)
        self.assertNotIn('private', str(caught.exception))


real_restic = getattr(routine, 'restic', None)
