"""ex05: batched rollout with a health gate (Week 5).

rollout(hosts, update, healthy, ...) updates hosts in order: first `canary` hosts, then
batches of `batch`. update(host) may raise. healthy(host) returns a bool.

    - A host fails if update raises or healthy returns False. Don't health-check a host whose update raised.
    - Update the whole batch, then check the whole batch, then decide.
    - Any failure among the canaries aborts. After that, abort when total failures > max_failures.
    - Hosts in `done` were finished by an earlier run: skip them. They are never canaries.

Return {"status": "complete" | "aborted", "updated": [...], "failed": [...], "pending": [...]}.
`updated` holds healthy hosts from this run. `pending` holds hosts never touched. Keep input order.
"""


def rollout(hosts, update, healthy, canary=1, batch=10, max_failures=0, done=()):
    raise NotImplementedError
