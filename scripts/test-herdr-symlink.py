"""Exercise the config-file helper and stock refreshes only in a scratch home."""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading

root = Path(__file__).resolve().parents[1]
stock = Path('/usr/share/omarchy')
if not stock.is_dir():
    raise SystemExit('Run on Omarchy.')

with tempfile.TemporaryDirectory(dir=root) as tmp:
    home = Path(tmp)
    repo = home / 'dotfiles'
    config = home / '.config'
    app = config / 'herdr-app'
    env = dict(PATH=os.environ['PATH'], HOME=tmp, XDG_CONFIG_HOME=str(config), OMARCHY_PATH=str(stock))
    repo.mkdir()

    def run(*args, check=True):
        return subprocess.run(args, cwd=repo, env=env, check=check, capture_output=True, text=True)

    tracked = subprocess.check_output(
        ['git', 'ls-files', 'config/herdr-app', 'config/ghostty', 'config/tmux'], cwd=root, text=True)
    for name in tracked.splitlines():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / name, repo / name)
    run('git', 'init', '-q')
    run('git', 'add', '.')
    helper = ('bash', root / 'scripts/config-files.sh')
    plan = run(*helper, 'plan').stdout
    assert 'skip herdr\n' in plan and 'skip herdr-core\n' in plan and not config.exists()
    app.mkdir(parents=True)
    (app / 'keys.json').write_text('old')
    (app / 'settings.json').write_text('local')
    (app / 'view.json').write_text('state')
    (app / 'mods').mkdir()
    mod = app / 'mods/leader'
    for path in (app / 'mods/copy', mod):
        path.symlink_to(repo / 'config/herdr-app/mods' / path.name)
    for path in (config / 'ghostty', config / 'tmux', config / 'herdr', config / 'herdr-core'):
        path.symlink_to(repo / 'config' / path.relative_to(config))
        result = run(*helper, 'link', check=False)
        assert result.returncode and 'Migrate directory link' in result.stderr
        path.unlink()
    assert not (app / 'AGENTS.local.md').exists() and mod.is_symlink()
    assert run(*helper, 'check', check=False).returncode
    sock = app / 'herdr-app.sock'
    with socket.socket(socket.AF_UNIX) as server, socket.socket(socket.AF_UNIX) as client:
        server.bind(str(sock))
        server.listen(1)
        before = (app.stat().st_ino, sock.stat().st_ino)
        stopped = threading.Event()

        def read_live_files():
            while not stopped.is_set():
                for name in ('keys.json', 'settings.json', 'mods/leader/main.js', 'mods/copy/mod.json'):
                    assert (app / name).read_bytes()

        with ThreadPoolExecutor(max_workers=1) as pool:
            reader = pool.submit(read_live_files)
            try:
                run(*helper, 'link')
            finally:
                stopped.set()
            reader.result()
        assert not run(*helper, 'link').stdout
        run(*helper, 'check')
        assert before == (app.stat().st_ino, sock.stat().st_ino)
        client.connect(str(sock))
        with server.accept()[0] as peer:
            client.sendall(b'ok')
            assert peer.recv(2) == b'ok'
    assert not mod.is_symlink() and not (app / 'mods/copy').is_symlink()
    backup, = config.glob('herdr-backup.*/keys.json')
    assert backup.read_text() == 'old' and (app / 'view.json').read_text() == 'state'
    assert (backup.parent / 'settings.json').read_text() == 'local'
    assert (backup.parent / 'leader.mod').is_symlink()
    assert not (config / 'herdr').exists() and not (config / 'herdr-core').exists()
    for name in tracked.splitlines():
        if name.startswith('config/herdr-app/'):
            target = config / name.removeprefix('config/')
            assert target.is_symlink() and target.samefile(repo / name)
    (mod / 'generated.d.ts').touch()
    (app / 'view.json').write_text('new')
    (config / 'ghostty/config.local').touch()
    assert 'Preserving symlink' in run(stock / 'bin/omarchy-refresh-herdr-app').stdout
    for path in ('ghostty/config', 'tmux/tmux.conf'):
        assert not (config / path).is_symlink()
        run(stock / 'bin/omarchy-refresh-config', path)
        assert run(*helper, 'check', check=False).returncode
        run(*helper, 'link')
        run(*helper, 'check')
    assert not run('git', 'ls-files', '--others').stdout
    run('git', 'diff', '--exit-code')
    (app / 'settings.json').write_text('{}')
    assert run('git', 'diff', '--name-only').stdout == 'config/herdr-app/settings.json\n'
    print('PASS: plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through')
