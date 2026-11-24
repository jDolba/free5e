"""Guards so that no CLI value can make these tools write to or delete outside
``<repo>/build/`` (e.g. ``--out ../other-project`` or ``--label ../../..``).

Every destructive or output path goes through :func:`safe_build_path` (validate
first) and every deletion through :func:`safe_rmtree` (re-validated right before
deleting).
"""

from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

LABEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class UnsafePath(ValueError):
    pass


def build_root(root: Path) -> Path:
    root = Path(root).resolve()
    b = root / "build"
    if b.is_symlink() or (b.exists() and b.resolve() != b):
        raise UnsafePath(f"{b} is a symlink; refusing to use it as build root")
    return b


def safe_build_path(root: Path, value: str | os.PathLike) -> Path:
    """Resolve value (relative to repo root, or absolute) and require it to be a strict
    descendant of <root>/build with no symlink component leading elsewhere."""
    broot = build_root(root)
    v = Path(value)
    if "\x00" in str(value):
        raise UnsafePath("NUL byte in path")
    p = v if v.is_absolute() else Path(root).resolve() / v
    # lexical check (handles '..') ...
    lex = Path(os.path.normpath(p))
    if lex == broot or broot not in lex.parents:
        raise UnsafePath(f"{value!r} resolves to {lex}, which is not inside {broot}")
    # ... and symlink check: every existing component must stay inside build/
    real = p.resolve()
    if real == broot or broot not in real.parents:
        raise UnsafePath(f"{value!r} escapes {broot} via a symlink (real path {real})")
    cur = broot
    for part in lex.relative_to(broot).parts:
        cur = cur / part
        if cur.is_symlink():
            raise UnsafePath(f"{cur} is a symlink; refusing")
    return lex


def safe_label(label: str) -> str:
    if not isinstance(label, str) or not LABEL_RE.match(label) or label in (".", ".."):
        raise UnsafePath(f"label {label!r} must match {LABEL_RE.pattern}")
    return label


def safe_rmtree(root: Path, target: Path) -> None:
    p = safe_build_path(root, target)
    if p.is_symlink():
        raise UnsafePath(f"{p} is a symlink")
    if p.exists():
        shutil.rmtree(p)


# Generated files outside build/ that the tools may (re)write on explicit request.
ALLOWED_GENERATED_FILES = ("cs-CZ/STATUS.md",)


def safe_output_file(root: Path, value: str | os.PathLike) -> Path:
    """Report/JSON output: anywhere under build/, or one of ALLOWED_GENERATED_FILES."""
    root = Path(root).resolve()
    p = Path(value)
    lex = Path(os.path.normpath(p if p.is_absolute() else root / p))
    for allowed in ALLOWED_GENERATED_FILES:
        if lex == root / allowed and not lex.is_symlink() and lex.parent.resolve() == (root / allowed).parent:
            return lex
    return safe_build_path(root, value)
