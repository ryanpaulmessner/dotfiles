"""Claude Stop hook: surface stalled Go tickets once per coordinator turn."""
import json
import os
from pathlib import Path
import sys
from time import monotonic

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordinator import coordinator_root, docket_config, probe, terminal_labels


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


def main():
    event = json.load(sys.stdin)
    if (event.get('hook_event_name') != 'Stop' or event.get('agent_id')
            or event.get('stop_hook_active') is not False):
        return
    labels = terminal_labels()
    terminal = os.getenv('HC_TERMINAL_ID')
    global_session = bool(terminal and (labels.get('role') == 'global-coordinator' or
                          (not labels.get('role') and docket_config().get('coordinator') == terminal)))
    root = coordinator_root(event['cwd'], labels, global_session=global_session)
    if not root:
        return

    stalled = []
    try:
        # Leave room for the Git and Herdr probes within the hook's 15 seconds.
        deadline = monotonic() + 11
        roots = fallback_roots(terminal, root) if global_session else [root]
        for repo in roots:
            timeout = min(3, deadline - monotonic())
            if timeout <= 0:
                raise TimeoutError
            result = json.loads(probe('docket', 'stalled', '--json', cwd=repo, timeout=timeout))
            if result['skipped']:
                print('docket skipped checks; the stalled list could not be trusted.', file=sys.stderr)
                return
            for ticket in result['tickets']:
                if ticket['accounted']['kind'] == 'stalled':
                    prefix = f'{repo.name}: ' if global_session else ''
                    stalled.append(f"{prefix}{ticket['id']}: {ticket['title']}")
    except (ValueError, KeyError, TypeError, AttributeError, TimeoutError):
        print('docket stalled check unavailable; allowing Stop.', file=sys.stderr)
        return
    if stalled:
        action = ('Notify the owner once; leave these actions to the repo coordinator' if global_session
                  else 'For each ticket')
        reason = ('Stalled Go tickets:\n' + '\n'.join(stalled) + '\n' + action +
                  ': launch a build, record a hold with a reason, '
                  'or file the question or owner step it awaits.')
        print(json.dumps({'decision': 'block', 'reason': reason}))


if __name__ == '__main__':
    main()
