"""ex04: manifest policy checker (Week 4).

lint(obj) takes one parsed Kubernetes object and returns a sorted list of
("Kind/name", container name, rule). Rules:

    latest-tag          no tag, or the tag is `latest` (an image pinned by @sha256: is fine)
    no-requests         cpu or memory request missing
    no-memory-limit     memory limit missing
    may-run-as-root     runAsNonRoot isn't true (the container's setting beats the pod's)
    no-readiness-probe  only for Deployment, StatefulSet and DaemonSet, never for init containers

Handle Pod, Deployment, StatefulSet, DaemonSet, ReplicaSet, Job, CronJob, and `List`
(lint every item). Any other kind returns []. Init containers are checked too.
Remember: a registry can have a port (`host:5000/app` has no tag), and any field can be missing.
"""


def lint(obj):
    raise NotImplementedError
