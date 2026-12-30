import unittest

from ex05_rollout import rollout

H = [f"h{i}" for i in range(7)]


class Test(unittest.TestCase):
    def run_it(self, bad=(), boom=(), **kw):
        self.log = []

        def update(h):
            self.log.append(("u", h))
            if h in boom:
                raise RuntimeError(h)

        def healthy(h):
            self.log.append(("h", h))
            return h not in bad
        return rollout(H, update, healthy, **kw)

    def test_happy_path_order(self):
        r = self.run_it(canary=1, batch=3)
        self.assertEqual(r, {"status": "complete", "updated": H, "failed": [], "pending": []})
        self.assertEqual("".join(k + h[1] for k, h in self.log), "u0h0" "u1u2u3h1h2h3" "u4u5u6h4h5h6")

    def test_canary_failure_aborts_even_with_allowance(self):
        r = self.run_it(bad={"h0"}, batch=3, max_failures=5)
        self.assertEqual(r, {"status": "aborted", "updated": [], "failed": ["h0"], "pending": H[1:]})

    def test_allowance(self):
        r = self.run_it(bad={"h2"}, batch=3, max_failures=1)
        self.assertEqual((r["status"], r["failed"], r["pending"]), ("complete", ["h2"], []))
        r = self.run_it(bad={"h1", "h2"}, batch=3, max_failures=1)
        self.assertEqual(r, {"status": "aborted", "updated": ["h0", "h3"], "failed": ["h1", "h2"], "pending": H[4:]})

    def test_update_raises(self):
        r = self.run_it(boom={"h1"}, batch=2)
        self.assertEqual((r["status"], r["failed"], r["updated"]), ("aborted", ["h1"], ["h0", "h2"]))
        self.assertNotIn(("h", "h1"), self.log)

    def test_failure_in_last_batch_is_an_abort(self):
        r = self.run_it(bad={"h6"}, batch=6)
        self.assertEqual((r["status"], r["pending"]), ("aborted", []))

    def test_resume(self):
        r = self.run_it(done={"h0", "h1"}, bad={"h2"}, batch=3)
        self.assertEqual(r, {"status": "aborted", "updated": [], "failed": ["h2"], "pending": H[3:]})
        self.assertEqual(self.run_it(done=H)["status"], "complete")
        self.assertEqual(self.log, [])
