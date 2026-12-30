"""ex09: evaluate an IAM policy (Week 9).

A statement: {"Effect": "Allow" | "Deny", "Action": str or list, "Resource": str or list}

is_allowed(statements, action, resource, boundary=None):
    1. A matching Deny anywhere (policy or boundary) -> False
    2. No matching Allow in the policy               -> False   (implicit deny)
    3. A boundary is given and has no matching Allow -> False   (a boundary only limits)
    4. Otherwise                                     -> True

Patterns: `*` matches any run of characters (including none, `/` and `:`), `?` matches exactly one.
Every other character is literal. Actions are case-insensitive, resources are case-sensitive.
An empty boundary list still counts as a boundary.
"""


def is_allowed(statements, action, resource, boundary=None):
    raise NotImplementedError
