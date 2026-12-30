import copy
import unittest

from ex10_reconcile import reconcile


def own(spec, owner="me"):
    return {"owner": owner, "spec": spec}


class Test(unittest.TestCase):
    def test_all_actions_sorted(self):
        desired = {"d": {"r": 1}, "a": {"r": 1}, "b": {"r": 2}, "c": {"r": 1}}
        actual = {"b": own({"r": 1}), "c": own({"r": 1}), "d": own({"r": 1}, "helm"),
                  "e": own({"r": 9}), "f": own({}, "helm")}
        before = copy.deepcopy((desired, actual))
        self.assertEqual(reconcile(desired, actual, "me"), [
            ("create", "a", {"r": 1}), ("update", "b", {"r": 2}), ("conflict", "d", None), ("delete", "e", None)])
        self.assertEqual((desired, actual), before)

    def test_server_defaults_are_not_drift(self):
        actual = {"a": own({"replicas": 2, "strategy": "Rolling", "tpl": {"image": "x:1", "pull": "Always"}})}
        self.assertEqual(reconcile({"a": {"replicas": 2, "tpl": {"image": "x:1"}}}, actual, "me"), [])
        want = {"replicas": 2, "tpl": {"image": "x:2"}}
        self.assertEqual(reconcile({"a": want}, actual, "me"), [("update", "a", want)])

    def test_missing_field_is_drift_even_when_none(self):
        self.assertEqual(len(reconcile({"a": {"x": None}}, {"a": own({})}, "me")), 1)
        self.assertEqual(len(reconcile({"a": {"x": {"y": 1}}}, {"a": own({"x": 5})}, "me")), 1)

    def test_lists_compare_whole(self):
        self.assertEqual(len(reconcile({"a": {"p": [80]}}, {"a": own({"p": [80, 443]})}, "me")), 1)

    def test_converges(self):
        desired, actual = {"a": {"r": 1}, "b": {"r": 2}}, {"b": own({"r": 1, "x": 0}), "z": own({})}
        for kind, name, spec in reconcile(desired, actual, "me"):
            if kind == "delete":
                del actual[name]
            else:
                actual[name] = own({**actual.get(name, own({}))["spec"], **spec})
        self.assertEqual(reconcile(desired, actual, "me"), [])
