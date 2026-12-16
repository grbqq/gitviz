"""Commit geçmişini şerit (lane) düzenine yerleştir ve ASCII/Unicode çiz.

Algoritma, commit'leri git log sırasıyla (yeniden eskiye) tarar ve her
commit'i onu bekleyen bir şeride yerleştirir:

  * Commit bir şeridin ucundaysa o şeride konur.
  * Değilse boş şerit ya da yeni şerit açılır.
  * Commit'in ilk ebeveyni aynı şeritten devam eder; ek ebeveynler (merge)
    yeni şeritlere atanır.
"""

from __future__ import annotations

from dataclasses import dataclass

from .collect import Commit

LANE_COLORS = ("\033[36m", "\033[35m", "\033[32m", "\033[33m", "\033[34m", "\033[31m")
RESET = "\033[0m"


@dataclass(frozen=True)
class Row:
    commit: Commit
    lane: int
    state: tuple[bool, ...]  # hangi şeritler o satırda dolu


def layout(commits: list[Commit]) -> list[Row]:
    """Commit listesini şeritli satırlara çevir."""
    lanes: list[str | None] = []
    rows: list[Row] = []

    for commit in commits:
        if commit.hash in lanes:
            index = lanes.index(commit.hash)
            # Aynı commit'i bekleyen diğer şeritler bu satırda kapanır
            for lane_index, value in enumerate(lanes):
                if lane_index != index and value == commit.hash:
                    lanes[lane_index] = None
        elif None in lanes:
            index = lanes.index(None)
        else:
            index = len(lanes)
            lanes.append(None)

        lanes[index] = commit.parents[0] if commit.parents else None
        for parent in commit.parents[1:]:
            if parent not in lanes:
                lanes.append(parent)

        while lanes and lanes[-1] is None:
            lanes.pop()

        state = [value is not None for value in lanes]
        if index >= len(state):
            state.extend([False] * (index + 1 - len(state)))
        state[index] = True
        rows.append(Row(commit=commit, lane=index, state=tuple(state)))

    return rows


def colorize(text: str, color_code: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return f"{color_code}{text}{RESET}"


def render(rows: list[Row], use_color: bool = True) -> str:
    """Şeritli satırları metne dök."""
    lines: list[str] = []
    width = max((len(row.state) for row in rows), default=0)

    for row in rows:
        cells = []
        for index in range(width):
            active = index < len(row.state) and row.state[index]
            if index == row.lane:
                glyph = "◆" if row.commit.is_merge else "●"
                color = LANE_COLORS[row.lane % len(LANE_COLORS)]
                cells.append(colorize(glyph, color, use_color))
            elif active:
                cells.append("│")
            else:
                cells.append(" ")

        graph = " ".join(cells)
        commit = row.commit
        lines.append(
            f"{graph}  {commit.short}  {commit.date:%Y-%m-%d}  "
            f"{commit.author:<12}  {commit.subject}"
        )

    return "\n".join(lines)
