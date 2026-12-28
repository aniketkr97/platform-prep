"""ex08: an idempotent consumer (Week 8).

The queue delivers at least once, so the same message can arrive twice, even to two consumers
at the same time. Apply each message's effect exactly once.

    apply(conn, {"id": "m1", "account": "a", "amount": 50}) -> True   effect applied
    the same message again                                  -> False  duplicate, nothing changed

If the effect fails (the balance CHECK rejects an overdraft), let sqlite3.IntegrityError
propagate and leave no trace, so a later redelivery can still succeed.
A new account starts at 0. `conn` comes from connect() below: transactions are yours to manage.
"""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS processed (message_id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS balances (
    account TEXT PRIMARY KEY,
    amount  INTEGER NOT NULL CHECK (amount >= 0)
);
"""


def connect(path=":memory:"):
    conn = sqlite3.connect(path, timeout=10, isolation_level=None)  # autocommit until you BEGIN
    conn.executescript(SCHEMA)
    return conn


def apply(conn, msg):
    raise NotImplementedError
