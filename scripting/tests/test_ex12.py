import unittest

from ex12_alertgroup import Grouper


def lab(instance, alert="HighLatency", severity="warning", service="api"):
    return {"alertname": alert, "service": service, "severity": severity, "instance": instance}


W = ("api", "HighLatency", "warning")
C = ("api", "Down", "critical")


class Test(unittest.TestCase):
    def setUp(self):
        self.g = Grouper(repeat=100)

    def fire(self, ts, *a, **k):
        return self.g.receive(ts, "firing", lab(*a, **k))

    def heal(self, ts, *a, **k):
        return self.g.receive(ts, "resolved", lab(*a, **k))

    def test_storm_is_one_page(self):
        out = [self.fire(i // 10, f"i{i}") for i in range(300)]
        self.assertEqual(out[0], {"kind": "firing", "group": W, "count": 1})
        self.assertEqual(out[1:], [None] * 299)

    def test_repeat_with_current_count(self):
        self.fire(0, "a")
        self.assertIsNone(self.fire(99, "b"))
        self.assertEqual(self.fire(100, "a"), {"kind": "firing", "group": W, "count": 2})
        self.assertIsNone(self.fire(150, "a"))

    def test_resolved_once_when_all_clear(self):
        self.fire(0, "a")
        self.fire(1, "b")
        self.assertIsNone(self.heal(2, "a"))
        self.assertIsNone(self.heal(3, "zzz"))
        self.assertEqual(self.heal(4, "b"), {"kind": "resolved", "group": W, "count": 0})
        self.assertIsNone(self.heal(5, "b"))
        self.assertEqual(self.fire(6, "a")["kind"], "firing")

    def test_services_and_alerts_are_separate(self):
        self.assertIsNotNone(self.fire(0, "a"))
        self.assertIsNotNone(self.fire(0, "a", service="db"))
        self.assertIsNotNone(self.fire(0, "a", alert="Errors"))

    def test_inhibition(self):
        self.assertEqual(self.fire(0, "a", "Down", "critical")["group"], C)
        self.assertIsNone(self.fire(1, "a"))
        self.assertIsNotNone(self.fire(1, "a", service="db"))
        self.assertEqual(self.heal(2, "a", "Down", "critical")["kind"], "resolved")
        self.assertEqual(self.fire(3, "b"), {"kind": "firing", "group": W, "count": 2})

    def test_inhibited_group_that_never_paged_resolves_silently(self):
        self.fire(0, "a", "Down", "critical")
        self.fire(1, "a")
        self.heal(2, "a", "Down", "critical")
        self.assertIsNone(self.heal(3, "a"))

    def test_resolve_under_inhibition_is_silent_and_resets(self):
        self.fire(0, "a")
        self.fire(1, "x", "Down", "critical")
        self.assertIsNone(self.heal(2, "a"))
        self.heal(3, "x", "Down", "critical")
        self.assertEqual(self.fire(4, "a"), {"kind": "firing", "group": W, "count": 1})
