"""Exercise the config-file helper and stock refreshes only in a scratch home."""

import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile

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
    (app / 'view.json').write_text('state')
    sock = app / 'herdr-app.sock'
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(str(sock))
        result = run(*helper, 'link', check=False)
        assert result.returncode and 'Close Herdr' in result.stderr
    sock.unlink()
    (app / 'mods').mkdir()
    mod = app / 'mods/leader'
    for path in (mod, config / 'ghostty', config / 'tmux', config / 'herdr', config / 'herdr-core'):
        path.symlink_to(repo / 'config' / path.relative_to(config))
        result = run(*helper, 'link', check=False)
        assert result.returncode and 'Migrate directory link' in result.stderr
        path.unlink()
    run(*helper, 'link')
    assert not run(*helper, 'link').stdout
    run(*helper, 'check')
    backup, = app.glob('keys.json.bak.*')
    assert backup.read_text() == 'old' and (app / 'view.json').read_text() == 'state'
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
    print('PASS: plan, socket, old links, backups, state, repeat link, refresh, drift detection, Settings write-through')
