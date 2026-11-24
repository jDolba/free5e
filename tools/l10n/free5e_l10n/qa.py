"""Output QA: inspect built PDFs/HTML and render PNGs for human review.

Uses poppler-utils (pdfinfo, pdffonts, pdftotext, pdftoppm) and ImageMagick
(montage) on the host; see localization/SETUP.md.
"""

from __future__ import annotations

import re


def parse_pdffonts(text: str) -> list[dict]:
    fonts = []
    lines = text.splitlines()
    for ln in lines[2:]:
        if not ln.strip():
            continue
        name = ln[:37].strip()
        cols = ln[37:].split()
        # type may contain spaces ("Type 1", "CID TrueType"); emb/sub/uni are the 3 yes/no before object id
        yn = [c for c in cols if c in ("yes", "no")]
        if len(yn) < 3:
            continue
        emb, sub, uni = yn[-3:]
        subset = bool(re.match(r"^[A-Z0-9a-z]{6}\+", name))
        fonts.append({
            "name": name.split("+", 1)[1] if subset else name,
            "subset_tag": name.split("+", 1)[0] if subset else "",
            "embedded": emb == "yes",
            "subset": sub == "yes" or subset,
            "unicode_map": uni == "yes",
        })
    return fonts


def unembedded(fonts: list[dict]) -> list[str]:
    return sorted({f["name"] for f in fonts if not f["embedded"]})


_PAGE_RE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">')
_WORD_RE = re.compile(r'<word xMin="(-?[\d.]+)" yMin="(-?[\d.]+)" xMax="(-?[\d.]+)" yMax="(-?[\d.]+)">(.*?)</word>')


def words_outside_page(bbox_html: str, tolerance: float = 0.5) -> list[dict]:
    """Words whose bounding box leaves the page (text overflow), from `pdftotext -bbox`."""
    out = []
    page = 0
    w = h = 0.0
    for line in bbox_html.splitlines():
        pm = _PAGE_RE.search(line)
        if pm:
            page += 1
            w, h = float(pm.group(1)), float(pm.group(2))
            continue
        wm = _WORD_RE.search(line)
        if wm and page:
            x0, y0, x1, y1 = (float(wm.group(i)) for i in range(1, 5))
            if x0 < -tolerance or y0 < -tolerance or x1 > w + tolerance or y1 > h + tolerance:
                out.append({"page": page, "word": wm.group(5), "box": [x0, y0, x1, y1], "page_size": [w, h]})
    return out


# ---------------------------------------------------------------- HTML
from html.parser import HTMLParser  # noqa: E402
from pathlib import Path  # noqa: E402
from urllib.parse import unquote, urlparse  # noqa: E402


class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.links_css: list[str] = []
        self.scripts: list[str] = []
        self.style = []
        self._in_style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag == "a" and a.get("href") is not None:
            self.hrefs.append(a["href"])
        if tag in ("img", "source", "video", "audio") and a.get("src"):
            self.srcs.append(a["src"])
        if tag == "link" and a.get("href"):
            self.links_css.append(a["href"])
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if tag == "style":
            self._in_style = True

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_style:
            self.style.append(data)


def _is_external(u: str) -> bool:
    return u.startswith("//") or bool(urlparse(u).scheme)


def html_report(path: Path) -> dict:
    path = Path(path)
    c = _Collector()
    c.feed(path.read_text(encoding="utf-8"))
    css = "\n".join(c.style)
    frags = [h[1:] for h in c.hrefs if h.startswith("#") and len(h) > 1]
    broken = sorted({unquote(f) for f in frags if unquote(f) not in c.ids})
    local = [u for u in c.srcs + c.links_css + c.scripts if not _is_external(u) and not u.startswith("data:")]
    local += [h.split("#", 1)[0] for h in c.hrefs if h and not h.startswith("#") and not _is_external(h) and not h.startswith("mailto:")]
    missing = sorted({u for u in local if u and not (path.parent / unquote(u.split("?", 1)[0])).exists()})
    imports = re.findall(r"@import\s+url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", css)
    font_urls = re.findall(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", css)
    font_urls = [u for u in font_urls if u not in imports]
    external_res = sorted({u for u in imports + c.links_css + c.scripts + c.srcs + font_urls if _is_external(u)})
    missing_fonts = sorted({u for u in font_urls if not _is_external(u) and not u.startswith("data:")
                            and not (path.parent / u.split("?", 1)[0]).exists()})
    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "has_toc": "toc" in c.ids,
        "ids": len(c.ids),
        "fragment_links": len(frags),
        "broken_fragments": broken,
        "local_refs": len(local),
        "missing_local_refs": missing,
        "external_resources": external_res,
        "font_urls": len(font_urls),
        "missing_font_files": missing_fonts,
        "external_links": sum(1 for h in c.hrefs if _is_external(h)),
    }


# ---------------------------------------------------------------- driver
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

CZECH_CHARS = "áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ"
# strings that must survive into the fixture PDF text layer
FIXTURE_EXPECT = [
    "Příliš žluťoučký kůň úpěl ďábelské ódy.",
    "PŘÍLIŠ ŽLUŤOUČKÝ KŮŇ ÚPĚL ĎÁBELSKÉ ÓDY.",
    "„české uvozovky“",
    "„české uvozovky“, ‚jednoduché‘",  # entity-encoded closing quotes must render correctly
    "pomlčka – a",  # en dash (entity) must stay an en dash, not become an em dash
    "Obsah",  # toc-title from cs-CZ/attributes.adoc
    "Postranní rámeček",
    "Slizoun testovací",
    "Testovací jiskra",
    "nejneobhospodařovávatelnějšími",
]
# with :icons: font the PDF draws an icon instead of the admonition caption, so the
# localized caption is checked in the HTML (title attribute / label) instead.
FIXTURE_HTML_EXPECT = ["Důležité", "Obsah", "Příloha"]
FIXTURE_PAGE_MARKERS = ["Diakritika", "Tabulka hodů", "Ilustrace", "Slizoun testovací", "Testovací jiskra", "Široká tabulka"]


def missing_expected(text: str, expect: list[str]) -> list[str]:
    """Expected strings not present as whole words (NBSP treated as space)."""
    t = text.replace("\u00a0", " ")
    out = []
    for e in expect:
        if not re.search(r"(?<!\w)" + re.escape(e.replace("\u00a0", " ")) + r"(?!\w)", t):
            out.append(e)
    return out


def _run(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def pdf_structure(pdf: Path) -> dict:
    b = pdf.read_bytes()
    count = lambda k: len(re.findall(re.escape(k), b))  # noqa: E731
    return {
        "uri_links": count(b"/URI"),
        "internal_dests": count(b"/Dest"),
        "outline_items": count(b"/Parent") - 0,
        "has_outlines": b"/Outlines" in b,
        "creation_date": b"/CreationDate" in b,
        "mod_date": b"/ModDate" in b,
        "trailer_id": b"/ID" in b,
        "object_streams": count(b"/ObjStm"),
    }


def pdf_report(pdf: Path, qa_dir: Path, pages: list[int] | None, markers: list[str], expect: list[str]) -> dict:
    qa_dir.mkdir(parents=True, exist_ok=True)
    info = {}
    for ln in _run(["pdfinfo", str(pdf)]).splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            info[k.strip()] = v.strip()
    fonts = parse_pdffonts(_run(["pdffonts", str(pdf)]))
    text = _run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"])
    (qa_dir / f"{pdf.stem}.txt").write_text(text, encoding="utf-8")
    page_texts = text.split("\f")
    bbox = _run(["pdftotext", "-bbox", "-enc", "UTF-8", str(pdf), "-"])
    overflow = words_outside_page(bbox)
    n = int(info.get("Pages", "0") or 0)
    found_pages = {}
    for m in markers:
        for i, t in enumerate(page_texts, 1):
            if m in t and i > 2:  # skip title page and TOC
                found_pages[m] = i
                break
    if not pages:
        pages = sorted({p for p in [1, 2, 3, max(1, n // 2), n] + list(found_pages.values()) if 1 <= p <= n})
    pngs = []
    for p in pages:
        prefix = qa_dir / f"{pdf.stem}-p{p:04d}"
        subprocess.run(["pdftoppm", "-r", "70", "-f", str(p), "-l", str(p), "-png", "-singlefile", str(pdf), str(prefix)], check=True)
        pngs.append(str(prefix) + ".png")
    sheet = qa_dir / f"{pdf.stem}-contact-sheet.png"
    if shutil.which("montage") and pngs:
        subprocess.run(["montage", *pngs, "-tile", "4x", "-geometry", "+6+6", "-background", "#888888",
                        "-title", pdf.name, str(sheet)], check=True)
    missing_expect = missing_expected(text, expect)
    czech_chars_present = sorted({ch for ch in CZECH_CHARS if ch in text})
    return {
        "pdf": str(pdf),
        "bytes": pdf.stat().st_size,
        "pdfinfo": {k: info.get(k) for k in ("Title", "Author", "Creator", "Producer", "Pages", "Page size", "PDF version", "Tagged", "CreationDate", "ModDate")},
        "fonts": fonts,
        "unembedded_fonts": unembedded(fonts),
        "font_families": sorted({f["name"] for f in fonts}),
        "structure": pdf_structure(pdf),
        "replacement_chars": text.count("�"),
        "czech_chars_present": "".join(czech_chars_present),
        "expected_strings_missing": missing_expect,
        "words_outside_page": overflow[:50],
        "words_outside_page_count": len(overflow),
        "marker_pages": found_pages,
        "rendered_pages": pngs,
        "contact_sheet": str(sheet) if sheet.exists() else None,
    }


def main(a) -> int:
    from . import books, repo_root
    from .pathsafety import safe_build_path, safe_rmtree

    root = repo_root()
    qa_base = safe_build_path(root, a.qa_dir)  # validated before any delete/write
    out_base = safe_build_path(root, a.out)
    selected = [books.find_book(x) for x in a.book] if a.book else [b for b in books.all_books() if not a.language or b.language == a.language]
    rc = 0
    for b in selected:
        out = safe_build_path(root, out_base / b.language / b.book_main_file)
        if not out.exists():
            continue
        qa_dir = safe_build_path(root, qa_base / b.language / b.book_main_file)
        safe_rmtree(root, qa_dir)
        qa_dir.mkdir(parents=True)
        rep: dict = {"book": b.key, "fixture": b.fixture}
        pages = [int(x) for x in a.pages.split(",") if x] or None
        for pdf in sorted((out / "pdf").glob("*.pdf")):
            rep["pdf"] = pdf_report(pdf, qa_dir, pages, FIXTURE_PAGE_MARKERS if b.fixture else [],
                                    FIXTURE_EXPECT if b.fixture else [])
        for html in sorted((out / "html").glob("*.html")):
            rep["html"] = html_report(html)
            if b.fixture:
                raw = html.read_text(encoding="utf-8")
                rep["html"]["expected_strings_missing"] = missing_expected(raw, FIXTURE_HTML_EXPECT)
        rpath = qa_dir / "report.json"
        rpath.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        p = rep.get("pdf", {})
        h = rep.get("html", {})
        print(f"{b.key:36} pages={p.get('pdfinfo', {}).get('Pages')} unembedded={p.get('unembedded_fonts')} "
              f"overflow_words={p.get('words_outside_page_count')} missing_expected={p.get('expected_strings_missing')} "
              f"html_broken_fragments={len(h.get('broken_fragments', []))} html_missing_refs={len(h.get('missing_local_refs', []))} "
              f"html_missing_fonts={len(h.get('missing_font_files', []))} report={rpath.relative_to(root)}")
        if p.get("unembedded_fonts") or p.get("expected_strings_missing") or p.get("replacement_chars") or h.get("expected_strings_missing"):
            rc = 1
    return rc


# ---------------------------------------------------------------- auto-id oracle
_ADOC_ID_RE = re.compile(r"^\[(?:[a-z]+)?(?:#([^\].,%]+)[^\]]*|,?id=([^\],]+)[^\]]*)\]\s*$")


def adoc_heading_ids(adoc: str) -> list[str]:
    """IDs that kramdoc attached to section titles in generated AsciiDoc."""
    out = []
    pending = None
    for line in adoc.splitlines():
        m = _ADOC_ID_RE.match(line)
        if m:
            pending = m.group(1) or m.group(2)
            continue
        if line.startswith("[") and line.endswith("]") and pending:
            continue  # other block attribute lines between id and title
        if pending and re.match(r"^=+ \S", line):
            out.append(pending)
        pending = None
    return out


def autoid_oracle(root: Path, book, adoc_dir: Path) -> dict:
    """Compare inventory anchors (our kramdoc emulation) with ids in real kramdoc output."""
    from . import inventory

    inv = inventory.inventory_book(root, book)
    ours: dict[str, list[str]] = {}
    for s in inv["sections"]:
        if s["anchor"] != "__preamble":
            ours.setdefault(s["path"], []).append(s["anchor"])
    mismatches = []
    compared = 0
    for path, anchors in ours.items():
        rel = Path(path).relative_to(book.book_directory).with_suffix(".adoc")
        f = adoc_dir / rel
        if not f.exists():
            mismatches.append({"path": path, "error": "no generated adoc"})
            continue
        real = adoc_heading_ids(f.read_text(encoding="utf-8"))
        compared += len(anchors)
        if real != anchors:
            mismatches.append({"path": path, "ours": anchors, "kramdoc": real})
    return {"book": book.key, "headings_compared": compared, "files": len(ours), "mismatching_files": len(mismatches),
            "mismatches": mismatches[:50]}
