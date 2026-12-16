"""git log çıktısını oku ve Commit nesnelerine çevir."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from datetime import datetime

RECORD_SEP = "\x1e"
FIELD_SEP = "\x1f"
FORMAT = f"%H{FIELD_SEP}%P{FIELD_SEP}%an{FIELD_SEP}%aI{FIELD_SEP}%s{RECORD_SEP}"


@dataclass(frozen=True)
class Commit:
    hash: str
    parents: tuple[str, ...]
    author: str
    date: datetime
    subject: str

    @property
    def short(self) -> str:
        return self.hash[:7]

    @property
    def is_merge(self) -> bool:
        return len(self.parents) > 1


class GitError(RuntimeError):
    pass


def parse_git_log(text: str) -> list[Commit]:
    """`git log --format=...` çıktısını Commit listesine çevir."""
    commits: list[Commit] = []
    for record in text.split(RECORD_SEP):
        record = record.strip("\n")
        if not record.strip():
            continue
        parts = record.split(FIELD_SEP)
        if len(parts) < 5:
            raise GitError(f"beklenmeyen git log kaydı: {record[:80]!r}")

        hash_, parents_text, author, date_text = parts[0].strip(), parts[1].strip(), parts[2].strip(), parts[3].strip()
        subject = FIELD_SEP.join(parts[4:]).strip()
        parents = tuple(parents_text.split()) if parents_text else ()

        try:
            date = datetime.fromisoformat(date_text)
        except ValueError:
            date = datetime(1970, 1, 1)

        commits.append(Commit(hash=hash_, parents=parents, author=author, date=date, subject=subject))
    return commits


def collect_commits(
    repo: str = ".",
    limit: int = 30,
    all_branches: bool = False,
    author: str | None = None,
) -> list[Commit]:
    """git deposundan commit geçmişini oku."""
    command = ["git", "-C", repo, "log", "--no-color", f"--format={FORMAT}", f"-n{max(1, limit)}"]
    if all_branches:
        command.append("--all")
    if author:
        command.append(f"--author={author}")

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as exc:
        raise GitError(f"git çalıştırılamadı: {exc}") from exc

    if result.returncode != 0:
        message = result.stderr.strip() or "bilinmeyen hata"
        raise GitError(message.splitlines()[0] if message else message)

    return parse_git_log(result.stdout)
