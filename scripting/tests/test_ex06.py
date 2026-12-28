import unittest

from ex06_retry import Retryable, call


class Fake:
    def __init__(self, *results, took=0.0):
        self.results, self.took = list(results), took
        self.now, self.slept, self.calls = 0.0, [], 0

    def fn(self):
        self.calls += 1
        self.now += self.took
        r = self.results.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    def sleep(self, s):
        self.slept.append(round(s, 6))
        self.now += s

    def call(self, rand=1.0, **kw):
        kw.setdefault("idempotent", True)
        return call(self.fn, sleep=self.sleep, clock=lambda: self.now, rand=lambda: rand, **kw)


class Test(unittest.TestCase):
    def test_backoff_doubles_and_caps(self):
        f = Fake(*[Retryable()] * 5, "ok")
        self.assertEqual(f.call(attempts=6, base=1, cap=4, deadline=100), "ok")
        self.assertEqual(f.slept, [1, 2, 4, 4, 4])

    def test_jitter_scales_the_wait(self):
        f = Fake(Retryable(), Retryable(), "ok")
        f.call(rand=0.25, base=1, cap=10, deadline=100)
        self.assertEqual(f.slept, [0.25, 0.5])

    def test_gives_up_with_the_last_error_and_no_final_sleep(self):
        errs = [Retryable(str(i)) for i in range(3)]
        f = Fake(*errs)
        with self.assertRaises(Retryable) as e:
            f.call(attempts=3)
        self.assertIs(e.exception, errs[2])
        self.assertEqual((f.calls, len(f.slept)), (3, 2))

    def test_other_errors_and_non_idempotent_calls_are_not_retried(self):
        f = Fake(ValueError(), "ok")
        self.assertRaises(ValueError, f.call)
        g = Fake(Retryable(), "ok")
        self.assertRaises(Retryable, g.call, idempotent=False)
        self.assertEqual((f.calls, g.calls, f.slept, g.slept), (1, 1, [], []))

    def test_retry_after_is_a_minimum(self):
        f = Fake(Retryable(retry_after=3), Retryable(retry_after=0.5), "ok")
        f.call(base=1, cap=10, deadline=100)
        self.assertEqual(f.slept, [3, 2])

    def test_deadline_includes_time_spent_in_calls(self):
        f = Fake(*[Retryable()] * 9, took=2.0)
        self.assertRaises(Retryable, f.call, attempts=9, base=1, cap=1, deadline=7)
        self.assertEqual((f.calls, f.slept), (3, [1, 1]))
