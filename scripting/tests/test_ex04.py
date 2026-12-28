import unittest

from ex04_manifestlint import lint

GOOD = {
    "name": "app", "image": "reg.io/app:1.2",
    "resources": {"requests": {"cpu": "100m", "memory": "64Mi"}, "limits": {"memory": "64Mi"}},
    "securityContext": {"runAsNonRoot": True}, "readinessProbe": {"httpGet": {}},
}


def deploy(*containers, kind="Deployment", **pod):
    return {"kind": kind, "metadata": {"name": "web"},
            "spec": {"template": {"spec": {"containers": list(containers), **pod}}}}


def rules(obj):
    return [r for _, _, r in lint(obj)]


class Test(unittest.TestCase):
    def test_good(self):
        self.assertEqual(lint(deploy(GOOD)), [])

    def test_everything_missing(self):
        self.assertEqual(lint(deploy({"name": "c", "image": "nginx"})), [
            ("Deployment/web", "c", r) for r in
            ("latest-tag", "may-run-as-root", "no-memory-limit", "no-readiness-probe", "no-requests")])

    def test_images(self):
        for image, bad in {"nginx": True, "nginx:latest": True, "nginx:1.27": False,
                           "host:5000/app": True, "host:5000/app:v1": False,
                           "app@sha256:abc": False, "host:5000/app:latest@sha256:abc": False}.items():
            with self.subTest(image):
                self.assertEqual("latest-tag" in rules(deploy({**GOOD, "image": image})), bad)

    def test_root_inheritance(self):
        c = {k: v for k, v in GOOD.items() if k != "securityContext"}
        pod = {"securityContext": {"runAsNonRoot": True}}
        self.assertEqual(rules(deploy(c, **pod)), [])
        c["securityContext"] = {"runAsNonRoot": False}
        self.assertEqual(rules(deploy(c, **pod)), ["may-run-as-root"])

    def test_other_kinds(self):
        c = {k: v for k, v in GOOD.items() if k != "readinessProbe"}
        self.assertEqual(lint({"kind": "Pod", "metadata": {"name": "p"}, "spec": {"containers": [c]}}), [])
        self.assertEqual(lint(deploy(c, kind="Job")), [])
        self.assertEqual(rules(deploy(c, kind="StatefulSet")), ["no-readiness-probe"])
        cron = {"kind": "CronJob", "metadata": {"name": "n"},
                "spec": {"jobTemplate": {"spec": {"template": {"spec": {"containers": [{**c, "image": "x"}]}}}}}}
        self.assertEqual(lint(cron), [("CronJob/n", "app", "latest-tag")])
        self.assertEqual(lint({"kind": "Service", "metadata": {"name": "s"}, "spec": {}}), [])

    def test_init_and_list(self):
        init = {k: v for k, v in GOOD.items() if k != "readinessProbe"}
        self.assertEqual(lint(deploy(GOOD, initContainers=[init])), [])
        lst = {"kind": "List", "items": [deploy({**GOOD, "image": "x"}), deploy(GOOD, initContainers=[{**init, "name": "i", "image": "y"}])]}
        self.assertEqual(lint(lst), [("Deployment/web", "app", "latest-tag"), ("Deployment/web", "i", "latest-tag")])
