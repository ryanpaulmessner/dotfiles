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
    shutil.copy(root / 'Taskfile.dist.yml', repo)
    shutil.copy(root / '.typos.toml', repo)
    shutil.copy(root / '.gitignore', repo)
    shutil.copytree(root / 'taskfiles', repo / 'taskfiles')
    (repo / 'scripts').mkdir()
    shutil.copy(root / 'scripts/config-files.sh', repo / 'scripts')
    migrate = ('task', '--silent', 'dot:migrate-links')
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
    # The old folders pointed at the checkout, including machine-local files.
    for tool in ('ghostty', 'tmux', 'herdr'):
        (config / tool).symlink_to(repo / 'config' / tool)
    (config / 'ghostty/config.local').write_text('keep local')
    (config / 'tmux/plugins').mkdir()
    (config / 'tmux/plugins/state').write_text('keep plugin')
    plugin = Path('tmux/plugins/example')
    run('git', 'init', '-q', config / plugin)
    (config / plugin / 'README.md').write_text('seper' + 'ately')
    subprocess.run(['typos', '--format', 'brief', 'config'], cwd=repo, check=True)
    for name in ('copy', 'leader'):
        (app / 'mods' / name / 'jsconfig.json').write_text('{}')
    for path in (config / 'herdr-core', config / 'herdr', config / 'tmux', app / 'mods', app):
        original = path.with_name(path.name + '.original')
        if path.is_symlink() or path.exists():
            path.rename(original)
        path.symlink_to(home / 'unrelated')
        result = run(*migrate, check=False)
        assert result.returncode and 'unexpected' in result.stderr.lower(), result
        assert (config / 'ghostty').is_symlink() and not list(config.glob('config-links.*'))
        path.unlink()
        if original.is_symlink() or original.exists():
            original.rename(path)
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
                for name in ('ghostty/config', 'ghostty/config.local', 'tmux/tmux.conf', 'tmux/plugins/state'):
                    assert (config / name).read_bytes()

        with ThreadPoolExecutor(max_workers=1) as pool:
            reader = pool.submit(read_live_files)
            try:
                result = run(*migrate, check=False)
                assert result.returncode == 0 and 'verified' in result.stdout.lower(), result
                assert result.stdout.index('Found the old ghostty link') < result.stdout.index('Backups:')
                assert 'Will link herdr-app/keys.json' in result.stdout
            finally:
                stopped.set()
            reader.result()
        assert 'nothing to do' in run(*migrate).stdout.lower()
        assert not run(*helper, 'link').stdout
        run(*helper, 'check')
        assert before == (app.stat().st_ino, sock.stat().st_ino)
        client.connect(str(sock))
        with server.accept()[0] as peer:
            client.sendall(b'ok')
            assert peer.recv(2) == b'ok'
    assert not mod.is_symlink() and not (app / 'mods/copy').is_symlink()
    backups, = config.glob('config-links.*')
    assert (backups / 'herdr.link').is_symlink() and not (config / 'herdr').is_symlink()
    for tool in ('ghostty', 'tmux'):
        assert not (config / tool).is_symlink() and (backups / (tool + '.link')).is_symlink()
    assert (backups / 'ghostty.snapshot/config.local').read_text() == 'keep local'
    assert (config / 'tmux/plugins/state').read_text() == 'keep plugin'
    assert (config / 'ghostty/config.local').read_text() == 'keep local'
    subprocess.run(['typos', '--format', 'brief', 'config'], cwd=repo, check=True)
    for path in (plugin, 'tmux/plugins/state', 'ghostty/config.local',
                 'herdr-app/mods/copy/jsconfig.json', 'herdr-app/mods/leader/jsconfig.json'):
        assert not (repo / 'config' / path).exists(), path
        assert f'Moved config/{path}' in result.stdout
        saved = backups / 'leftovers' / path
        if path == plugin:
            assert (saved / '.git/HEAD').is_file()
            saved /= 'README.md'
        assert saved.read_bytes() == (config / saved.relative_to(backups / 'leftovers')).read_bytes()
    # An earlier migration copied these files but left the originals behind.
    leftover = repo / 'config' / plugin
    shutil.copytree(config / plugin, leftover)
    (leftover / 'README.md').write_text('different')
    failed = run(*migrate, check=False)
    assert failed.returncode and str(plugin) in failed.stderr and leftover.is_dir()
    shutil.copy(config / plugin / 'README.md', leftover)
    rerun = run(*migrate)
    second, = set(config.glob('config-links.*')) - {backups}
    assert f'Backups: {second}' in rerun.stdout and f'Moved config/{plugin}' in rerun.stdout
    assert not leftover.exists() and (second / 'leftovers' / plugin / '.git/HEAD').is_file()
    assert 'nothing to do' in run(*migrate).stdout.lower()
    assert set(config.glob('config-links.*')) == {backups, second}
    backup = backups / 'herdr-app/keys.json'
    assert backup.read_text() == 'old' and (app / 'view.json').read_text() == 'state'
    assert (backup.parent / 'settings.json').read_text() == 'local'
    assert (backups / 'leader.mod').is_symlink()
    assert not (config / 'herdr').exists() and not (config / 'herdr-core').exists()
    for name in tracked.splitlines():
        if name.endswith('.mac.json'):
            assert not (config / name.removeprefix('config/')).exists()
        elif name.startswith('config/herdr-app/'):
            target = config / name.removeprefix('config/')
            assert target.is_symlink() and target.samefile(repo / name)
    (config / 'herdr').mkdir()
    (config / 'herdr/config.toml').write_text('stock')
    assert 'nothing to do' in run(*migrate).stdout.lower()
    assert (config / 'herdr/config.toml').read_text() == 'stock'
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
    # A missing file, link back or same-named file inside a directory is not a copy.
    source = repo / 'config/tmux/unverified'
    source.write_text('original')
    live = config / 'tmux/unverified'
    for layout in ('missing', 'link', 'directory'):
        if layout == 'link':
            live.symlink_to(source)
        elif layout == 'directory':
            live.unlink()
            live.mkdir()
            shutil.copy(source, live)
        failed = run(*migrate, check=False)
        assert failed.returncode and 'Kept config/tmux/unverified' in failed.stderr, layout
        assert source.read_text() == 'original'
    print('PASS: migration task, plugin spelling, verified leftovers, rerun, unexpected links, no-op rerun, live terminal files, plan, live socket round trip, old mod links, backups, state, repeat link, refresh, drift detection, Settings write-through')
