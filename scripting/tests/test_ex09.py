import unittest

from ex09_iam import is_allowed


def st(effect, action, resource="*"):
    return {"Effect": effect, "Action": action, "Resource": resource}


OBJ = "arn:aws:s3:::logs/2026/01/a.gz"


class Test(unittest.TestCase):
    def test_implicit_deny(self):
        self.assertFalse(is_allowed([], "s3:GetObject", OBJ))
        self.assertFalse(is_allowed([st("Allow", "s3:PutObject")], "s3:GetObject", OBJ))

    def test_wildcards(self):
        p = [st("Allow", ["s3:Get*", "s3:List?ucket"], ["arn:aws:s3:::logs/*"])]
        self.assertTrue(is_allowed(p, "s3:GetObject", OBJ))
        self.assertFalse(is_allowed(p, "s3:GetObject", "arn:aws:s3:::logs"))
        self.assertFalse(is_allowed(p, "s3:GetObject", "arn:aws:s3:::logs-private/x"))
        self.assertTrue(is_allowed(p, "s3:ListBucket", OBJ))
        self.assertFalse(is_allowed(p, "s3:Listucket", OBJ))

    def test_case(self):
        p = [st("Allow", "S3:getobject", "arn:aws:s3:::Logs/*")]
        self.assertTrue(is_allowed(p, "s3:GetObject", "arn:aws:s3:::Logs/a"))
        self.assertFalse(is_allowed(p, "s3:GetObject", "arn:aws:s3:::logs/a"))

    def test_other_characters_are_literal(self):
        p = [st("Allow", "s3:*", "arn:aws:s3:::b/[ab].t+t")]
        self.assertTrue(is_allowed(p, "s3:GetObject", "arn:aws:s3:::b/[ab].t+t"))
        self.assertFalse(is_allowed(p, "s3:GetObject", "arn:aws:s3:::b/a.t+t"))
        self.assertFalse(is_allowed(p, "s3:GetObject", "arn:aws:s3:::b/[ab]xttt"))

    def test_deny_wins_in_any_order(self):
        allow, deny = st("Allow", "*"), st("Deny", "s3:*", "arn:aws:s3:::logs/*")
        for p in ([allow, deny], [deny, allow]):
            self.assertFalse(is_allowed(p, "s3:GetObject", OBJ))
            self.assertTrue(is_allowed(p, "ec2:RunInstances", OBJ))

    def test_boundary(self):
        allow = [st("Allow", "*")]
        self.assertTrue(is_allowed(allow, "s3:GetObject", OBJ, boundary=[st("Allow", "s3:*")]))
        self.assertFalse(is_allowed(allow, "iam:CreateUser", OBJ, boundary=[st("Allow", "s3:*")]))
        self.assertFalse(is_allowed([], "s3:GetObject", OBJ, boundary=allow))
        self.assertFalse(is_allowed(allow, "s3:GetObject", OBJ, boundary=[]))
        self.assertFalse(is_allowed(allow, "s3:GetObject", OBJ, boundary=allow + [st("Deny", "s3:Get*")]))
