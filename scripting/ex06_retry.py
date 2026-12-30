"""ex06: a retry client that can't cause a retry storm (Week 6).

call(fn, ...) returns fn()'s result.

    - Only Retryable is retried. Anything else propagates at once.
    - idempotent=False means exactly one try, whatever happens.
    - At most `attempts` tries in total.
    - Before retry n (n = 0, 1, 2...), wait rand() * min(cap, base * 2**n)   (full jitter)
    - If the error has retry_after, wait at least that long.
    - If the wait would end after `deadline` seconds from the start, don't sleep: raise now.
    - When you give up, raise the last Retryable.

sleep, clock and rand are injected so that the tests run instantly.
"""
import random
import time


class Retryable(Exception):
    def __init__(self, msg="", retry_after=None):
        super().__init__(msg)
        self.retry_after = retry_after


def call(fn, *, idempotent, attempts=4, base=0.1, cap=5.0, deadline=10.0,
         sleep=time.sleep, clock=time.monotonic, rand=random.random):
    raise NotImplementedError
