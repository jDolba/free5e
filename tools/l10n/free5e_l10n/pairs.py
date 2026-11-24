"""Consistency checks between an English source file and its Czech counterpart.

These checks catch mechanical damage (changed numbers/dice, lost links, broken
tables, lost IDs). They cannot judge whether a rule was translated correctly.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from . import mdparse
from .validate import Issue


@dataclass
class Policy:
    """Per-language conventions; values are proposals until approved (see DECISIONS.md)."""

    target_number_style: str = "cs"  # decimal comma, (nb)space thousands separator
    target_dice_letters: str = "k"  # D-04 (owner decision 2026-11-24): Czech dice are written 2k6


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
        sn = mdparse.extract_numbers(src.metadata[key], "en")
        tn = mdparse.extract_numbers(tgt.metadata[key], "en") or mdparse.extract_numbers(tgt.metadata[key], "cs")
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
