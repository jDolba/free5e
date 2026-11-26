"""Consistency checks between an English source file and its Czech counterpart.

These checks catch mechanical damage (changed numbers/dice, lost links, broken
tables, lost IDs). They cannot judge whether a rule was translated correctly.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from . import mdparse
from .validate import Issue


@dataclass
class Policy:
    """Per-language conventions; values are proposals until approved (see DECISIONS.md)."""

    target_number_style: str = "cs"  # decimal comma, (nb)space thousands separator
    target_dice_letters: str = "k"  # D-04 (owner decision 2026-11-24): Czech dice are written 2k6
    # D-05 (owner decision 2026-11-24): metric units, game convention (5 ft = 1,5 m ...)
    unit_conversion: dict = field(default_factory=lambda: {
        "ft": (0.3, "m"), "mile": (1.5, "km"), "lb": (0.5, "kg"), "inch": (2.5, "cm"), "gallon": (4.0, "l")})


EN_QTY_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?[ \u00a0-](feet|foot|ft\.?|miles?|pounds?|lbs?\.?|inch(?:es)?|gallons?)(?![\w])", re.I)
CS_QTY_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:,(\d+))?[ \u00a0-]?(km|kilometr\w*|kg|kilogram\w*|cm|centimetr\w*|m|metr\w*|l|litr\w*)(?![\w])", re.I)
EN_UNIT = {"feet": "ft", "foot": "ft", "ft": "ft", "ft.": "ft", "mile": "mile", "miles": "mile", "pound": "lb", "pounds": "lb",
           "lb": "lb", "lb.": "lb", "lbs": "lb", "lbs.": "lb", "inch": "inch", "inches": "inch", "gallon": "gallon", "gallons": "gallon"}


def _cs_unit(u: str) -> str:
    u = u.lower()
    for prefix, unit in (("kilometr", "km"), ("kilogram", "kg"), ("centimetr", "cm"), ("metr", "m"), ("litr", "l")):
        if u.startswith(prefix):
            return unit
    return u


def _num(whole: str, frac: str | None) -> float:
    return float(re.sub(r"[ ,\u00a0\u202f]", "", whole) + ("." + frac if frac else ""))


def _fmt(v: float, unit: str) -> str:
    return f"{round(v, 2):g} {unit}"


def en_quantities(text: str, conv: dict) -> list[str]:
    out = []
    for m in EN_QTY_RE.finditer(text):
        factor, unit = conv[EN_UNIT[m.group(3).lower()]]
        out.append(_fmt(_num(m.group(1), m.group(2)) * factor, unit))
    return sorted(out)


def cs_quantities(text: str) -> list[str]:
    return sorted(_fmt(_num(m.group(1), m.group(2)), _cs_unit(m.group(3))) for m in CS_QTY_RE.finditer(text))


# exact physical factors, used to recognise real-world sizes ("5 feet tall" -> 152 cm)
PHYSICAL = {"ft": (0.3048, "m"), "mile": (1.609344, "km"), "lb": (0.45359237, "kg"), "inch": (2.54, "cm"), "gallon": (3.785411784, "l")}
BASE = {"m": ("len", 1.0), "km": ("len", 1000.0), "cm": ("len", 0.01), "kg": ("mass", 1.0), "l": ("vol", 1.0)}
APPROX_RE = re.compile(r"<!--\s*l10n:approx\s+(.*?)-->", re.S)
PHYSICAL_TOLERANCE = 0.05


def _en_qty(m: re.Match, conv: dict) -> dict:
    key = EN_UNIT[m.group(3).lower()]
    v = _num(m.group(1), m.group(2))
    gf, gu = conv[key]
    pf, pu = PHYSICAL[key]
    dim, gb = BASE[gu]
    return {"text": m.group(0), "norm": f"{v:g} {key}", "dim": dim, "game": v * gf * gb, "phys": v * pf * BASE[pu][1]}


def _cs_qty(m: re.Match) -> dict:
    unit = _cs_unit(m.group(3))
    dim, f = BASE[unit]
    return {"text": m.group(0), "dim": dim, "value": _num(m.group(1), m.group(2)) * f}


def match_quantities(en: list[dict], cs: list[dict]) -> tuple[list[dict], list[dict], list[tuple]]:
    """Game convention first (exact), then physical conversion (within 5 %)."""
    cs = list(cs)
    unmatched, physical = [], []
    for q in en:
        hit = next((c for c in cs if c["dim"] == q["dim"] and abs(c["value"] - q["game"]) <= 1e-6 * max(1.0, q["game"])), None)
        if hit is None:
            hit = next((c for c in cs if c["dim"] == q["dim"] and q["phys"] and abs(c["value"] - q["phys"]) / q["phys"] <= PHYSICAL_TOLERANCE), None)
            if hit is not None:
                physical.append((q["text"], hit["text"]))
        if hit is None:
            unmatched.append(q)
        else:
            cs.remove(hit)
    return unmatched, cs, physical


def _diff(a: list[str], b: list[str]) -> str:
    ca, cb = Counter(a), Counter(b)
    missing = sorted((ca - cb).elements())
    extra = sorted((cb - ca).elements())
    return f"missing={missing} extra={extra}"


def compare(src_text: str, tgt_text: str, src_path: str, tgt_path: str, policy: Policy | None = None) -> list[Issue]:
    policy = policy or Policy()
    src = mdparse.parse(src_text, src_path)
    tgt = mdparse.parse(tgt_text, tgt_path)
    issues: list[Issue] = []

    def err(code: str, msg: str, line: int = 0, severity: str = "error") -> None:
        issues.append(Issue(code, severity, tgt_path, line, msg))

    s_levels = [h.level for h in src.headings]
    t_levels = [h.level for h in tgt.headings]
    if s_levels != t_levels:
        err("PAIR-HEADINGS", f"heading levels differ: source {s_levels} target {t_levels}")
    else:
        for sh, th in zip(src.headings, tgt.headings):
            if th.explicit_id != sh.anchor:
                err("PAIR-ID", f"heading must carry the source anchor as explicit id {{#{sh.anchor}}} (found {th.explicit_id!r})", th.line)

    s_all = mdparse.prose_text(src)
    t_all = mdparse.prose_text(tgt)
    # --- quantities (D-05): game convention, physical conversion, or marked approximation
    en_q = [_en_qty(m, policy.unit_conversion) for m in EN_QTY_RE.finditer(s_all)]
    raw_lines = tgt.text.split("\n")
    cs_q = []
    for start, para in mdparse.paragraphs(tgt):
        n = para.count("\n") + 1
        raw = "\n".join(raw_lines[start - 1: start - 1 + n])
        markers = [item.strip() for mk in APPROX_RE.findall(raw) for item in mk.split(";") if item.strip()]
        if markers:
            for item in markers:
                mm = EN_QTY_RE.search(item)
                norm = f"{_num(mm.group(1), mm.group(2)):g} {EN_UNIT[mm.group(3).lower()]}" if mm else None
                hit = next((q for q in en_q if q["norm"] == norm), None)
                if hit is None:
                    err("PAIR-UNITS", f"l10n:approx marker names {item!r}, which is not a quantity of the source", start)
                else:
                    en_q.remove(hit)
            continue  # quantities in a marked paragraph are free-form
        cs_q.extend(_cs_qty(m) for m in CS_QTY_RE.finditer(para))
    unmatched, extra, physical = match_quantities(en_q, cs_q)
    if unmatched or extra:
        err("PAIR-UNITS", "quantities differ (D-05: game convention 5 ft = 1,5 m ..., physical conversion, or mark "
            f"'<!-- l10n:approx <source quantity> -->'): missing={[q['text'] for q in unmatched]} extra={[c['text'] for c in extra]}")
    for en_t, cs_t in physical:
        err("PAIR-UNITS-PHYSICAL", f"{en_t!r} rendered as {cs_t!r} using physical conversion (fine for real-world sizes; rules use the game convention)", severity="info")
    # quantities are compared above; remove them before the plain number comparison
    s_all = EN_QTY_RE.sub(" ", s_all)
    t_all = CS_QTY_RE.sub(" ", t_all)
    s_num = mdparse.extract_numbers(s_all, "en", "d")
    t_num = mdparse.extract_numbers(t_all, policy.target_number_style, policy.target_dice_letters)
    if Counter(s_num) != Counter(t_num):
        err("PAIR-NUMBERS", f"numbers differ from source: {_diff(s_num, t_num)}")
    s_dice = mdparse.extract_dice(s_all, "d")
    t_dice = mdparse.extract_dice(t_all, policy.target_dice_letters)
    if Counter(s_dice) != Counter(t_dice):
        err("PAIR-DICE", f"dice expressions differ from source: {_diff(s_dice, t_dice)}")
    s_links = [l.target for l in src.links]
    t_links = [l.target for l in tgt.links]
    if Counter(s_links) != Counter(t_links):
        err("PAIR-LINKS", f"link targets differ (paths/anchors must stay identical): {_diff(s_links, t_links)}")
    s_imgs = [i.target for i in src.images]
    t_imgs = [i.target for i in tgt.images]
    if Counter(s_imgs) != Counter(t_imgs):
        err("PAIR-IMAGES", f"images differ: {_diff(s_imgs, t_imgs)}")
    s_tab = [(t.header_cells, len(t.rows)) for t in src.tables]
    t_tab = [(t.header_cells, len(t.rows)) for t in tgt.tables]
    if s_tab != t_tab:
        err("PAIR-TABLES", f"table shapes (columns, body rows) differ: source {s_tab} target {t_tab}")
    if set(src.metadata) != set(tgt.metadata):
        err("PAIR-METADATA", f"metadata keys differ: {_diff(sorted(src.metadata), sorted(tgt.metadata))}")
    for key in sorted(set(src.metadata) & set(tgt.metadata)):
        sv, tv = src.metadata[key], tgt.metadata[key]
        sq = [_en_qty(m, policy.unit_conversion) for m in EN_QTY_RE.finditer(sv)]
        if sq:  # localized like de-DE: "30 feet" -> "9 m"
            un, ex, _ = match_quantities(sq, [_cs_qty(m) for m in CS_QTY_RE.finditer(tv)])
            if un or ex:
                err("PAIR-METADATA", f"metadata '{key}' quantity not converted per D-05: {sv!r} vs {tv!r}")
            continue
        sn = mdparse.extract_numbers(sv, "en")
        tn = mdparse.extract_numbers(tv, "en") or mdparse.extract_numbers(tv, "cs")
        if sn != tn:
            err("PAIR-METADATA", f"metadata '{key}' numbers differ: {src.metadata[key]!r} vs {tgt.metadata[key]!r}")
    s_mark = (src.page_breaks, src.sidebar_markers, src.notitle_markers)
    t_mark = (tgt.page_breaks, tgt.sidebar_markers, tgt.notitle_markers)
    if s_mark != t_mark:
        err("PAIR-MARKERS", f"(page breaks, sidebars, notitle) differ: source {s_mark} target {t_mark}")
    s_lab = sum(1 for _, ln in src.prose_lines if mdparse.BOLD_LABEL_RE.match(ln))
    t_lab = sum(1 for _, ln in tgt.prose_lines if mdparse.BOLD_LABEL_RE.match(ln))
    if s_lab != t_lab:
        err("PAIR-LABELS", f"number of bold statblock/spell labels ('**X:**') differs: {s_lab} vs {t_lab}", severity="warning")
    return issues
