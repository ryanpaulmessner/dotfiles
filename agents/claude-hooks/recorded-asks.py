"""Claude Stop hook: remind coordinators once about unrecorded owner questions."""
import json
import os
from pathlib import Path
import re
import shlex
import sys

# Isolated Python (-I) omits the hook directory.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordinator import configured, probe, stop_identity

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
    commands = turn_commands(event.get('transcript_path')) if root else []
    verbs = [v.split() for v in os.getenv('DOCKET_ASK_VERBS', 'question new').split(',')]
    open_ids = open_questions(root) if root and '-q-' in text else set()
    if should_remind(text, commands, coordinator=bool(root), open_ids=open_ids, verbs=verbs):
        print(json.dumps({'decision': 'block', 'reason': REMINDER}))


if __name__ == '__main__':
    main()
