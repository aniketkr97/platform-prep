import unittest

from ex11_secretscan import redact, scan

# Built at run time so that real secret scanners don't flag this file.
AWS = "AKIA" + "ABCDEFGH" + "12345678"
GH = "ghp" + "_" + "a1B2" * 9
KEY = "-----BEGIN RSA " + "PRIVATE KEY-----"


class Test(unittest.TestCase):
    def test_finds_each_rule(self):
        lines = ["ok", f"id={AWS}", f"clone https://{GH}@github.com/x", KEY, 'DB_PASSWORD: "hunter22"',
                 "-----BEGIN " + "PRIVATE KEY-----"]
        self.assertEqual(scan(lines), [(2, "aws-key"), (3, "github-token"), (4, "private-key"),
                                       (5, "password"), (6, "private-key")])

    def test_exact_lengths(self):
        self.assertEqual(scan([AWS + "9", "X" + AWS, AWS[:-1], GH + "z", GH[:-1]]), [])

    def test_references_and_short_values_are_fine(self):
        self.assertEqual(scan(["password=$DB_PASS", "password: ${DB_PASS}", "token={{ vault }}",
                               "secret=<fill me>", "password=abc", "password policy: rotate", "token_count=1234567"]), [])

    def test_allow_and_multiple_rules(self):
        self.assertEqual(scan([f"password={AWS}  # scan:allow", f"token={AWS} {AWS}"]),
                         [(2, "aws-key"), (2, "password")])

    def test_redact(self):
        self.assertEqual(redact(f"id={AWS} ok"), "id=[REDACTED] ok")
        self.assertEqual(redact('Password: "hunter22", user=bob'), 'Password: "[REDACTED]", user=bob')
        self.assertEqual(redact("token=abcdef secret=ghijkl # scan:allow"),
                         "token=[REDACTED] secret=[REDACTED] # scan:allow")
        self.assertEqual(redact("nothing here"), "nothing here")

    def test_redacted_output_scans_clean(self):
        for line in (f"token={AWS}", f"{GH} password=hunter22", KEY):
            self.assertEqual(scan([redact(line)]), [])
