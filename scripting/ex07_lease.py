"""ex07: a lease with fencing tokens (Week 7).

LeaseServer: at most one live holder per key.
    acquire(key, owner, ttl) -> token, or None while someone (even the same owner) holds a live lease
    renew(key, token, ttl)   -> True and extends from now, or False if that lease is gone or expired
    release(key, token)      -> True if that lease was live and is now free, else False
Tokens are ints that only ever go up, across every key. A lease is expired when now >= expiry.

FencedStore: the resource being protected.
    write(key, value, token) stores the value, or raises StaleToken if it has already seen a
    higher token for that key. The same token may write many times.
    read(key) -> value or None
"""
import time


class StaleToken(Exception):
    pass


class LeaseServer:
    def __init__(self, clock=time.monotonic):
        raise NotImplementedError


class FencedStore:
    def __init__(self):
        raise NotImplementedError
