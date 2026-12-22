# Review: dot-apt (round 1)

Head 8d616795651d4afed7047349cc028190c5cafe73 against base 7d3c177b231a74d607c73623246663413f0db64f. Reviewer: coordinator t5cb.

## Standards
Pass. Two lines in `role_commands.py`. The refusal branch is unchanged except for its message. The tests reuse the existing `hc` stand-in, which gains a `slow` listing case.

## Spec
Pass.
- An unknown identity gets "Herdr identity unknown: lookup timed out or failed; retry the command." and is still refused.
- Owner chat keeps "coordinator-only" (`test_restricted` now asserts the message for each state).
- A coordinator whose listing times out gets the new message (`test_coordinator_listing_timeout`).
- Part 2 (cause): the builder probed with my_mac unreachable and saw no stall (9 to 85 ms), and `hc ls` offers no local-only switch. The lookup is unchanged. That is a reasonable outcome for a cause that could not be reproduced.
- The two `test_merge_approval.py` expectations changed with coordinator approval, and both still assert refusal.

## Risk
Low. The change affects the message only.

Minor, not sent back: a malformed `scope` label (`scope=''`) also yields `unknown`, so this case now says "retry", which won't help. The old message was wrong for it too.

## Verdict
Ready to publish.
