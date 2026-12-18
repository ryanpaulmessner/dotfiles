"""Claude Stop hook: remind coordinators once about unrecorded owner questions."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

# Isolated Python (-I) omits the hook directory.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordinator import configured, read_docket_config, stop_identity

REMINDER = ('File this ask with `docket question new` and cite the returned ID. '
            'Continue working; do not wait in chat.')


def fallback_checkouts(root):
    """None keeps the local reminder; otherwise return usable destinations in order."""
    config = read_docket_config()
    if config is None:
        return None
    repos = config.get('repos', [])
    if not isinstance(repos, list):
        return None
    targets = []
    for entry in repos:
        try:
            path = Path(entry).expanduser()
            if not path.is_absolute():
                continue
            path = path.resolve()
            if path == root:
                return None
            if (path / 'docket.toml').is_file():
                targets.append(path)
        except (OSError, ValueError, TypeError, RuntimeError):
            continue
    return targets


def owner_ask(text):
    # Treat direct prose as addressed to the owner, not Markdown examples or quotes.
    lines = text.strip().splitlines()
    if not lines:
        return False
    last = lines[-1].strip().rstrip('*_')
    fences = sum(line.lstrip().startswith(('```', '~~~')) for line in lines)
    return (last.endswith('?') and not last.startswith(('>', '"', '“'))
            and '|' not in re.sub(r'`[^`]*`', '', last) and fences % 2 == 0)


def records_ask(command, verbs, targets, cwd):
    # Only inspect literal command positions. Never evaluate transcript text.
    lexer = shlex.shlex(command.replace('\\\n', ''), posix=True, punctuation_chars=';&|()\n')
    lexer.whitespace = ' \t\r'
    lexer.whitespace_split = True
    words = []
    destination = None
    try:
        for token in [*lexer, ';']:
            if not re.fullmatch(r'[;&|()\n]+', token):
                words.append(token)
                continue
            args, words = words, []
            previous, destination = destination, None
            if targets and args[:1] == ['cd'] and token.strip() in ('&&', ';', ''):
                if len(args) == 2 or (len(args) == 3 and args[1] == '--'):
                    destination = (cwd / Path(args[-1]).expanduser()).resolve()
                continue
            if targets and previous not in targets:
                continue
            while args and (args[0] in ('env', 'command') or re.match(r'\w+=', args[0])):
                args.pop(0)
            if not args or Path(args[0]).name != 'docket' or {'--help', '-h'}.intersection(args):
                continue
            tail = [arg for arg in args[1:] if arg != '--json']
            if any(verb and tail[:len(verb)] == verb for verb in verbs):
                return True
    except (OSError, ValueError, RuntimeError):
        pass
    return False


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


def cites_open_question(text, checkouts):
    """Look up every cited question in every checkout at once, within one 2 second total.

    Parallel lookups let a slow checkout use the whole budget without hiding the others.
    """
    deadline = time.monotonic() + 2
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    lookups = []
    try:
        for citation in dict.fromkeys(re.findall(r'\b[\w-]+-q-[\w-]+\b', text)):
            for checkout in checkouts:
                try:
                    lookups.append((citation, subprocess.Popen(
                        ['docket', 'question', 'show', citation, '--json'], cwd=checkout, env=env,
                        text=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL)))
                except OSError:
                    continue
        while lookups and time.monotonic() < deadline:
            for citation, process in [lookup for lookup in lookups if lookup[1].poll() is not None]:
                lookups.remove((citation, process))
                try:
                    question = json.loads(process.stdout.read())
                    if question.get('status') == 'open' and question.get('id', '').startswith(citation):
                        return True
                except (ValueError, AttributeError):
                    continue
            time.sleep(0.02)
        return False
    finally:
        for _, process in lookups:
            process.kill()
            process.wait()


def main():
    event = json.load(sys.stdin)
    text = event.get('last_assistant_message') or ''
    if (event.get('hook_event_name') != 'Stop' or event.get('agent_id')
            or event.get('stop_hook_active') is not False or '?' not in text):
        return
    role, root, _ = stop_identity(event['cwd'])
    if role not in ('owner-chat', 'coordinator') and not (
            role == 'global-coordinator' and root and configured(root)):
        return
    targets = None if role == 'global-coordinator' else fallback_checkouts(root)
    if not root or targets == [] or not owner_ask(text):
        return
    commands = turn_commands(event.get('transcript_path'))
    verbs = [v.split() for v in os.getenv('DOCKET_ASK_VERBS', 'question new').split(',')]
    if any(records_ask(command, verbs, targets, Path(event['cwd'])) for command in commands):
        return
    if cites_open_question(text, targets or [root]):
        return
    reason = REMINDER
    if targets:
        reason = (f'This project is not shown in Docket. Run `cd {shlex.quote(str(targets[0]))} && '
                  'docket question new` and name this project in the title. Cite the returned ID. '
                  'Continue working; do not wait in chat.')
    print(json.dumps({'decision': 'block', 'reason': reason}))


if __name__ == '__main__':
    main()
