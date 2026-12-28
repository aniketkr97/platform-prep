"""ex01: summarise an access log (Week 1).

One line looks like this. The last field is the response time in ms:
    10.0.0.7 - - [12/Mar/2026:10:15:32 +0000] "GET /api/v1/users HTTP/1.1" 200 512 37

Return a dict:
    total        valid lines
    bad_lines    lines that don't parse (blank lines count as bad; never crash)
    top_ips      [(ip, count), ...] the k busiest, most requests first, ties by ip (string order)
    error_ratio  share of valid lines with status 500-599 (0.0 if there are none)
    p99_ms       99th percentile latency, nearest-rank: sorted[ceil(0.99 * n) - 1]; None if n == 0

`lines` is any iterable, possibly a generator over a 50 GB file. Don't store the lines.
"""


def summarise(lines, k=3):
    raise NotImplementedError
