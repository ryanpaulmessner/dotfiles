"""Exercise the config-file helper's macOS links only in a scratch home."""

from pathlib import Path
import os
import platform
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
if platform.system() != 'Darwin':
    raise SystemExit('Run on macOS.')

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp).resolve()
    repo, config = home / 'dotfiles', home / '.config'
    app = config / 'herdr-app'
    env = dict(PATH=os.environ['PATH'], HOME=str(home))

    def run(*args, check=True):
        return subprocess.run(args, cwd=repo, env=env, check=check, capture_output=True, text=True)

    env_git = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    tracked = subprocess.check_output(
        ['git', 'ls-files', '--cached', '--others', '--exclude-standard',
         'config/herdr-app', 'config/ghostty', 'config/tmux'], cwd=root, env=env_git, text=True).splitlines()
    for name in tracked:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / name, repo / name)
    run('git', 'init', '-q')
    run('git', 'add', '.')
    helper = ('/bin/bash', str(root / 'scripts/config-files.sh'))

    plan = run(*helper, 'plan').stdout
    assert 'link herdr-app/keys.json <- config/herdr-app/keys.mac.json\n' in plan
    assert 'link herdr-app/settings.json <- config/herdr-app/settings.mac.json\n' in plan
    assert 'link herdr-app/keys.mac.json' not in plan and not config.exists()

    # The state a Mac was left in: local files and one whole-folder mod link.
    (app / 'mods/leader').mkdir(parents=True)
    (app / 'mods/leader/jsconfig.json').write_text('{}')
    (app / 'mods/copy').symlink_to(repo / 'config/herdr-app/mods/copy')
    (repo / 'config/herdr-app/mods/copy/jsconfig.json').write_text('{}')
    (app / 'keys.json').write_text('old keys')
    (app / 'settings.json').write_text('old settings')
    (app / 'view.json').write_text('state')
    assert run(*helper, 'check', check=False).returncode

    # A folder link to anywhere else is refused before anything changes.
    (app / 'mods/copy').unlink()
    (app / 'mods/copy').symlink_to(home)
    refused = run(*helper, 'link', check=False)
    assert refused.returncode and 'Migrate directory link' in refused.stderr
    assert (app / 'keys.json').read_text() == 'old keys' and not list(config.glob('config-links.*'))
    (app / 'mods/copy').unlink()
    (app / 'mods/copy').symlink_to(repo / 'config/herdr-app/mods/copy')

    run(*helper, 'link')
    run(*helper, 'check')
    assert (app / 'keys.json').samefile(repo / 'config/herdr-app/keys.mac.json')
    assert (app / 'settings.json').samefile(repo / 'config/herdr-app/settings.mac.json')
    assert (app / 'AGENTS.local.md').is_symlink() and not (app / 'keys.mac.json').exists()
    copy = app / 'mods/copy'
    assert not copy.is_symlink() and (copy / 'main.js').is_symlink() and (copy / 'jsconfig.json').is_file()
    assert (app / 'mods/leader/jsconfig.json').is_file() and (app / 'view.json').read_text() == 'state'
    backup, = config.glob('config-links.*')
    assert (backup / 'copy.link').is_symlink()
    assert (backup / 'herdr-app/keys.json').read_text() == 'old keys'
    assert (backup / 'herdr-app/settings.json').read_text() == 'old settings'

    # Old whole-folder Ghostty and tmux links to this checkout stay; links anywhere else are refused.
    for tool in ('ghostty', 'tmux'):
        shutil.rmtree(config / tool)
        (config / tool).symlink_to(home)
        refused = run(*helper, 'link', check=False)
        assert refused.returncode and f'{config / tool} first' in refused.stderr
        assert run(*helper, 'check', check=False).returncode
        (config / tool).unlink()
        (config / tool).symlink_to(repo / 'config' / tool)
        run(*helper, 'check')
    assert not run(*helper, 'link').stdout and list(config.glob('config-links.*')) == [backup]
    assert (config / 'ghostty').is_symlink() and (config / 'tmux').is_symlink()
    run('git', 'diff', '--exit-code')
    print('PASS: plan, Mac sources, old mod link, backups, state, unexpected link, folder links, repeat link')
