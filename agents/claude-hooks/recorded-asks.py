"""Claude Stop hook: remind coordinators once about unrecorded owner questions."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tomllib

REMINDER = ('File this ask with `docket question new` and cite the returned ID. '
            'Continue working; do not wait in chat.')


def owner_ask(text):
    # Treat direct prose as addressed to the owner, not Markdown examples or quotes.
    lines = text.strip().splitlines()
    if not lines:
        return False
    last = lines[-1].strip().rstrip('*_')
    fences = sum(line.lstrip().startswith(('```', '~~~')) for line in lines)
    return (last.endswith('?') and not last.startswith(('>', '"', '“'))
            and '|' not in re.sub(r'`[^`]*`', '', last) and fences % 2 == 0)


def records_ask(command, verbs):
    # Only inspect literal command positions. Never evaluate transcript text.
    lexer = shlex.shlex(command.replace('\\\n', ''), posix=True, punctuation_chars=';&|()\n')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    words = []
    try:
        for token in [*lexer, ';']:
            if not re.fullmatch(r'[;&|()\n]+', token):
                words.append(token)
                continue
            args, words = words, []
            while args and (args[0] in ('env', 'command') or re.match(r'\w+=', args[0])):
                args.pop(0)
            if not args or Path(args[0]).name != 'docket' or {'--help', '-h'}.intersection(args):
                continue
            tail = [arg for arg in args[1:] if arg != '--json']
            if any(verb and tail[:len(verb)] == verb for verb in verbs):
                return True
    except ValueError:
        pass
    return False


def should_remind(text, commands, *, coordinator, open_ids, verbs):
    return (coordinator and owner_ask(text)
            and not any(records_ask(command, verbs) for command in commands)
            and not open_ids.intersection(re.findall(r'\b[\w-]+-q-[\w-]+\b', text)))


def turn_commands(path):
    pending = {}
    commands = []
    try:
        with open(path, encoding='utf-8') as transcript:
            for line in transcript:
                event = json.loads(line)
                if event.get('isSidechain') or event.get('isMeta'):
                    continue
                content = event.get('message', {}).get('content', [])
                blocks = content if isinstance(content, list) else []
                if event.get('type') == 'assistant':
                    for block in blocks:
                        if block.get('type') == 'tool_use' and block.get('name') == 'Bash':
                            pending[block['id']] = block['input']['command']
                elif event.get('type') == 'user':
                    results = [b for b in blocks if b.get('type') == 'tool_result']
                    if not results:
                        # Tool results also arrive as user messages, not new prompts.
                        pending.clear()
                        commands.clear()
                    for result in results:
                        command = pending.pop(result['tool_use_id'], None)
                        if command and not result.get('is_error'):
                            commands.append(command)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass  # A transcript may still be flushing at Stop.
    return commands


def open_questions(root):
    try:
        questions = json.loads(probe('docket', 'question', 'ls', '--json', cwd=root))
        return {q['id'] for q in questions if q.get('status') == 'open'}
    except (ValueError, KeyError, TypeError, AttributeError):
        return set()


def probe(*args, cwd=None):
    try:
        return subprocess.check_output(args, cwd=cwd, text=True, timeout=1,
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')})
    except (OSError, subprocess.SubprocessError):
        return ''


def configured(root):
    config = Path(os.getenv('XDG_CONFIG_HOME', ''))
    if not config.is_absolute():
        config = Path.home() / '.config'
    try:
        with (config / 'docket/config.toml').open('rb') as file:
            repos = tomllib.load(file)['repos']
        if not isinstance(repos, list):
            return False
        paths = (Path(p).expanduser() for p in repos)
        return any(p.is_absolute() and p.resolve() == root for p in paths)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError):
        return False


def coordinator_root(cwd):
    terminal = os.getenv('HC_TERMINAL_ID')
    labels = {}
    if terminal:
        try:
            value = json.loads(probe('hc', 'get', terminal)).get('labels')
            if isinstance(value, dict):
                labels = value
        except (ValueError, AttributeError):
            pass
    if 'ticket' in labels or labels.get('role') == 'build':
        return None
    role = labels.get('role') == 'coordinator'
    paths = probe('git', 'rev-parse', '--path-format=absolute', '--show-toplevel',
                  '--git-dir', '--git-common-dir', cwd=cwd).splitlines()
    if len(paths) != 3:
        # A failed Git probe must not turn a linked worktree into a coordinator.
        folder = Path(cwd).resolve()
        if any((p / '.git').is_file() for p in (folder, *folder.parents)):
            return None
        return folder if role else None
    root, git_dir, common = map(Path, paths)
    if git_dir != common:
        return None
    return root if role or configured(root) else None


def main():
    event = json.load(sys.stdin)
    text = event.get('last_assistant_message') or ''
    if (event.get('hook_event_name') != 'Stop' or event.get('agent_id')
            or event.get('stop_hook_active') is not False or '?' not in text):
        return
    root = coordinator_root(event['cwd'])
    commands = turn_commands(event.get('transcript_path')) if root else []
    verbs = [v.split() for v in os.getenv('DOCKET_ASK_VERBS', 'question new').split(',')]
    open_ids = open_questions(root) if root and '-q-' in text else set()
    if should_remind(text, commands, coordinator=bool(root), open_ids=open_ids, verbs=verbs):
        print(json.dumps({'decision': 'block', 'reason': REMINDER}))


if __name__ == '__main__':
    main()
