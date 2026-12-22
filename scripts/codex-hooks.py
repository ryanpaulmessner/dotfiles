"""Install or check the dotfiles Codex shell guards without owning other Codex hooks or settings.

Codex runs a user hook only after its exact definition is trusted, and runs a tool call anyway when a hook
command can't run. So both modes prove the guards run and ask Codex itself (app-server hooks/list) whether
they are registered, enabled and trusted. Install records trust through Codex's config/value/write for the
fragment's hooks only.
"""
import argparse
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import tempfile
import time

FRAGMENT_FILE = Path(__file__).resolve().parents[1] / 'agents/codex-hooks.json'
CODEX_HOME = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
HOOKS_FILE = CODEX_HOME / 'hooks.json'
APP_SERVER_TIMEOUT = 30


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON keys')
    return obj


def merge(hooks, fragment):
    """Own exact command strings: drop their copies anywhere, then append the fragment's groups."""
    commands = {hook['command'] for groups in fragment.values()
                for group in groups for hook in group['hooks']}
    changed = []
    for event in dict.fromkeys([*hooks, *fragment]):
        groups = hooks.get(event, [])
        if not isinstance(groups, list):
            raise ValueError(f'invalid groups for {event}')
        result = []
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get('hooks'), list):
                raise ValueError(f'invalid hook group for {event}')
            if any(not isinstance(hook, dict) for hook in group['hooks']):
                raise ValueError(f'invalid hook for {event}')
            kept = [hook for hook in group['hooks']
                    if hook.get('type') != 'command' or hook.get('command') not in commands]
            if kept or not group['hooks']:
                result.append(dict(group, hooks=kept))
        result.extend(fragment.get(event, []))
        if result != groups:
            hooks[event] = result
            changed.append(event)
    return changed


def save(data):
    text = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    file = tempfile.NamedTemporaryFile(dir=HOOKS_FILE.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(text.encode('utf-8'))
        temp.replace(HOOKS_FILE)
    finally:
        temp.unlink(missing_ok=True)


def run_hook(hook, command):
    payload = {'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'cwd': str(Path.home()),
               'tool_input': {'command': command}}
    try:
        return subprocess.run(['/bin/sh', '-c', hook['command']], input=json.dumps(payload), cwd=Path.home(),
                              capture_output=True, text=True, timeout=hook.get('timeout', 600))
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(hook['command'], 'timeout', '', 'timed out')


def probe_guards(fragment):
    """Codex treats any exit but 0 and 2 as a hook failure and runs the command, so prove the guards work."""
    hooks = [hook for groups in fragment.values() for group in groups for hook in group['hooks']]
    for hook in hooks:
        result = run_hook(hook, 'true')
        if result.returncode != 0:
            raise ValueError(f"cannot run {hook['command']} (exit {result.returncode}): {result.stderr.strip()}")
    if not any(run_hook(hook, 'rm x').returncode == 2 for hook in hooks):
        raise ValueError('the guards did not refuse a bare `rm x`')


class AppServer:
    """The slice of `codex app-server` (JSON-RPC over stdio) this script needs."""

    def __init__(self, codex):
        env = dict(os.environ, CODEX_HOME=str(CODEX_HOME))
        self.proc = subprocess.Popen([codex, 'app-server'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, env=env, cwd=Path.home())
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.proc.stdout, selectors.EVENT_READ)
        self.buffer = b''
        self.deadline = time.monotonic() + APP_SERVER_TIMEOUT
        self.next_id = 0
        try:
            self.call('initialize', {'clientInfo': {'name': 'dotfiles-codex-hooks', 'version': '1'}})
            self.send({'method': 'initialized'})
        except BaseException:
            self.__exit__()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()

    def send(self, message):
        try:
            self.proc.stdin.write(json.dumps({'jsonrpc': '2.0', **message}).encode() + b'\n')
            self.proc.stdin.flush()
        except BrokenPipeError:
            # A server that died at start closes its stdin before we read its exit.
            raise ValueError(f"codex app-server exited during {message.get('method')}") from None

    def read_line(self, method):
        # Unbuffered reads: a buffered readline can hold a whole reply that select() no longer sees.
        while b'\n' not in self.buffer:
            remaining = self.deadline - time.monotonic()
            if remaining <= 0 or not self.selector.select(remaining):
                raise ValueError(f'codex app-server did not answer {method}')
            chunk = os.read(self.proc.stdout.fileno(), 65536)
            if not chunk:
                raise ValueError(f'codex app-server exited during {method}')
            self.buffer += chunk
        line, self.buffer = self.buffer.split(b'\n', 1)
        return line

    def call(self, method, params):
        self.next_id += 1
        self.send({'id': self.next_id, 'method': method, 'params': params})
        while True:
            line = self.read_line(method)
            if not line.strip():
                continue
            message = json.loads(line)
            if message.get('id') != self.next_id or 'method' in message:
                continue
            if 'error' in message:
                raise ValueError(f"codex app-server {method}: {message['error'].get('message')}")
            return message['result']


def camel(event):
    return event[0].lower() + event[1:]


def registered(server, fragment):
    """Codex's own view of each fragment hook in the user hooks file, in fragment order (None when absent)."""
    result = server.call('hooks/list', {'cwds': [str(Path.home())]})
    source = os.path.realpath(HOOKS_FILE)
    listed = [hook for entry in result['data'] for hook in entry['hooks']
              if hook.get('source') == 'user' and os.path.realpath(hook.get('sourcePath', '')) == source]
    errors = [error['message'] for entry in result['data'] for error in entry['errors']
              if os.path.realpath(error.get('path', '')) == source]
    if errors:
        raise ValueError('; '.join(errors))
    found = []
    for event, groups in fragment.items():
        for group in groups:
            for hook in group['hooks']:
                matches = [entry for entry in listed if entry.get('eventName') == camel(event)
                           and entry.get('matcher') == group.get('matcher')
                           and entry.get('command') == hook['command']
                           and entry.get('timeoutSec') == hook.get('timeout', 600)]
                found.append((hook['command'], matches[0] if len(matches) == 1 else None))
    return found


def problems(found):
    out = []
    for command, entry in found:
        if entry is None:
            out.append(f'{command} is not registered once; run task codex:hooks')
        elif not entry['enabled']:
            out.append(f'{command} is disabled; enable it in Codex /hooks')
        elif entry['trustStatus'] != 'trusted':
            out.append(f"{command} is {entry['trustStatus']}; run task codex:hooks")
    return out


def record_trust(server, found):
    """Trust exactly the fragment's hooks, using the hash Codex itself reports."""
    for _command, entry in found:
        if entry and entry['enabled'] and entry['trustStatus'] != 'trusted':
            if '"' in entry['key']:
                raise ValueError(f"unexpected hook key {entry['key']}")
            server.call('config/value/write', {'keyPath': f'hooks.state."{entry["key"]}".trusted_hash',
                                               'value': entry['currentHash'], 'mergeStrategy': 'replace'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    codex = shutil.which('codex')
    if not codex:
        print('Codex hooks: codex not found, nothing to guard')
        return
    fragment = json.loads(FRAGMENT_FILE.read_text())['hooks']
    # As in claude-hooks.py: a real ~/.claude/hooks holds local policies, and the shared guards sit beside it.
    local = Path.home() / '.claude/hooks'
    if local.is_dir() and not local.is_symlink():
        for groups in fragment.values():
            for group in groups:
                for hook in group['hooks']:
                    hook['command'] = hook['command'].replace('$HOME/.claude/hooks/', '$HOME/.claude/docket-hooks/')
    probe_guards(fragment)
    if HOOKS_FILE.is_symlink():
        raise ValueError('refusing to replace a hooks.json symlink')
    raw = HOOKS_FILE.read_text(encoding='utf-8') if HOOKS_FILE.exists() else ''
    data = json.loads(raw.strip() or '{}', object_pairs_hook=unique_object)
    if not isinstance(data, dict) or not isinstance(data.setdefault('hooks', {}), dict):
        raise ValueError('hooks.json and its hooks must be JSON objects')
    changed = merge(data['hooks'], fragment)
    if changed and args.check:
        raise ValueError(f"{', '.join(changed)} out of date; run task codex:hooks")
    if changed:
        CODEX_HOME.mkdir(parents=True, exist_ok=True)
        save(data)
        print(f"Codex hooks: updated {', '.join(changed)} in {HOOKS_FILE}")
    with AppServer(codex) as server:
        found = registered(server, fragment)
        if not args.check and problems(found):
            record_trust(server, found)
            found = registered(server, fragment)
            print('Codex hooks: trusted the house shell guards')
        issues = problems(found)
    if issues:
        raise ValueError('; '.join(issues))
    if not changed:
        print('Codex hooks: current')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise SystemExit(f'{HOOKS_FILE}: {error}')
