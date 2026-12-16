"""Commit geçmişinden özet istatistikler ve etkinlik grafiği."""

from __future__ import annotations

from collections import Counter
from datetime import date, timedelta

from .collect import Commit

SPARK_CHARS = "▁▂▃▄▅▆▇█"


def summarize(commits: list[Commit]) -> dict:
    """Toplam, katkıcılar, günlük dağılım ve tarih aralığı."""
    authors = Counter(commit.author for commit in commits)
    days = Counter(commit.date.date().isoformat() for commit in commits)
    dates = [commit.date for commit in commits]

    return {
        "total": len(commits),
        "authors": dict(authors.most_common()),
        "days": dict(sorted(days.items())),
        "first": min(dates).isoformat() if dates else None,
        "last": max(dates).isoformat() if dates else None,
    }


def sparkline(values: list[int]) -> str:
    """Küçük sayı dizisini blok karakterlerle tek satıra çevir."""
    if not values:
        return ""
    maximum = max(values)
    if maximum <= 0:
        return "·" * len(values)

    chars = []
    for value in values:
        index = round(value / maximum * (len(SPARK_CHARS) - 1))
        chars.append(SPARK_CHARS[max(0, min(len(SPARK_CHARS) - 1, index))])
    return "".join(chars)


def activity(commits: list[Commit], days: int = 14) -> list[tuple[str, int]]:
    """Son N günün (gün, commit sayısı) listesi — eski günden yeniye."""
    counts = Counter(commit.date.date() for commit in commits)
    if not counts:
        return []
    end = max(counts)
    start = end - timedelta(days=days - 1)
    result = []
    current = start
    while current <= end:
        result.append((current.isoformat(), counts.get(current, 0)))
        current += timedelta(days=1)
    return result


def format_range(summary: dict) -> str:
    if not summary.get("first"):
        return "boş geçmiş"
    first = summary["first"][:10]
    last = summary["last"][:10]
    return f"{first} → {last}"
