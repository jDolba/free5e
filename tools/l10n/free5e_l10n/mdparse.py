"""Lightweight, dependency-free analysis of the Free5e Markdown dialect.

This is *not* a full CommonMark parser. It understands exactly the subset that the
upstream conversion pipeline (kramdoc + sed post-processing, see
``.github/convert-files/conversion-scripts/markdown-to-asciidoc.sh``) relies on:

* ATX headings with optional ``{#explicit_id}`` (Markdown Extra) and inline
  ``<a id="..."></a>`` anchors,
* the kramdoc ``--auto-ids`` algorithm (prefix = Markdown file name + ``_``,
  separator ``_``) used to derive anchors,
* local links (file includes / cross references), images, GFM tables, code fences,
  HTML comments, ``[_metadata_:key]:- "value"`` lines, sidebars and page breaks.

Limits are documented in ``localization/LOCALIZATION.md``.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import PurePosixPath

FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
EXPLICIT_ID_RE = re.compile(r"\s*\{#([^}\s]+)\}\s*$")
INLINE_ANCHOR_RE = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"\s*>\s*</a>", re.I)
# [text](target "title") but not ![alt](...)
LINK_RE = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)>]*?)>?(?:\s+\"[^\"]*\")?\s*\)")
METADATA_RE = re.compile(r"^\[_metadata_:((?:\d+:)?[A-Za-z0-9_.]+)\]:- \"(.*)\"\s*$")
REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(\S+)")
HTML_COMMENT_OPEN = "<!--"
HTML_COMMENT_CLOSE = "-->"
SIDEBAR_MARKER_RE = re.compile(r"^<!--\s*style:sidebar\s*-->\s*$")
SIDEBAR_TITLE_RE = re.compile(r"^>\s*\*\*.+\*\*\s\\\s*$")
CODESPAN_RE = re.compile(r"(`+)(.+?)\1", re.S)
URL_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
ATTR_REF_RE = re.compile(r"\{([a-z][a-z0-9_-]*)\}")
BOLD_LABEL_RE = re.compile(r"^\s*(?:>\s*)?\*\*([^*]+?):\*\*")

# kramdown-asciidoc 2.1.1 converter.rb: InvalidIdCharsRx
_ENTITY_RE = re.compile(r"&(?:[a-z][a-z]+\d{0,2}|#\d\d\d{0,4}|#x[\da-f][\da-f][\da-f]{0,3});")
_INVALID_ID_CHARS_RE = re.compile(r"[^ \w\-.]+")
ADMONITION_LABELS = ("Note", "Tip", "Caution", "Warning", "Important", "Attention", "Hint")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_for_hash(text: str) -> str:
    """Whitespace-insensitive normalisation used for section source hashes."""
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n"))
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines) + "\n"


def split_front_matter(text: str) -> tuple[dict[str, str], int]:
    """Return (simple key/value front matter, number of lines it occupies)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, 0
    meta: dict[str, str] = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return meta, i + 1
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", lines[i])
        if m:
            meta[m.group(1)] = m.group(2).strip()
    return meta, 0  # unterminated: treat as no front matter (validator reports)


def markdown_inline_to_raw_text(text: str) -> str:
    """Approximate kramdown's ``extract_raw_text`` for a heading's inline content."""
    t = INLINE_ANCHOR_RE.sub("", text)
    t = re.sub(r"<[^>]+>", "", t)  # other html elements contribute no text
    t = CODESPAN_RE.sub("", t)  # codespan nodes are not :text nodes
    t = IMAGE_RE.sub("", t)
    t = LINK_RE.sub(lambda m: m.group(1), t)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>])", r"\1", t)  # backslash escapes
    t = re.sub(r"(\*\*|__)(.+?)\1", r"\2", t)
    t = re.sub(r"(?<![\w*])([*_])(?!\s)(.+?)(?<!\s)\1(?![\w*])", r"\2", t)
    # kramdown turns straight quotes into :smart_quote elements (no text)
    t = t.replace("'", "").replace('"', "")
    return t


def kramdoc_auto_id(raw_text: str, prefix: str, sep: str = "_") -> str:
    """Re-implementation of kramdown-asciidoc ``generate_id`` (2.1.1)."""
    s = raw_text.lower()
    s = _ENTITY_RE.sub("", s)
    s = _INVALID_ID_CHARS_RE.sub("", s)
    ident = prefix + s
    # Ruby String#tr_s(" _.-", "_"): translate and squeeze runs
    ident = re.sub(r"[ _.\-]+", sep, ident)
    if ident.endswith(sep):
        ident = ident[:-1]
    return ident


@dataclass
class Heading:
    level: int
    text: str
    line: int  # 1-based
    explicit_id: str | None
    auto_id: str
    inline_anchors: list[str] = field(default_factory=list)

    @property
    def anchor(self) -> str:
        # kramdoc: explicit {#id} wins, then an inline <a id="..."></a> in the heading, then auto-id
        return self.explicit_id or (self.inline_anchors[0] if self.inline_anchors else None) or self.auto_id


@dataclass
class Link:
    text: str
    target: str
    line: int

    @property
    def is_external(self) -> bool:
        return bool(URL_SCHEME_RE.match(self.target))

    @property
    def path(self) -> str:
        return self.target.split("#", 1)[0]

    @property
    def fragment(self) -> str | None:
        return self.target.split("#", 1)[1] if "#" in self.target else None


@dataclass
class Table:
    line: int
    header_cells: int
    rows: list[int]  # cell count per body row
    delimiter_ok: bool


@dataclass
class MdDoc:
    path: str
    text: str
    front_matter: dict[str, str]
    headings: list[Heading]
    links: list[Link]
    images: list[Link]
    tables: list[Table]
    metadata: dict[str, str]
    metadata_bad_lines: list[int]
    unclosed_fence_line: int | None
    unclosed_comment_line: int | None
    prose_lines: list[tuple[int, str]]  # lines outside fences & comments
    code_block_lines: list[tuple[int, str]]
    sidebar_errors: list[int]
    page_breaks: int
    notitle_markers: int
    sidebar_markers: int


def _split_cells(row: str) -> list[str]:
    s = CODESPAN_RE.sub(lambda m: "x" * len(m.group(0)), row.strip())
    s = s.replace("\\|", "xx")
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return s.split("|")


def parse(text: str, path: str = "<memory>") -> MdDoc:
    text = text.replace("\r\n", "\n")
    fm, fm_lines = split_front_matter(text)
    lines = text.split("\n")
    stem = PurePosixPath(path).stem
    prefix = f"{stem}_"
    headings: list[Heading] = []
    links: list[Link] = []
    images: list[Link] = []
    tables: list[Table] = []
    metadata: dict[str, str] = {}
    metadata_bad: list[int] = []
    prose: list[tuple[int, str]] = []
    code_lines: list[tuple[int, str]] = []
    sidebar_errors: list[int] = []
    seen_ids: dict[str, int] = {}
    in_fence: str | None = None
    fence_start = None
    in_comment = False
    comment_start = None
    page_breaks = notitle = sidebar_markers = 0
    pending_sidebar: int | None = None
    i = fm_lines
    table_buf: list[tuple[int, str]] = []

    def flush_table() -> None:
        nonlocal table_buf
        if len(table_buf) >= 2:
            header = _split_cells(table_buf[0][1])
            delim = _split_cells(table_buf[1][1])
            delim_ok = all(re.fullmatch(r"\s*:?-{1,}:?\s*", c) for c in delim) and len(delim) == len(header)
            if delim_ok or all(re.fullmatch(r"\s*:?-{1,}:?\s*", c) for c in delim):
                body = [len(_split_cells(r)) for _, r in table_buf[2:]]
                tables.append(Table(table_buf[0][0], len(header), body, delim_ok))
        table_buf = []

    while i < len(lines):
        raw = lines[i]
        lineno = i + 1
        i += 1
        if in_fence:
            code_lines.append((lineno, raw))
            m = FENCE_RE.match(raw)
            if m and m.group(1)[0] == in_fence[0] and len(m.group(1)) >= len(in_fence) and raw.strip() == m.group(1):
                in_fence = None
            continue
        m = FENCE_RE.match(raw)
        if m and not in_comment:
            flush_table()
            in_fence = m.group(1)
            fence_start = lineno
            code_lines.append((lineno, raw))
            continue
        # HTML comments (may span lines)
        line = raw
        if in_comment:
            if HTML_COMMENT_CLOSE in line:
                in_comment = False
                line = line.split(HTML_COMMENT_CLOSE, 1)[1]
            else:
                continue
        if SIDEBAR_MARKER_RE.match(line.strip()):
            sidebar_markers += 1
            pending_sidebar = lineno
        if re.match(r"^<!--\s*notitle\s*-->\s*$", line.strip()):
            notitle += 1
        # strip complete comments, detect unterminated ones
        while HTML_COMMENT_OPEN in line:
            before, after = line.split(HTML_COMMENT_OPEN, 1)
            if HTML_COMMENT_CLOSE in after:
                line = before + after.split(HTML_COMMENT_CLOSE, 1)[1]
            else:
                line = before
                in_comment = True
                comment_start = lineno
                break
        if pending_sidebar is not None and pending_sidebar != lineno:
            if line.strip() == "":
                pass
            else:
                if not SIDEBAR_TITLE_RE.match(line.rstrip()):
                    sidebar_errors.append(pending_sidebar)
                pending_sidebar = None
        if line.strip() == "<<<":
            page_breaks += 1
        mm = METADATA_RE.match(line)
        if line.startswith("[_metadata_:"):
            if mm:
                metadata[mm.group(1)] = mm.group(2)
            else:
                metadata_bad.append(lineno)
            continue
        if line.lstrip().startswith("|"):
            table_buf.append((lineno, line))
        else:
            flush_table()
        hm = HEADING_RE.match(line)
        if hm:
            level = len(hm.group(1))
            htext = hm.group(2)
            htext = re.sub(r"\s+#+\s*$", "", htext)
            explicit = None
            em = EXPLICIT_ID_RE.search(htext)
            if em:
                explicit = em.group(1)
                htext = htext[: em.start()]
            anchors = INLINE_ANCHOR_RE.findall(htext)
            raw_text = markdown_inline_to_raw_text(htext)
            auto = kramdoc_auto_id(raw_text, prefix)
            if explicit or anchors:
                pass  # kramdoc does not generate (or record) an auto-id for these headings
            elif auto in seen_ids:
                seen_ids[auto] += 1
                auto = f"{auto}_{seen_ids[auto]}"
            else:
                seen_ids[auto] = 1
            headings.append(Heading(level, htext.strip(), lineno, explicit, auto, anchors))
        for lm in LINK_RE.finditer(line):
            links.append(Link(lm.group(1), lm.group(2), lineno))
        for im in IMAGE_RE.finditer(line):
            images.append(Link(im.group(1), im.group(2).strip(), lineno))
        prose.append((lineno, line))
    flush_table()
    if pending_sidebar is not None:
        sidebar_errors.append(pending_sidebar)
    return MdDoc(
        path=path,
        text=text,
        front_matter=fm,
        headings=headings,
        links=links,
        images=images,
        tables=tables,
        metadata=metadata,
        metadata_bad_lines=metadata_bad,
        unclosed_fence_line=fence_start if in_fence else None,
        unclosed_comment_line=comment_start if in_comment else None,
        prose_lines=prose,
        code_block_lines=code_lines,
        sidebar_errors=sidebar_errors,
        page_breaks=page_breaks,
        notitle_markers=notitle,
        sidebar_markers=sidebar_markers,
    )


def paragraphs(doc: MdDoc) -> list[tuple[int, str]]:
    """Group prose lines into paragraphs (start line, joined text)."""
    out: list[tuple[int, str]] = []
    buf: list[str] = []
    start = 0
    last = -10
    for ln, text in doc.prose_lines:
        if text.strip() == "" or ln != last + 1:
            if buf:
                out.append((start, "\n".join(buf)))
            buf = []
        if text.strip():
            if not buf:
                start = ln
            buf.append(text)
        last = ln
    if buf:
        out.append((start, "\n".join(buf)))
    return out


# ---------------------------------------------------------------- numbers & dice

DICE_LETTERS_DEFAULT = "d"
_DICE_TMPL = r"(?<![\w])(\d*)\s?[{letters}](\d+|%)(?:\s*([+\-−–])\s*(\d+))?(?![\w])"


def dice_regex(letters: str = DICE_LETTERS_DEFAULT) -> re.Pattern[str]:
    return re.compile(_DICE_TMPL.format(letters=re.escape(letters)))


def extract_dice(text: str, letters: str = DICE_LETTERS_DEFAULT) -> list[str]:
    out = []
    for m in dice_regex(letters).finditer(text):
        count, sides, sign, mod = m.groups()
        norm = f"{count or '1'}d{sides}"
        if sign:
            norm += ("-" if sign in "-−–" else "+") + mod
        out.append(norm)
    return sorted(out)


_EN_NUM_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![\w])")
_CS_NUM_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:[   ]\d{3})+|\d+)(?:,(\d+))?(?![\w])")


def _strip_noise(text: str, letters: str) -> str:
    t = LINK_RE.sub(lambda m: m.group(1), text)  # link targets are compared separately
    t = re.sub(r"https?://\S+", " ", t)
    t = dice_regex(letters).sub(" ", t)
    return t


def extract_numbers(text: str, style: str = "en", dice_letters: str = DICE_LETTERS_DEFAULT) -> list[str]:
    """Return normalised numbers (thousand separators removed, '.' decimal)."""
    t = _strip_noise(text, dice_letters)
    rx = _EN_NUM_RE if style == "en" else _CS_NUM_RE
    out = []
    for m in rx.finditer(t):
        whole = re.sub(r"[ ,  ]", "", m.group(1))
        out.append(whole + (f".{m.group(2)}" if m.group(2) else ""))
    return sorted(out)


def prose_text(doc: MdDoc) -> str:
    return "\n".join(t for _, t in doc.prose_lines)
