import unittest

from ex01_logtop import summarise


def line(ip, status=200, ms=10):
    return f'{ip} - - [12/Mar/2026:10:15:32 +0000] "GET /x HTTP/1.1" {status} 512 {ms}'


class Test(unittest.TestCase):
    def test_counts_and_ties(self):
        r = summarise([line("b"), line("a"), line("c"), line("c"), line("d")], k=3)
        self.assertEqual(r["total"], 5)
        self.assertEqual(r["top_ips"], [("c", 2), ("a", 1), ("b", 1)])

    def test_error_ratio_is_5xx_only(self):
        r = summarise([line("a", 500), line("a", 503), line("a", 404), line("a", 200)])
        self.assertEqual(r["error_ratio"], 0.5)

    def test_p99_nearest_rank(self):
        self.assertEqual(summarise(line("a", ms=i) for i in range(1, 101))["p99_ms"], 99)
        self.assertEqual(summarise([line("a", ms=7)])["p99_ms"], 7)

    def test_bad_lines_do_not_crash(self):
        r = summarise(["", "garbage", line("a", "abc"), line("a", ms="-"), line("a")])
        self.assertEqual((r["total"], r["bad_lines"]), (1, 4))

    def test_empty(self):
        r = summarise([])
        self.assertEqual((r["total"], r["top_ips"], r["error_ratio"], r["p99_ms"]), (0, [], 0.0, None))
