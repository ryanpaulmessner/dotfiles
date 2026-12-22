"""Claude Stop hook: surface stalled tickets, stale holds and reports once per coordinator turn."""
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import monotonic

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordinator import probe, stop_identity


def fallback_roots(terminal, cwd):
    routes = json.loads(probe('docket', 'coordinator', '--json', cwd=cwd, timeout=3))
    for path, route in routes.items():
        # Older docket reports global directly on each repo. The separate
        # global record in newer output is not itself a checkout.
        if not Path(path).is_absolute():
            continue
        if ((route['source'] == 'global' and route.get('address') == terminal)
                or (route['source'] == 'covered' and route.get('global_address') == terminal)):
            yield Path(path)


def remaining(deadline):
    timeout = min(3, deadline - monotonic())
    if timeout <= 0:
        raise TimeoutError
    return timeout


def already_notified(terminal, findings):
    state = Path(os.getenv('XDG_STATE_HOME', ''))
    if not state.is_absolute():
        state = Path.home() / '.local/state'
    key = hashlib.sha256(os.fsencode(terminal)).hexdigest()
    path = state / 'claude-hooks/stalled-go' / key
    try:
        if not findings:
            path.unlink(missing_ok=True)
            return False
        digest = hashlib.sha256(json.dumps(sorted(findings)).encode()).digest()
        if path.is_file(follow_symlinks=False):
            with path.open('rb') as saved:
                if saved.read(len(digest) + 1) == digest:
                    return True
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete_on_close=False) as temp:
            temp.write(digest)
            temp.close()
            os.replace(temp.name, path)
    except OSError:
        print('Global Stop notice state unavailable.', file=sys.stderr)
    return False


def go_state(repo, timeout):
    script = Path.home() / '.claude/skills/dispatch/scripts/go-state.py'
    if not script.is_file():
        raise FileNotFoundError
    # Unlike -I, -E -s allows imports from the trusted script's own directory.
    result = subprocess.run([sys.executable, '-E', '-s', '-B', script], cwd=repo, timeout=timeout,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')})
    if result.returncode not in (0, 3, 4):
        raise ValueError
    state = json.loads(result.stdout)
    holds, reports = state['stale_holds'], state['unreported']
    if not isinstance(holds, list) or not isinstance(reports, list):
        raise ValueError
    for row in holds:
        if not isinstance(row['reason'], str) or type(row['age_minutes']) is not int:
            raise ValueError
    for row in reports:
        if not isinstance(row['report'], str) or not row['report']:
            raise ValueError
    if any(not isinstance(row['id'], str) or not row['id'] for row in holds + reports):
        raise ValueError
    return holds, reports


def not_queued(tickets, repo, deadline):
    """Drop tickets waiting for a slot or holding a live grant."""
    try:
        capacity = json.loads(probe('docket', 'capacity', '--json', cwd=repo, timeout=remaining(deadline)))
        queued = {w['ticket'] for w in capacity['waiting']}
        granted = capacity.get('granted', [])
        if not isinstance(granted, list):
            return tickets
        now = datetime.now(UTC)
        for grant in granted:
            try:
                expires = datetime.fromisoformat(grant['expires'])
            except (KeyError, TypeError, ValueError):
                continue
            if expires.tzinfo is not None and expires > now:
                queued.add(grant['ticket'])
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, TimeoutError):
        return tickets  # An unreadable queue explains nothing.
    return [t for t in tickets if t['id'] not in queued]


def main():
    event = json.load(sys.stdin)
    if (event.get('hook_event_name') != 'Stop' or event.get('agent_id')
            or event.get('stop_hook_active') is not False):
        return
    deadline = monotonic() + 13
    role, root, scope = stop_identity(event['cwd'], for_stalled=True)
    terminal = os.getenv('HC_TERMINAL_ID')
    global_session = role == 'global-coordinator'
    if not root or not (global_session or role == 'coordinator'):
        return

    flags = ['--scope', scope] if scope and not global_session else []
    stalled = []
    holds = []
    reports = []
    warnings = set()
    findings = set()
    # Leave room for the Git and Herdr probes within the hook's 15 seconds.
    deadline = min(deadline, monotonic() + 11)
    try:
        roots = list(fallback_roots(terminal, root)) if global_session else [root]
    except (ValueError, KeyError, TypeError, AttributeError):
        print('docket coordinator routes unavailable.', file=sys.stderr)
        return
    for repo in roots:
        prefix = f'{repo.name}: ' if global_session else ''
        try:
            result = json.loads(probe('docket', 'stalled', '--json', *flags,
                                      cwd=repo, timeout=remaining(deadline)))
            if result['skipped']:
                warnings.add('docket skipped checks; the stalled list could not be trusted.')
            else:
                tickets = [t for t in result['tickets'] if t['accounted']['kind'] == 'stalled']
                if tickets:
                    tickets = not_queued(tickets, repo, deadline)
                if global_session:
                    if any(not isinstance(t['id'], str) or not t['id'] for t in tickets):
                        raise ValueError
                    findings.update((str(repo), 'stalled', t['id']) for t in tickets)
                stalled.extend([f"{prefix}{t['id']}: {t['title']}" for t in tickets])
        except (ValueError, KeyError, TypeError, TimeoutError):
            warnings.add('docket stalled check unavailable.')
        try:
            repo_holds, repo_reports = go_state(repo, remaining(deadline))
            for h in repo_holds:
                holds.append(f"{prefix}{h['id']} ({h['age_minutes']} minutes): {h['reason']}")
                # Elapsed time changes on every probe, not the identity of the hold.
                findings.add((str(repo), 'hold', h['id'], h['reason']))
            for r in repo_reports:
                reports.append(f"{prefix}{r['id']}: {r['report']}")
                findings.add((str(repo), 'report', r['id'], r['report']))
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, RuntimeError):
            warnings.add('go-state.py check unavailable.')
        if monotonic() >= deadline:
            break
    if warnings:
        print(' '.join(sorted(warnings)), file=sys.stderr)

    if global_session and not warnings and monotonic() < deadline and already_notified(terminal, findings):
        return

    sections = []
    if stalled:
        sections.append('Stalled Go tickets:\n' + '\n'.join(stalled) +
                        '\nFor each ticket: launch a build, record a hold with a reason, '
                        'or file the question or owner step it awaits.')
    if holds:
        sections.append('Stale holds:\n' + '\n'.join(holds) +
                        '\nDo it yourself, check the fact directly, or release the hold. Leave a hold that records '
                        "the owner's own answer. Never file an owner step only to pass on information.")
    if reports:
        sections.append('Unreported builds:\n' + '\n'.join(reports) +
                        '\nRead each report and review the build.')
    if sections:
        if global_session:
            sections.insert(0, 'Notify the owner once; leave these actions to the repo coordinator.')
        print(json.dumps({'decision': 'block', 'reason': '\n\n'.join(sections)}))


if __name__ == '__main__':
    main()
