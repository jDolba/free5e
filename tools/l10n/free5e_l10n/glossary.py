"""Layered EN->CS glossary, following the upstream de-DE convention.

- shared:   ``<lang>/glossary.csv``          (one vocabulary for all books)
- per book: ``<book_directory>/glossary.csv`` (optional overrides, e.g. a story book
  or scenario that needs a different rendering of a term)

Columns: ``Term,Usage & Notes,<lang>,Status`` (de-DE uses the first three; Status is
added for review: proposed | approved | rejected | deprecated).
"""

from __future__ import annotations

import csv
from pathlib import Path

STATUSES = ("proposed", "approved", "rejected", "deprecated")


class GlossaryError(ValueError):
    pass


def _read(path: Path, lang: str, rel: str) -> dict[str, dict]:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    want = ["Term", "Usage & Notes", lang, "Status"]
    if not rows or rows[0] != want:
        raise GlossaryError(f"{rel}: header must be {','.join(want)}")
    out = {}
    for n, row in enumerate(rows[1:], 2):
        if not any(row):
            continue
        if len(row) != 4:
            raise GlossaryError(f"{rel}:{n}: expected 4 columns, got {len(row)}")
        term, notes, cs, status = (c.strip() for c in row)
        if status not in STATUSES:
            raise GlossaryError(f"{rel}:{n}: status {status!r} not in {STATUSES}")
        out[term] = {"term": term, "notes": notes, "cs": cs, "status": status, "source": rel}
    return out


def load(root: Path, lang: str, book_directory: str | None = None) -> dict[str, dict]:
    root = Path(root)
    terms = _read(root / lang / "glossary.csv", lang, f"{lang}/glossary.csv")
    if book_directory:
        rel = f"{book_directory}/glossary.csv"
        terms.update(_read(root / rel, lang, rel))
    return terms
