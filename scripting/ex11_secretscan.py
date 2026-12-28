"""ex11: find and redact secrets (Week 11).

Rules:
    aws-key      AKIA followed by exactly 16 characters from A-Z 0-9 (not part of a longer word)
    github-token ghp_ followed by exactly 36 letters or digits (not part of a longer word)
    private-key  -----BEGIN <anything or nothing> PRIVATE KEY-----
    password     password, passwd, secret or token (any case, also as the end of a longer name such
                 as DB_PASSWORD), then = or :, optional spaces and quotes, then a value of 6+
                 characters with no spaces or quotes.
                 A reference isn't a secret: ignore values starting with $ or { or <, and
                 ignore a value that is already [REDACTED]

scan(lines)  -> [(line number from 1, rule), ...] in line order, rules in the order above, at most one
                finding per rule per line. A line containing `scan:allow` is skipped.
                Never return the secret itself.
redact(line) -> the line with every secret value replaced by [REDACTED]; the key name stays.
                scan:allow doesn't matter here: a log line is always redacted.
"""


def scan(lines):
    raise NotImplementedError


def redact(line):
    raise NotImplementedError
