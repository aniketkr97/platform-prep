"""ex10: the core of a controller (Week 10).

desired: {name: spec}      what Git says
actual:  {name: {"owner": str, "spec": spec}}      what the cluster has

reconcile(desired, actual, owner) returns actions sorted by name:
    ("create", name, spec)    desired, doesn't exist
    ("update", name, spec)    exists, owned by us, drifted
    ("delete", name, None)    owned by us, no longer desired
    ("conflict", name, None)  desired, but someone else owns it: never touch it
Objects owned by others that aren't desired are ignored.

Drift: some field in the desired spec differs from the actual one. Fields that exist only in the
actual spec are server defaults, not drift. Compare nested dicts the same way; compare lists and
other values with ==. Don't modify the inputs.
"""


def reconcile(desired, actual, owner):
    raise NotImplementedError
