"""gitviz komut satırı."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .collect import GitError, collect_commits
from .graph import layout, render
from .stats import activity, format_range, sparkline, summarize


def cmd_graph(args: argparse.Namespace) -> int:
    try:
        commits = collect_commits(repo=args.repo, limit=args.limit, all_branches=args.all, author=args.author)
    except GitError as exc:
        print(f"gitviz: {exc}", file=sys.stderr)
        return 1

    if not commits:
        print("commit bulunamadı", file=sys.stderr)
        return 1

    summary = summarize(commits)
    rows = layout(commits)

    if args.json:
        payload = {
            "commits": [
                {
                    "hash": commit.hash,
                    "parents": list(commit.parents),
                    "author": commit.author,
                    "date": commit.date.isoformat(),
                    "subject": commit.subject,
                }
                for commit in commits
            ],
            "stats": summary,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    use_color = not args.no_color and sys.stdout.isatty()
    print(render(rows, use_color=use_color))
    print()
    print(f"toplam {summary['total']} commit · {format_range(summary)}")

    if args.author is None and summary["authors"]:
        top = list(summary["authors"].items())[:3]
        print("katkıcılar: " + ", ".join(f"{name} ({count})" for name, count in top))

    daily = activity(commits, days=14)
    if daily:
        counts = [count for _, count in daily]
        print(f"son 14 gün: {sparkline(counts)}  (en yoğun gün: {max(counts)} commit)")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gitviz",
        description="Bir git deposunun commit geçmişini terminalde grafikle.",
    )
    parser.add_argument("--version", action="version", version=f"gitviz {__version__}")
    parser.add_argument("--repo", default=".", help="depo yolu (varsayılan: .)")
    parser.add_argument("--limit", type=int, default=30, help="en fazla kaç commit")
    parser.add_argument("--all", action="store_true", help="tüm dalları dahil et")
    parser.add_argument("--author", help="yalnızca bu yazarın commit'leri")
    parser.add_argument("--json", action="store_true", help="JSON çıktı")
    parser.add_argument("--no-color", action="store_true", help="renkleri kapat")
    parser.set_defaults(func=cmd_graph)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
