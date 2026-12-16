"""graph.py testleri."""

import unittest
from datetime import datetime

from gitviz.collect import Commit
from gitviz.graph import layout, render


def commit(hash_, parents=(), author="Naim", subject="iş"):
    return Commit(
        hash=hash_,
        parents=tuple(parents),
        author=author,
        date=datetime(2026, 12, 16, 20, 0),
        subject=subject,
    )


H = lambda letter: letter * 40  # noqa: E731


class LayoutTests(unittest.TestCase):
    def test_linear_history_uses_one_lane(self):
        commits = [commit(H("c"), (H("b"),)), commit(H("b"), (H("a"),)), commit(H("a"))]
        rows = layout(commits)
        self.assertEqual([row.lane for row in rows], [0, 0, 0])
        self.assertTrue(all(row.state == (True,) for row in rows))

    def test_merge_opens_second_lane(self):
        # M merge -> A ve B; A önce, sonra B
        commits = [
            commit(H("d"), (H("a"), H("b")), subject="merge"),
            commit(H("a")),
            commit(H("b")),
        ]
        rows = layout(commits)
        self.assertEqual(rows[0].lane, 0)
        self.assertEqual(rows[0].state, (True, True))  # iki dal da açık
        self.assertEqual(rows[1].lane, 0)
        self.assertEqual(rows[2].lane, 1)

    def test_two_independent_tips_get_separate_lanes(self):
        commits = [
            commit(H("a"), (H("c"),)),
            commit(H("b"), (H("c"),)),
            commit(H("c")),
        ]
        rows = layout(commits)
        self.assertEqual(rows[0].lane, 0)
        self.assertEqual(rows[1].lane, 1)
        self.assertEqual(rows[2].lane, 0)


class RenderTests(unittest.TestCase):
    def test_renders_commit_line(self):
        rows = layout([commit(H("a"), (), subject="merhaba dünya")])
        text = render(rows, use_color=False)
        self.assertIn("merhaba dünya", text)
        self.assertIn("●", text)
        self.assertIn("aaaaaaa", text)

    def test_merge_glyph(self):
        rows = layout([commit(H("a"), (H("b"), H("c")), subject="merge")])
        self.assertIn("◆", render(rows, use_color=False))

    def test_lane_bar_visible_for_parallel_branch(self):
        rows = layout(
            [
                commit(H("d"), (H("a"), H("b"))),
                commit(H("a")),
                commit(H("b")),
            ]
        )
        lines = render(rows, use_color=False).splitlines()
        self.assertIn("│", lines[1])


if __name__ == "__main__":
    unittest.main()
