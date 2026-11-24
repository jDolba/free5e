"""Translation status / coverage computed from the source inventory + TM.

Only TM entries whose ``source_sha256`` matches the *current* source section count
as translated. Fixture books are never counted.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import inventory
from .books import Book

TM_STATUSES = ("draft", "translated", "reviewed", "approved")
COUNTED_STATUSES = ("translated", "reviewed", "approved")
TM_REQUIRED = ("id", "source_sha256", "source_rev", "target_path", "status")


class TmError(ValueError):
    pass


def load_tm(path: Path) -> list[dict]:
    entries = []
    if not path.exists():
        return entries
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError as exc:
            raise TmError(f"{path}:{n}: invalid JSON: {exc}") from exc
        validate_tm_entry(e, f"{path}:{n}")
        entries.append(e)
    return entries


def validate_tm_entry(e: dict, where: str = "") -> None:
    missing = [k for k in TM_REQUIRED if k not in e]
    if missing:
        raise TmError(f"{where}: missing keys {missing}")
    if e["status"] not in TM_STATUSES:
        raise TmError(f"{where}: invalid status {e['status']!r} (allowed: {TM_STATUSES})")
    if len(str(e["source_sha256"])) != 64:
        raise TmError(f"{where}: source_sha256 must be a sha256 hex digest")


def compute(root: Path, source_books: list[Book], fixture_books: list[Book], tm_entries: list[dict],
            target_language: str = "cs-CZ", rev: str | None = None) -> dict:
    by_id = {}
    for e in tm_entries:
        by_id[e["id"]] = e
    books = []
    used = set()
    for b in source_books:
        inv = inventory.inventory_book(root, b, rev)
        translated = stale = words_done = 0
        for s in inv["sections"]:
            e = by_id.get(s["id"])
            if not e:
                continue
            used.add(s["id"])
            if e["status"] in COUNTED_STATUSES and e["source_sha256"] == s["sha256"]:
                translated += 1
                words_done += s["words"]
            elif e["source_sha256"] != s["sha256"]:
                stale += 1
        n = len(inv["sections"])
        words = inv["totals"]["words"]
        books.append({
            "book": b.key,
            "target_language": target_language,
            "files": inv["totals"]["files"],
            "sections": n,
            "words": words,
            "translated": translated,
            "stale": stale,
            "untranslated": n - translated,
            "coverage_percent": round(100.0 * translated / n, 2) if n else 0.0,
            "words_coverage_percent": round(100.0 * words_done / words, 2) if words else 0.0,
            "orphan_files": len(inv["orphan_files"]),
            "tiny_files": inv["totals"]["tiny_files"],
        })
    orphan_tm = sorted(i for i in by_id if i not in used)
    return {
        "target_language": target_language,
        "source_rev": rev or "WORKTREE",
        "books": books,
        "totals": {
            "sections": sum(b["sections"] for b in books),
            "words": sum(b["words"] for b in books),
            "translated": sum(b["translated"] for b in books),
            "stale": sum(b["stale"] for b in books),
        },
        "orphan_tm_entries": orphan_tm,
        "excluded": [{"book": f.key, "reason": "synthetic test fixture - never counted as translation"} for f in fixture_books],
    }
