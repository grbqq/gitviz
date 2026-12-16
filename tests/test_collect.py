"""collect.py testleri."""

import os
import subprocess
import tempfile
import unittest

from gitviz.collect import FIELD_SEP, RECORD_SEP, GitError, parse_git_log


def record(hash_, parents, author, date, subject):
    return FIELD_SEP.join([hash_, parents, author, date, subject]) + RECORD_SEP


class ParseTests(unittest.TestCase):
    def test_parses_normal_commit(self):
        text = record("a" * 40, "b" * 40, "Naim", "2026-12-16T20:00:00+03:00", "feat: bir şey")
        commits = parse_git_log(text)
        self.assertEqual(len(commits), 1)
        commit = commits[0]
        self.assertEqual(commit.hash, "a" * 40)
        self.assertEqual(commit.parents, ("b" * 40,))
        self.assertEqual(commit.author, "Naim")
        self.assertEqual(commit.subject, "feat: bir şey")
        self.assertEqual(commit.short, "aaaaaaa")
        self.assertFalse(commit.is_merge)

    def test_parses_root_commit(self):
        commits = parse_git_log(record("a" * 40, "", "Naim", "2026-12-16T20:00:00+03:00", "ilk"))
        self.assertEqual(commits[0].parents, ())

    def test_parses_merge_commit(self):
        text = record("m" * 40, "a" * 40 + " " + "b" * 40, "Naim", "2026-12-16T20:00:00+03:00", "merge")
        commits = parse_git_log(text)
        self.assertEqual(len(commits[0].parents), 2)
        self.assertTrue(commits[0].is_merge)

    def test_ignores_empty_records(self):
        self.assertEqual(parse_git_log("\n" + RECORD_SEP + "\n"), [])

    def test_rejects_malformed_record(self):
        with self.assertRaises(GitError):
            parse_git_log("bozuk" + RECORD_SEP)


class GitRepoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = cls.tmp.name
        subprocess.run(["git", "init", "-q", "-b", "main", cls.repo], check=True)
        for index in range(3):
            path = os.path.join(cls.repo, "f.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(str(index))
            subprocess.run(["git", "-C", cls.repo, "add", "."], check=True)
            subprocess.run(
                [
                    "git", "-C", cls.repo,
                    "-c", "user.name=Naim",
                    "-c", "user.email=naim@example.invalid",
                    "commit", "-q", "-m", f"commit {index}",
                ],
                check=True,
            )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_collects_commits(self):
        from gitviz.collect import collect_commits

        commits = collect_commits(self.repo, limit=10)
        self.assertEqual(len(commits), 3)
        self.assertEqual(commits[0].subject, "commit 2")
        self.assertEqual(commits[0].author, "Naim")

    def test_limit(self):
        from gitviz.collect import collect_commits

        self.assertEqual(len(collect_commits(self.repo, limit=2)), 2)

    def test_author_filter(self):
        from gitviz.collect import collect_commits

        self.assertEqual(len(collect_commits(self.repo, author="Naim")), 3)
        self.assertEqual(len(collect_commits(self.repo, author="Baskasi")), 0)

    def test_not_a_repo(self):
        from gitviz.collect import collect_commits

        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(GitError):
                collect_commits(empty)


if __name__ == "__main__":
    unittest.main()
