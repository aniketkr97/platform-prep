import threading
import time
import unittest

from ex02_healthcheck import check_all


class Test(unittest.TestCase):
    def test_states(self):
        def probe(t, timeout):
            if isinstance(t, int):
                return t
            raise {"slow": TimeoutError, "refused": ConnectionRefusedError, "bug": KeyError}[t]()
        r = check_all([200, 302, 404, 503, "slow", "refused", "bug"], probe)
        self.assertEqual(r, {
            200: ("up", 200), 302: ("up", 302), 404: ("down", 404), 503: ("down", 503),
            "slow": ("down", "TimeoutError"), "refused": ("down", "ConnectionRefusedError"),
            "bug": ("error", "KeyError")})

    def test_bounded_and_parallel(self):
        lock, now, peak = threading.Lock(), 0, 0

        def probe(t, timeout):
            nonlocal now, peak
            with lock:
                now += 1
                peak = max(peak, now)
            time.sleep(0.02)
            with lock:
                now -= 1
            return 200
        self.assertEqual(len(check_all(range(40), probe, workers=8)), 40)
        self.assertLessEqual(peak, 8)
        self.assertGreater(peak, 1)

    def test_duplicates_and_timeout_passed(self):
        seen = []
        check_all(["a", "a", "b"], lambda t, timeout: seen.append((t, timeout)) or 200, timeout=1.5)
        self.assertEqual(sorted(seen), [("a", 1.5), ("b", 1.5)])

    def test_empty(self):
        self.assertEqual(check_all([], None), {})
