"""Reproducibility check: build the same book twice (separate work dirs and outputs
under build/repro-1 and build/repro-2) and compare output hashes."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def _flat(m: dict) -> dict[str, str]:
    out = {}
    for fmt, files in m.get("outputs", {}).items():
        for rel, meta in files.items():
            out[f"{fmt}/{rel}"] = meta.get("sha256") or ("symlink:" + meta.get("symlink", ""))
    return out


def compare(m1: dict, m2: dict) -> dict:
    a, b = _flat(m1), _flat(m2)
    identical = sorted(k for k in a if k in b and a[k] == b[k])
    different = sorted(k for k in a if k in b and a[k] != b[k])
    only = sorted(set(a) ^ set(b))
    return {"identical": identical, "different": different, "only_in_one": only,
            "reproducible": not different and not only}


def main(a) -> int:
    from . import books, build, repo_root
    from .pathsafety import safe_build_path, safe_output_file

    root = repo_root()
    formats = [f for f in a.formats.split(",") if f]
    selected = [books.find_book(x) for x in a.book] if a.book else [b for b in books.all_books() if not a.language or b.language == a.language]
    outs = [safe_build_path(root, f"{a.out}-{i}") for i in (1, 2)]
    report_path = safe_output_file(root, f"{a.out}-report.json")
    results = []
    rc = 0
    for bk in selected:
        ms = []
        for i, out in enumerate(outs, 1):
            print(f"== repro run {i}: {bk.key} {formats}", file=sys.stderr, flush=True)
            ms.append(build.run_book(bk, formats, out, a.assets, label=f"repro-{i}"))
        r = compare(ms[0], ms[1])
        r.update({"book": bk.key, "manifests": [m["manifest_path"] for m in ms],
                  "build_ok": [m["ok"] for m in ms]})
        results.append(r)
        print(f"{bk.key:36} reproducible={r['reproducible']} identical={len(r['identical'])} "
              f"different={r['different']} only_in_one={r['only_in_one']}", file=sys.stderr)
        rc |= 0 if r["reproducible"] else 1
    report_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {report_path.relative_to(root)}", file=sys.stderr)
    return rc
