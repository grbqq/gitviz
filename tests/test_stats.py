"""stats.py testleri."""

import unittest
from datetime import datetime, timedelta

from gitviz.collect import Commit
from gitviz.stats import activity, format_range, sparkline, summarize


def commit(hash_, author, day, subject="iş"):
    return Commit(
        hash=hash_,
        parents=(),
        author=author,
        date=datetime(2026, 12, day, 12, 0),
        subject=subject,
    )


class SummarizeTests(unittest.TestCase):
    def test_counts_authors_and_days(self):
        commits = [
            commit("a" * 40, "Naim", 10),
            commit("b" * 40, "Naim", 10),
            commit("c" * 40, "Ayse", 12),
        ]
        summary = summarize(commits)
        self.assertEqual(summary["total"], 3)
        self.assertEqual(summary["authors"]["Naim"], 2)
        self.assertEqual(summary["days"]["2026-12-10"], 2)

    def test_range(self):
        commits = [commit("a" * 40, "Naim", 10), commit("b" * 40, "Naim", 12)]
        self.assertIn("2026-12-10", format_range(summarize(commits)))
        self.assertIn("2026-12-12", format_range(summarize(commits)))

    def test_empty_summary(self):
        summary = summarize([])
        self.assertEqual(summary["total"], 0)
        self.assertEqual(format_range(summary), "boş geçmiş")


class SparklineTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sparkline([]), "")

    def test_zero_values(self):
        self.assertEqual(sparkline([0, 0, 0]), "···")

    def test_peak_is_full_block(self):
        line = sparkline([1, 5, 0])
        self.assertEqual(line[1], "█")
        self.assertNotEqual(line[0], "█")


class ActivityTests(unittest.TestCase):
    def test_returns_requested_number_of_days(self):
        commits = [commit("a" * 40, "Naim", 16), commit("b" * 40, "Naim", 14)]
        days = activity(commits, days=14)
        self.assertEqual(len(days), 14)
        self.assertEqual(days[-1], ("2026-12-16", 1))
        self.assertEqual(days[-3][1], 1)

    def test_empty_commits(self):
        self.assertEqual(activity([]), [])


if __name__ == "__main__":
    unittest.main()
