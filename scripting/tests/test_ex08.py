import os
import sqlite3
import tempfile
import threading
import unittest

from ex08_idempotent import apply, connect


def balance(conn, account):
    row = conn.execute("SELECT amount FROM balances WHERE account = ?", (account,)).fetchone()
    return row[0] if row else None


def msg(i, amount, account="a"):
    return {"id": i, "account": account, "amount": amount}


class Test(unittest.TestCase):
    def test_once(self):
        c = connect()
        self.assertIs(apply(c, msg("1", 50)), True)
        self.assertIs(apply(c, msg("1", 50)), False)
        self.assertIs(apply(c, msg("2", 25)), True)
        self.assertEqual(balance(c, "a"), 75)

    def test_failed_effect_leaves_no_trace(self):
        c = connect()
        for account in ("a", "new"):
            with self.assertRaises(sqlite3.IntegrityError):
                apply(c, msg("w-" + account, -10, account))
        self.assertFalse(c.in_transaction)
        self.assertEqual(c.execute("SELECT count(*) FROM processed").fetchone()[0], 0)
        apply(c, msg("d", 30))
        self.assertIs(apply(c, msg("w-a", -10)), True)
        self.assertEqual(balance(c, "a"), 20)

    def test_two_consumers_same_messages(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "q.db")
            connect(path).close()
            applied, errors = [], []

            def consumer():
                try:
                    c = connect(path)
                    for i in range(50):
                        applied.append(apply(c, msg(str(i), 1)))
                    c.close()
                except Exception as e:
                    errors.append(e)
            ts = [threading.Thread(target=consumer) for _ in range(4)]
            [t.start() for t in ts]
            [t.join() for t in ts]
            c = connect(path)
            self.assertEqual((errors, applied.count(True), balance(c, "a")), ([], 50, 50))
            c.close()
