"""Run the real Omarchy dot:symlink task without touching the checkout or live home."""

import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile


root = Path(__file__).resolve().parents[1]
if not Path('/usr/share/omarchy').is_dir():
    raise SystemExit('This test exercises the Omarchy replacement list; run on Omarchy.')

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    repo = home / 'dotfiles'
    config = home / '.config'
    app = config / 'herdr-app'
    env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=str(config))
    shutil.copytree(root / 'taskfiles', repo / 'taskfiles')
    shutil.copy(root / 'Taskfile.dist.yml', repo)
    (repo / 'agents/claude-hooks').mkdir(parents=True)
    tracked = subprocess.check_output(['git', 'ls-files', 'config/herdr*'], cwd=root, text=True)
    for name in tracked.splitlines():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / name, repo / name)

    def run(*args, **kwargs):
        return subprocess.run(args, cwd=repo, env=env, check=True, **kwargs)

    run('git', 'init', '-q')
    run('git', 'add', '.')
    run('git', '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture')
    for tool in ('herdr-app', 'herdr-core', 'herdr'):
        folder = config / tool
        folder.mkdir(parents=True)
        (folder / '.runtime').write_text('old')
    for directory in ('data', 'frame', 'icons', 'update-notes-media'):
        (app / directory).mkdir()
    for name in ('AGENTS.md', 'gpui-kit.d.ts', 'herdr.d.ts',
                 'installed.json', 'keys.json', 'keys.json.before-leader', 'layouts/.state/main.json',
                 'mods/picker/main.js', 'seen.json', 'settings.json', 'shared.json',
                 'themes/omarchy.json', 'update-notes.json', 'view.json', 'window.json'):
        (app / name).parent.mkdir(parents=True, exist_ok=True)
        (app / name).write_text('stand-in')
    for mod in ('copy', 'leader'):
        (app / 'mods' / mod).symlink_to(repo / 'config/herdr-app/mods' / mod)
    for name in ('config.toml', 'herdr-server.log', '.plugins.lock', 'release-notes.json'):
        (config / 'herdr' / name).write_text('stand-in')

    def link():
        run('task', '--silent', 'dot:symlink', stdout=subprocess.DEVNULL)

    sock = app / 'herdr-app.sock'
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(str(sock))
        result = subprocess.run(['task', '--silent', 'dot:symlink'], cwd=repo, env=env, capture_output=True)
        assert result.returncode and b'Close Herdr' in result.stderr and not app.is_symlink()
    sock.unlink()
    link()
    link()
    for tool in ('herdr-app', 'herdr-core', 'herdr'):
        folder = config / tool
        assert folder.readlink() == repo / 'config' / tool
        backup, = config.glob(tool + '.bak.*')
        assert (backup / '.runtime').read_text() == (folder / '.runtime').read_text() == 'old'
        (folder / 'new.log').touch()
    for mod in ('copy', 'leader'):
        assert not (app / 'mods' / mod).is_symlink()
        (app / 'mods' / mod / 'generated.d.ts').touch()
    assert (app / 'layouts/.state/main.json').read_text() == 'stand-in'
    (app / 'view.json').write_text('new')
    run('git', 'diff', '--exit-code', '--', 'config')
    status = run('git', 'status', '--porcelain', '-uall', capture_output=True).stdout
    assert not status, status
    (app / 'settings.json').write_text('{}')
    assert run('git', 'diff', '--name-only', capture_output=True).stdout == b'config/herdr-app/settings.json\n'
    print('Herdr links, backups, state, tracked files and Settings diff OK')
