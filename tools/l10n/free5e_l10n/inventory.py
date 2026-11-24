"""Source inventory: stable section IDs + content hashes for every book.

Section = a heading plus the text up to the next heading of any level (leaf
segmentation). Text before the first heading becomes ``#__preamble``.
Section ID = ``<book_directory>/<relative path>#<anchor>`` where anchor is the
explicit ``{#id}`` or the kramdoc auto-id (same anchors the build produces).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from . import mdparse
from .books import Book


class Reader:
    """Reads Markdown either from the working tree or from a git revision."""

    def __init__(self, root: Path, rev: str | None = None):
        self.root = Path(root)
        self.rev = rev

    def list_md(self, book_dir: str) -> list[str]:
        if self.rev:
            out = subprocess.run(
                ["git", "-C", str(self.root), "ls-tree", "-r", "--name-only", self.rev, "--", book_dir],
                capture_output=True, text=True, check=True,
            ).stdout.splitlines()
            files = [f for f in out if f.endswith(".md")]
        else:
            base = self.root / book_dir
            files = [p.relative_to(self.root).as_posix() for p in base.rglob("*.md")] if base.exists() else []
        return sorted(f for f in files if "/themes/" not in f)

    def read(self, rel: str) -> str:
        if self.rev:
            return subprocess.run(
                ["git", "-C", str(self.root), "show", f"{self.rev}:{rel}"], capture_output=True, check=True
            ).stdout.decode("utf-8")
        return (self.root / rel).read_text(encoding="utf-8")


def _sections_of(rel: str, text: str) -> list[dict]:
    doc = mdparse.parse(text, rel)
    lines = doc.text.split("\n")
    _, fm_lines = mdparse.split_front_matter(doc.text)
    starts = [(h.line, h) for h in doc.headings]
    out = []
    first = starts[0][0] if starts else len(lines) + 1
    pre = "\n".join(lines[fm_lines: first - 1])
    if pre.strip():
        out.append(_mk(rel, "__preamble", 0, "", fm_lines + 1, pre))
    for idx, (ln, h) in enumerate(starts):
        end = starts[idx + 1][0] - 1 if idx + 1 < len(starts) else len(lines)
        body = "\n".join(lines[ln - 1: end])
        out.append(_mk(rel, h.anchor, h.level, h.text, ln, body))
    return out


def _mk(rel: str, anchor: str, level: int, title: str, line: int, body: str) -> dict:
    norm = mdparse.normalize_for_hash(body)
    sub = mdparse.parse(body, rel)
    prose = mdparse.prose_text(sub)
    return {
        "id": f"{rel}#{anchor}",
        "path": rel,
        "anchor": anchor,
        "level": level,
        "title": title,
        "line": line,
        "words": len(prose.split()),
        "sha256": mdparse.sha256_text(norm),
        "body_sha256": mdparse.sha256_text(mdparse.normalize_for_hash(body.split("\n", 1)[1] if level and "\n" in body else ("" if level else body))),
        "dice": len(mdparse.extract_dice(prose)),
        "numbers": len(mdparse.extract_numbers(prose)),
        "tables": len(sub.tables),
        "links": len(sub.links),
        "metadata": bool(sub.metadata),
        "kind": _kind(body, sub),
    }


def _kind(body: str, doc: mdparse.MdDoc) -> str:
    if "spell_name" in doc.metadata or "spell_level" in doc.metadata:
        return "spell"
    if any(k.endswith("item_name") for k in doc.metadata):
        return "item"
    if "**Armor Class" in body and "**Hit Points" in body:
        return "statblock"
    if doc.tables:
        return "table"
    return "prose"


INCLUDE_LINE_RE = __import__("re").compile(r"^\s*\[(?:[^\]]*)\]\((?!https?:)([^)#\s]+\.md)\)")


def reading_order(reader: Reader, book: Book, files: list[str]) -> tuple[list[str], list[str]]:
    """Files in build order (main file, then include links depth-first) + orphans.

    A line that *starts* with a local ``.md`` link becomes ``include::`` in
    markdown-to-asciidoc.sh, so only those links count as includes.
    """
    import posixpath

    known = set(files)
    order: list[str] = []
    seen: set[str] = set()

    def visit(rel: str) -> None:
        if rel in seen or rel not in known:
            return
        seen.add(rel)
        order.append(rel)
        for line in reader.read(rel).split("\n"):
            m = INCLUDE_LINE_RE.match(line.replace("**", ""))
            if m:
                visit(posixpath.normpath(posixpath.join(posixpath.dirname(rel), m.group(1))))

    visit(f"{book.book_directory}/{book.book_main_file}.md")
    orphans = [f for f in files if f not in seen]
    return order, orphans


def inventory_book(root: Path, book: Book, rev: str | None = None) -> dict:
    reader = Reader(root, rev)
    sections: list[dict] = []
    files = reader.list_md(book.book_directory)
    order, orphans = reading_order(reader, book, files)
    for rel in order + orphans:
        for s in _sections_of(rel, reader.read(rel)):
            s["included"] = rel in order
            sections.append(s)
    kinds: dict[str, int] = {}
    for s in sections:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
    return {
        "book": book.key,
        "book_directory": book.book_directory,
        "language": book.language,
        "rev": rev or "WORKTREE",
        "files": len(files),
        "orphan_files": orphans,
        "sections": sections,
        "totals": {
            "files": len(files),
            "sections": len(sections),
            "words": sum(s["words"] for s in sections),
            "tiny_files": sum(1 for f in files if len(reader.read(f).strip()) < 200),
            "kinds": dict(sorted(kinds.items())),
        },
    }


def diff(old: dict, new: dict) -> dict:
    """Classify section changes between two inventories (baseline -> current)."""
    o = {s["id"]: s for s in old["sections"]}
    n = {s["id"]: s for s in new["sections"]}
    removed = [i for i in o if i not in n]
    added = [i for i in n if i not in o]
    renamed = []
    by_body = {}
    for i in removed:
        if o[i]["body_sha256"] and o[i]["anchor"] != "__preamble":
            by_body.setdefault(o[i]["body_sha256"], []).append(i)
    for i in list(added):
        cands = by_body.get(n[i]["body_sha256"])
        if cands:
            old_id = cands.pop(0)
            renamed.append([old_id, i])
            removed.remove(old_id)
            added.remove(i)
    changed = [i for i in n if i in o and o[i]["sha256"] != n[i]["sha256"]]
    unchanged = sum(1 for i in n if i in o and o[i]["sha256"] == n[i]["sha256"])
    return {
        "old_rev": old.get("rev"),
        "new_rev": new.get("rev"),
        "added": added,
        "removed": removed,
        "renamed": renamed,
        "changed": changed,
        "unchanged": unchanged,
    }
