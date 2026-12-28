# Practical scripting

Twelve small operations scripts, one per week. This is the kind of coding platform and SRE loops ask for: parse something messy, call something unreliable, change many machines safely.

Every file is a stub with a spec. Every spec has a test suite. Python 3.9 or later, standard library only.

```bash
cd scripting
python3 -m unittest tests.test_ex01 -v     # one exercise
python3 -m unittest                        # everything (stubs fail until you write them)
```

| # | Exercise | Week | What the interviewer is really checking |
| --- | --- | --- | --- |
| 01 | Access log summary | 1 | Streaming, bad input, percentiles |
| 02 | Concurrent endpoint checker | 2 | Bounded concurrency, timeouts, which errors mean what |
| 03 | Worker that drains on SIGTERM | 3 | Signals, in-flight work, grace periods |
| 04 | Manifest policy checker | 4 | Nested data with missing fields, Kubernetes object shapes |
| 05 | Batched rollout | 5 | Canary, abort rule, resuming |
| 06 | Retry client | 6 | Backoff, jitter, deadlines, idempotency |
| 07 | Lease with fencing tokens | 7 | Expiry, stale holders, who checks the token |
| 08 | Idempotent consumer | 8 | Transactions, duplicates, concurrent consumers |
| 09 | IAM policy evaluator | 9 | Order of evaluation, wildcards |
| 10 | Reconcile loop | 10 | Desired vs actual, ownership, drift vs defaults |
| 11 | Secret scanner and redactor | 11 | Precise patterns, false positives |
| 12 | Alert grouper | 12 | State, repeat interval, inhibition |

## How to work

35 minutes each. Say the approach and the failure cases for 3 minutes, write, run the tests, then answer the pack's follow-up questions aloud. Redo from the stub after 3, 7 and 14 days. Doing them in Go or Bash as well is a good second pass.

Keep your attempts out of the way of the stubs: work on a branch, or run `git restore scripting/` before a redo.

There are no solutions in this repo on purpose.

---

## Hint rungs

Only after 20 minutes stuck, and one rung at a time.

<details><summary>01 log summary</summary>

1. One regular expression with named groups. No match = a bad line.
2. Count latencies in a `Counter` keyed by ms: memory then depends on distinct values, not on lines.
3. For the percentile, walk the sorted keys and subtract counts until you reach the rank.
</details>

<details><summary>02 endpoint checker</summary>

1. `ThreadPoolExecutor(max_workers=...)`. The waiting is I/O, so threads are fine.
2. Catch exceptions inside the function that runs in the pool, so each target returns a result.
3. The order of `except` clauses matters: `OSError` first.
</details>

<details><summary>03 drain</summary>

1. If the handler runs in the main thread, who measures the grace period? Put one of them in another thread.
2. `queue.get(timeout=...)` lets an idle worker look at the stop flag.
3. `join(timeout)` followed by `is_alive()` tells you 0 or 1. A daemon thread doesn't hold up the exit.
</details>

<details><summary>04 manifest checker</summary>

1. One small function that returns the pod spec for any kind. Everything else is then the same.
2. `(x.get("a") or {}).get("b")` survives both a missing key and an explicit null.
3. For the tag, look only at what comes after the last `/`.
</details>

<details><summary>05 rollout</summary>

1. Build the list of batches first (canaries, then chunks). Then there's one loop.
2. Two passes per batch: update all, then check the ones whose update worked.
3. Decide after each batch, the last one included.
</details>

<details><summary>06 retry</summary>

1. Compute the wait, compare it with the time left, and only then sleep.
2. `max(jittered, retry_after or 0)`.
3. Keep the last exception so you can raise it after the loop.
</details>

<details><summary>07 lease</summary>

1. One counter for the whole server, never reset.
2. A helper that returns the lease only if it's still live removes most of the bugs.
3. The store compares with the highest token it has seen *for that key*.
</details>

<details><summary>08 idempotent consumer</summary>

1. Insert the dedupe row first. Its primary key is the lock.
2. `IntegrityError` can come from the dedupe key or from the balance check. Tell them apart: `INSERT OR IGNORE` plus the row count.
3. With several writers, a transaction that starts by reading can fail to upgrade. Look up `BEGIN IMMEDIATE`.
</details>

<details><summary>09 IAM</summary>

1. Two questions, each asked of a whole policy: "does any Deny match?", "does any Allow match?"
2. `fnmatch` treats `[` as special. Escape the pattern, then turn `\*` and `\?` back into wildcards.
3. `boundary=[]` and `boundary=None` mean different things.
</details>

<details><summary>10 reconcile</summary>

1. Loop over the sorted union of names. Each name falls into exactly one case.
2. Write a recursive "is desired contained in actual?" function.
3. A missing key and a key with the value `None` are not the same.
</details>

<details><summary>11 secret scanner</summary>

1. A table of (rule, compiled pattern) used by both functions.
2. "Not part of a longer word" is a lookbehind and a lookahead.
3. For the password rule, capture the prefix and put it back when you redact. A negative lookahead handles the references.
</details>

<details><summary>12 alert grouper</summary>

1. State per group: the set of firing instances, and the time of the last notification (or none).
2. Update the state first. Then decide whether to notify.
3. "Has this group paged since it was last quiet?" answers both the `resolved` question and the inhibition question.
</details>
