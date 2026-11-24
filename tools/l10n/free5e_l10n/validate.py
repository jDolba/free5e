"""Validation of Free5e Markdown sources and (future) EN->CS translation pairs.

What is checked is syntax/structure/consistency only. A passing validation does
NOT mean the rules text is correct; see localization/LOCALIZATION.md ("Limity").
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from . import mdparse


@dataclass
class Issue:
    code: str
    severity: str  # error | warning | info
    path: str
    line: int
    message: str

    def to_dict(self) -> dict:
        return asdict(self)

    def __str__(self) -> str:
        return f"{self.severity.upper():7} {self.code:14} {self.path}:{self.line}: {self.message}"


CS_ADMONITION_WORDS = ("Poznámka", "Tip", "Důležité", "Upozornění", "Varování", "Pozor", "Rada", "Nápověda")
_CS_ADMON_RE = re.compile(r"^>\s*\*\*(" + "|".join(CS_ADMONITION_WORDS) + r"):?\*\*:?")


_CS_IMPERIAL_RE = re.compile(r"\d[\d \u00a0,]*[ \u00a0-]?(stop[aěuy]?|stopách|stopami|lib(er|ra|ry|rou)|mil[eíi]?|míl[eíi]?|palc[eůi]?|palec|galon\w*)(?!\w)", re.I)


def check_text(text: str, path: str, language: str = "") -> list[Issue]:
    """Single-file syntax checks (no filesystem access)."""
    doc = mdparse.parse(text, path)
    issues: list[Issue] = []
    if language.startswith("cs"):
        for ln, line in doc.prose_lines:
            if _CS_IMPERIAL_RE.search(line):
                issues.append(Issue("CS-UNITS", "warning", path, ln, "imperial unit in Czech text; use metric (D-05: 5 ft = 1,5 m, 1 mile = 1,5 km, 1 lb = 0,5 kg)"))
            if mdparse.extract_dice(line, "d"):
                issues.append(Issue("CS-DICE", "error", path, ln, "Czech text writes dice with 'k' (2k6, k20) - decision D-04"))
            if "\u2013" in mdparse.CODESPAN_RE.sub("", line):
                issues.append(Issue("CS-DASH", "warning", path, ln, "en dash U+2013 is converted to '--' by kramdoc and rendered as an EM dash; write &#8211; for Czech typography"))
            if "\u201c" in line or "\u2018" in line:
                issues.append(Issue("CS-QUOTES", "error", path, ln, "Czech closing quote U+201C/U+2018 is turned into broken AsciiDoc quote markup by kramdoc; write &#8220; / &#8216; instead"))
            m = _CS_ADMON_RE.match(line)
            if m and m.group(1) != "Tip":
                issues.append(Issue("CS-ADMONITION", "error", path, ln, f"'{m.group(1)}' is not recognised by kramdoc; keep the English marker (e.g. '> **Note:**') and localise the caption in attributes.adoc"))
    if doc.unclosed_fence_line:
        issues.append(Issue("MD-FENCE", "error", path, doc.unclosed_fence_line, "code fence opened here is never closed"))
    if doc.unclosed_comment_line:
        issues.append(Issue("MD-COMMENT", "error", path, doc.unclosed_comment_line, "HTML comment '<!--' is never closed with '-->'"))
    for ln in doc.metadata_bad_lines:
        issues.append(Issue("MD-METADATA", "error", path, ln, 'metadata line must match [_metadata_:key]:- "value"'))
    for ln in doc.sidebar_errors:
        issues.append(Issue("MD-SIDEBAR", "error", path, ln, "'<!-- style:sidebar -->' must be followed by a blockquote whose first line is '> **Title** \\' (format-sidebars.py would abort)"))
    for start, para in mdparse.paragraphs(doc):
        if "`" in mdparse.CODESPAN_RE.sub("", para):
            issues.append(Issue("MD-BACKTICK", "error", path, start, "unbalanced inline code backtick(s) in paragraph"))
    for t in doc.tables:
        if not t.delimiter_ok:
            issues.append(Issue("MD-TABLE", "error", path, t.line + 1, f"delimiter row does not match header ({t.header_cells} columns)"))
        for idx, n in enumerate(t.rows):
            if n != t.header_cells:
                issues.append(Issue("MD-TABLE", "error", path, t.line + 2 + idx, f"row has {n} cells, header has {t.header_cells}"))
    return issues


# ---------------------------------------------------------------- book level
from pathlib import Path  # noqa: E402
from urllib.parse import unquote  # noqa: E402


def book_markdown_files(book_dir: Path) -> list[Path]:
    return sorted(p for p in book_dir.rglob("*.md") if "themes" not in p.relative_to(book_dir).parts)


def book_anchors(docs) -> set[str]:
    out: set[str] = set()
    for doc in docs:
        for h in doc.headings:
            out.add(h.anchor)
            out.update(h.inline_anchors)
        out.update(mdparse.INLINE_ANCHOR_RE.findall(doc.text))
    return out


def _direct_md(d: Path) -> list[Path]:
    return sorted(x for x in d.iterdir() if x.is_file() and x.suffix == ".md")


def check_structure(book_dir: Path, main_file: str, language: str = "") -> list[Issue]:
    """Rules from TRANSLATION_GUIDE.md "Book file structure"."""
    issues: list[Issue] = []
    main = book_dir / f"{main_file}.md"
    if not main.is_file():
        issues.append(Issue("STR-MAIN", "error", str(book_dir), 0, f"main file {main_file}.md missing (exactly one main Markdown file expected)"))
    elif language:
        fm, _ = mdparse.split_front_matter(main.read_text(encoding="utf-8"))
        want = language.split("-")[0]
        if fm.get("lang") != want:
            issues.append(Issue("STR-LANG", "error", str(main), 1, f"front matter 'lang: {fm.get('lang')}' does not match language directory {language} (expected '{want}')"))
    for d in sorted(x for x in book_dir.iterdir() if x.is_dir()):
        if d.name.startswith("01_") and len(_direct_md(d)) != 1:
            issues.append(Issue("STR-PREFACE", "error", str(d), 0, f"01_ directory must contain exactly one Markdown file directly (found {len(_direct_md(d))})"))
        if d.name.startswith("A_"):
            if len(_direct_md(d)) != 1:
                issues.append(Issue("STR-APPENDIX", "error", str(d), 0, f"A_ directory must contain exactly one Markdown file directly (found {len(_direct_md(d))})"))
            for sub in sorted(x for x in d.iterdir() if x.is_dir()):
                if len(_direct_md(sub)) != 1:
                    issues.append(Issue("STR-APPENDIX", "error", str(sub), 0, f"appendix part must contain exactly one Markdown file directly (found {len(_direct_md(sub))})"))
                for f in _direct_md(sub):
                    hs = mdparse.parse(f.read_text(encoding="utf-8"), str(f)).headings
                    if hs and hs[0].level == 1:
                        issues.append(Issue("STR-APPENDIX-LEVEL", "error", str(f), hs[0].line,
                                            "appendix part must start with a level-2 heading ('## ...'); '# ...' becomes an empty [appendix] part and asciidoctor reports 'invalid part'"))
    return issues


def check_book(book_dir: Path, main_file: str, language: str) -> list[Issue]:
    """Validate one book directory (syntax per file + cross-file references)."""
    book_dir = Path(book_dir)
    issues: list[Issue] = []
    docs: dict[Path, mdparse.MdDoc] = {}
    for p in book_markdown_files(book_dir):
        text = p.read_text(encoding="utf-8")
        docs[p] = mdparse.parse(text, str(p))
        issues.extend(check_text(text, str(p), language))
    issues.extend(check_structure(book_dir, main_file, language))
    anchors = book_anchors(docs.values())
    titles = {mdparse.markdown_inline_to_raw_text(h.text).strip() for d in docs.values() for h in d.headings}
    for p, doc in docs.items():
        line_text = dict(doc.prose_lines)
        for link in doc.links:
            if link.is_external:
                continue
            if link.path.endswith(".md"):
                stripped = line_text.get(link.line, "").replace("**", "").lstrip()
                is_include = stripped.startswith("[") and link.fragment is None and stripped.startswith(f"[{link.text.replace('**', '')}]({link.target})")
                if not is_include:
                    issues.append(Issue("LNK-CROSSFILE", "error", str(p), link.line,
                                        f"link to a .md file that is not an include line ({link.target}); it stays a broken file link in PDF/EPUB - use the bare anchor '#...'"))
            if link.fragment is not None and unquote(link.fragment) not in anchors:
                frag = unquote(link.fragment)
                if frag in titles:
                    issues.append(Issue("LNK-ANCHOR-TITLE", "warning", str(p), link.line,
                                        f"#{frag} is not an id; Asciidoctor resolves it by section title (fragile) - prefer the real id"))
                else:
                    issues.append(Issue("LNK-ANCHOR", "error", str(p), link.line, f"anchor not found in book: #{link.fragment}"))
            if not link.path:
                continue
            target = (p.parent / unquote(link.path)).resolve()
            if not target.exists():
                issues.append(Issue("LNK-FILE", "error", str(p), link.line, f"link target does not exist: {link.path}"))
        for img in doc.images:
            if img.is_external:
                issues.append(Issue("IMG-REMOTE", "info", str(p), img.line, f"remote image is downloaded at build time (network dependency, rights unverified): {img.target}"))
                continue
            if not (p.parent / unquote(img.path)).resolve().exists():
                issues.append(Issue("IMG-FILE", "error", str(p), img.line, f"image file does not exist: {img.path}"))
    return issues
