"""Book registry.

Upstream CI workflow files ``.github/workflows/convert-files-<lang>.yml`` are the
single source of truth for which books exist and with which conversion inputs.
Local-only entries (the synthetic Czech test fixture) come from
``localization/config/local-books.json`` and are always flagged ``fixture``.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from . import repo_root

INPUT_KEYS = ("language", "date_format", "book_directory", "book_main_file", "front_image_file", "spell_descriptions_path")


@dataclass(frozen=True)
class Book:
    language: str
    date_format: str
    book_directory: str
    book_main_file: str
    front_image_file: str = ""
    spell_descriptions_path: str = ""
    job: str = ""
    source: str = ""  # file the entry was read from
    fixture: bool = False

    @property
    def key(self) -> str:
        return f"{self.language}/{self.book_main_file}"

    def to_dict(self) -> dict:
        return asdict(self)


def _unquote(v: str) -> str:
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return v


def parse_workflow(text: str, source: str = "") -> list[Book]:
    """Parse the minimal YAML subset used by convert-files-<lang>.yml (no PyYAML needed)."""
    out: list[Book] = []
    job = None
    inputs: dict[str, str] | None = None
    in_with = False
    for line in text.splitlines():
        if re.match(r"^  [A-Za-z0-9_.-]+:\s*$", line):
            if job and inputs is not None:
                out.append(_mk(job, inputs, source))
            job = line.strip()[:-1]
            inputs = {}
            in_with = False
            continue
        if job is None:
            continue
        if re.match(r"^    with:\s*$", line):
            in_with = True
            continue
        if re.match(r"^    \S", line):
            in_with = False
            continue
        m = re.match(r"^      ([a-z_]+):\s*(.*)$", line)
        if in_with and m and inputs is not None:
            inputs[m.group(1)] = _unquote(m.group(2))
    if job and inputs is not None:
        out.append(_mk(job, inputs, source))
    return [b for b in out if b.book_directory]


def _mk(job: str, inputs: dict[str, str], source: str) -> Book:
    kw = {k: inputs.get(k, "") for k in INPUT_KEYS}
    return Book(job=job, source=source, **kw)


def load_ci_books(root: Path | None = None) -> list[Book]:
    root = root or repo_root()
    books: list[Book] = []
    for wf in sorted((root / ".github" / "workflows").glob("convert-files-*.yml")):
        rel = wf.relative_to(root).as_posix()
        books.extend(parse_workflow(wf.read_text(encoding="utf-8"), rel))
    return books


def load_local_books(root: Path | None = None) -> list[Book]:
    root = root or repo_root()
    cfg = root / "localization" / "config" / "local-books.json"
    if not cfg.exists():
        return []
    data = json.loads(cfg.read_text(encoding="utf-8"))
    out = []
    for entry in data.get("books", []):
        kw = {k: entry.get(k, "") for k in INPUT_KEYS}
        out.append(Book(job=entry.get("job", "local"), source=cfg.relative_to(root).as_posix(), fixture=bool(entry.get("fixture", False)), **kw))
    return out


def all_books(root: Path | None = None) -> list[Book]:
    return load_ci_books(root) + load_local_books(root)


def find_book(spec: str, root: Path | None = None) -> Book:
    """Find by ``lang/main_file``, main file, or book directory."""
    cands = all_books(root)
    for b in cands:
        if spec in (b.key, b.book_main_file, b.book_directory, b.book_directory.rstrip("/").split("/")[-1]):
            return b
    raise SystemExit(f"Unknown book '{spec}'. Known: {', '.join(b.key for b in cands)}")
