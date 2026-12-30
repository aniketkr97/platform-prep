import unittest

from ex07_lease import FencedStore, LeaseServer, StaleToken


class Test(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.s = LeaseServer(clock=lambda: self.now)

    def test_mutual_exclusion_and_expiry(self):
        a = self.s.acquire("k", "A", 10)
        self.assertIsNotNone(a)
        self.assertIsNone(self.s.acquire("k", "B", 10))
        self.assertIsNone(self.s.acquire("k", "A", 10))
        self.now = 10
        b = self.s.acquire("k", "B", 10)
        self.assertGreater(b, a)

    def test_tokens_rise_across_keys_and_releases(self):
        t = [self.s.acquire(k, "A", 5) for k in "xyz"]
        self.assertTrue(self.s.release("x", t[0]))
        t.append(self.s.acquire("x", "A", 5))
        self.assertEqual(t, sorted(set(t)))

    def test_renew(self):
        a = self.s.acquire("k", "A", 10)
        self.now = 9
        self.assertTrue(self.s.renew("k", a, 10))
        self.now = 18
        self.assertIsNone(self.s.acquire("k", "B", 10))
        self.now = 19
        self.assertFalse(self.s.renew("k", a, 10))

    def test_an_old_holder_cannot_release_or_renew(self):
        a = self.s.acquire("k", "A", 10)
        self.now = 11
        b = self.s.acquire("k", "B", 10)
        self.assertFalse(self.s.release("k", a))
        self.assertFalse(self.s.renew("k", a, 10))
        self.assertIsNone(self.s.acquire("k", "C", 10))
        self.assertTrue(self.s.release("k", b))
        self.assertFalse(self.s.release("k", b))
        self.assertFalse(self.s.release("nope", 1))

    def test_paused_holder_is_fenced_off(self):
        st = FencedStore()
        a = self.s.acquire("k", "A", 10)
        st.write("f", "a1", a)
        st.write("f", "a2", a)
        self.now = 11
        b = self.s.acquire("k", "B", 10)
        st.write("f", "b1", b)
        with self.assertRaises(StaleToken):
            st.write("f", "a3", a)
        self.assertEqual(st.read("f"), "b1")
        st.write("other", "fine", a)
        self.assertIsNone(st.read("missing"))
