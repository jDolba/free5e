"""Local, reproducible wrapper around the *unchanged* upstream conversion scripts.

Upstream CI (``.github/workflows/convert-files.yml``) runs each conversion as a
separate job inside the Docker action ``.github/convert-files`` (base image
``blalasaadri/free5e-conversion-base``), passing artifacts between jobs. This
module replays the same jobs locally:

1. stage a workspace ``build/work/<lang>/<book>/ws`` that mirrors the repository
   paths the scripts expect (book dir, ``<lang>/attributes.adoc``, ``css/``,
   ``assets/fonts``, the images the book references),
2. run ``markdown-to-asciidoc`` and then every downstream conversion in the pinned
   image, each on a *fresh copy* of the upstream job's output (like CI artifacts),
3. collect outputs to ``build/out/<lang>/<book>/<format>/``, logs to
   ``build/logs/build/<lang>/<book>/`` and a manifest with hashes to
   ``build/manifest/``.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from . import repo_root
from .books import Book
from .pathsafety import safe_build_path, safe_label, safe_rmtree

LOCK_FILE = Path("localization/config/toolchain.lock.json")


def _lock(root: Path | None = None) -> dict:
    root = root or repo_root()
    return json.loads((root / LOCK_FILE).read_text(encoding="utf-8"))


def image_ref(root: Path | None = None) -> str:
    lk = _lock(root)
    return f"{lk['docker_image']}@{lk['docker_image_digest']}"


def action_env(book: Book, conversion: str, generated: str, artifacts: str) -> dict[str, str]:
    """Environment exactly as the GitHub Docker action passes inputs (INPUT_<NAME>)."""
    return {
        "INPUT_LANGUAGE": book.language,
        "INPUT_DATE_FORMAT": book.date_format,
        "INPUT_BOOK_DIRECTORY": book.book_directory,
        "INPUT_BOOK_MAIN_FILE": book.book_main_file,
        "INPUT_FRONT_IMAGE_FILE": book.front_image_file,
        "INPUT_GENERATED_FILES_TARGET_DIRECTORY": generated,
        # action.yml declares artifacts_target_directory, but the scripts read
        # INPUT_ARTIFACTS_TARGET_DIR (so in CI the default "artifacts" is always used).
        "INPUT_ARTIFACTS_TARGET_DIRECTORY": artifacts,
        "INPUT_ARTIFACTS_TARGET_DIR": artifacts,
        "INPUT_CONVERSION": conversion,
    }


PATCH_DIR = Path("localization/patches/convert-files")


def prepare_scripts(root: Path, mode: str, dest: Path) -> tuple[Path, dict]:
    """Return the convert-files directory to mount: the repo's (mode=upstream, default)
    or a copy with localization/patches/convert-files/*.patch applied (mode=patched)."""
    src = root / ".github" / "convert-files"
    if mode == "upstream":
        return src, {"mode": mode, "patches": []}
    if mode != "patched":
        raise ValueError(f"unknown scripts mode {mode}")
    dest = safe_build_path(root, dest)
    safe_rmtree(root, dest)
    shutil.copytree(src, dest)
    applied = []
    for patch in sorted((root / PATCH_DIR).glob("*.patch")):
        subprocess.run(["patch", "-p1", "--forward", "--quiet", "-d", str(dest), "-i", str(patch)], check=True)
        applied.append({"file": patch.relative_to(root).as_posix(), "sha256": sha256_file(patch)})
    return dest, {"mode": mode, "patches": applied}


def docker_cmd(ws: Path, root: Path, env: dict[str, str], network: bool, uid: int | None = None,
               gid: int | None = None, image: str | None = None, scripts: Path | None = None) -> list[str]:
    uid = os.getuid() if uid is None else uid
    gid = os.getgid() if gid is None else gid
    image = image or image_ref(root if (root / LOCK_FILE).exists() else None)
    scripts = scripts or root / ".github" / "convert-files"
    cmd = ["docker", "run", "--rm", "-u", f"{uid}:{gid}"]
    if not network:
        cmd += ["--network", "none"]
    cmd += [
        "-v", f"{ws}:{ws}",
        "-v", f"{root}/.git:{ws}/.git:ro",
        "-v", f"{scripts}/convert.sh:/free5e/convert.sh:ro",
        "-v", f"{scripts}/conversion-scripts:/free5e/conversion-scripts:ro",
        "-w", str(ws),
        "-e", "HOME=/tmp",
    ]
    for k, v in sorted(env.items()):
        cmd += ["-e", f"{k}={v}"]
    cmd += ["--entrypoint", "/free5e/convert.sh", image]
    return cmd


# ---------------------------------------------------------------- staging
import hashlib  # noqa: E402
import re  # noqa: E402

from . import mdparse  # noqa: E402

THEME_IMAGE_RE = re.compile(r"image:([^\[\s'\"]+)\[")


def _asset_rel(ref: str) -> str | None:
    """Map any relative reference (../../../assets/x.png) to a repo-relative assets path."""
    if mdparse.URL_SCHEME_RE.match(ref):
        return None
    ref = ref.split("#", 1)[0].strip()
    idx = ref.find("assets/")
    return ref[idx:] if idx >= 0 else None


def referenced_assets(root: Path, book: Book) -> list[str]:
    refs: set[str] = set()
    bdir = root / book.book_directory
    for p in bdir.rglob("*.md"):
        for img in mdparse.parse(p.read_text(encoding="utf-8"), str(p)).images:
            r = _asset_rel(img.target)
            if r:
                refs.add(r)
    for t in bdir.rglob("themes/*.yml"):
        for m in THEME_IMAGE_RE.finditer(t.read_text(encoding="utf-8")):
            r = _asset_rel(m.group(1))
            if r:
                refs.add(r)
    if book.front_image_file:
        r = _asset_rel(book.front_image_file)
        if r:
            refs.add(r)
    # asciidoc-to-epub.sh rewrites every ".svg" to ".png": stage the PNG sibling too
    refs |= {r[:-4] + ".png" for r in refs if r.endswith(".svg")}
    return sorted(r for r in refs if (root / r).is_file())


def _copy_file(src: Path, dst: Path, hardlink: bool = False) -> None:
    """Copy (default) or hardlink. Hardlinks are only used for the read-only bulk
    image tree in assets_mode=full; real copies elsewhere so that no script writing
    into the workspace can ever modify repository files through a shared inode."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    src = src.resolve()
    if hardlink:
        try:
            os.link(src, dst)
            return
        except OSError:
            pass
    shutil.copy2(src, dst)


def _copy_tree(src: Path, dst: Path, hardlink: bool = False) -> None:
    for p in sorted(src.rglob("*")):
        if p.is_file():
            _copy_file(p, dst / p.relative_to(src), hardlink)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stage_workspace(root: Path, book: Book, ws: Path, assets_mode: str = "referenced") -> dict:
    """Create ws mirroring repo paths used by the conversion scripts. Returns the staging plan."""
    ws = safe_build_path(root, ws)
    safe_rmtree(root, ws)
    ws.mkdir(parents=True)
    _copy_tree(root / book.book_directory, ws / book.book_directory)
    lang_dir = Path(book.book_directory).parent
    attrs = root / lang_dir / "attributes.adoc"
    if attrs.exists():
        dst = ws / lang_dir / "attributes.adoc"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(attrs.resolve(), dst)  # dereference symlink (fixture uses one)
    if (root / "css").is_dir():
        _copy_tree(root / "css", ws / "css")
    if (root / "assets/fonts").is_dir():
        _copy_tree(root / "assets/fonts", ws / "assets/fonts")
    if assets_mode == "full":
        _copy_tree(root / "assets/images", ws / "assets/images", hardlink=True)
    elif assets_mode == "referenced":
        for rel in referenced_assets(root, book):
            _copy_file(root / rel, ws / rel)
    else:
        raise ValueError(f"unknown assets_mode {assets_mode}")
    files = {}
    for p in sorted(ws.rglob("*")):
        if p.is_file() and ".git" not in p.relative_to(ws).parts:
            files[p.relative_to(ws).as_posix()] = sha256_file(p)
    return {"assets_mode": assets_mode, "files": files}


# ---------------------------------------------------------------- job graph
# format -> (conversion script, upstream job it consumes, output subdir, needs network)
CONVERSIONS = {
    "validate": ("validate-asciidoc", "markdown-to-asciidoc", None, False),
    "pdf": ("asciidoc-to-pdf", "markdown-to-asciidoc", "pdf", True),  # downloads remote images
    "html": ("asciidoc-to-html", "markdown-to-asciidoc", "html", False),
    "epub": ("asciidoc-to-epub", "markdown-to-asciidoc", "epub", True),
    "md": ("asciidoc-to-markdown", "markdown-to-asciidoc", "md", False),
    "docbook": ("asciidoc-to-docbook", "markdown-to-asciidoc", "docbook", False),
    "docx": ("docbook-to-docx", "asciidoc-to-docbook", "docx", False),
    "odt": ("docbook-to-odt", "asciidoc-to-docbook", "odt", False),
    "latex": ("docbook-to-latex", "asciidoc-to-docbook", "latex", False),
}
ORDER = ["validate", "pdf", "html", "epub", "md", "docbook", "docx", "odt", "latex"]
CONV_TO_FORMAT = {v[0]: k for k, v in CONVERSIONS.items()}


def plan(formats: list[str]) -> list[str]:
    unknown = [f for f in formats if f not in CONVERSIONS]
    if unknown:
        raise ValueError(f"unknown format(s) {unknown}; known: {ORDER}")
    wanted = set(formats)
    for f in list(wanted):
        dep = CONVERSIONS[f][1]
        if dep != "markdown-to-asciidoc":
            wanted.add(CONV_TO_FORMAT[dep])
    return ["markdown-to-asciidoc"] + [CONVERSIONS[f][0] for f in ORDER if f in wanted]


# ---------------------------------------------------------------- execution
import subprocess  # noqa: E402
import time  # noqa: E402


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout.strip()


def tree_hash_at_head(root: Path, rel: str) -> str | None:
    """git tree hash of rel at HEAD, or None if rel is not committed (revdate will be empty then)."""
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", f"HEAD:{rel}"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def _hash_tree(d: Path) -> dict[str, dict]:
    out = {}
    if not d.exists():
        return out
    for p in sorted(d.rglob("*")):
        if p.is_file() and not p.is_symlink():
            out[p.relative_to(d).as_posix()] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
        elif p.is_symlink():
            out[p.relative_to(d).as_posix()] = {"symlink": os.readlink(p)}
    return out


def _out_dir_name(conv: str) -> str:
    return "out-" + conv.replace("asciidoc", "adoc").replace("markdown", "md")


def run_book(book: Book, formats: list[str], out_root: Path, assets_mode: str = "referenced",
             root: Path | None = None, label: str = "", scripts_mode: str = "upstream") -> dict:
    root = (root or repo_root()).resolve()
    # Validate EVERY path we will write to or delete before touching the filesystem.
    label = safe_label(label or "default")
    out_root = safe_build_path(root, out_root)
    lang, main = book.language, book.book_main_file
    work = safe_build_path(root, root / "build" / "work" / label / lang / main)
    ws = safe_build_path(root, work / "ws")
    logs = safe_build_path(root, out_root / "logs" / lang / main)
    out_dir = safe_build_path(root, out_root / lang / main)
    safe_build_path(root, out_root / "manifest" / f"{lang}__{main}.json")
    safe_rmtree(root, logs)
    logs.mkdir(parents=True)
    safe_rmtree(root, out_dir)
    t0 = time.time()
    staging = stage_workspace(root, book, ws, assets_mode)
    scripts_dir, scripts_info = prepare_scripts(root, scripts_mode, work / "convert-files-patched")
    scripts_info["sha256"] = {p.relative_to(scripts_dir).as_posix(): sha256_file(p)
                              for p in sorted(scripts_dir.rglob("*")) if p.is_file()}
    sde = _git(root, "log", "-1", "--format=%ct", "HEAD")
    manifest: dict = {
        "book": book.to_dict(),
        "formats_requested": formats,
        "assets_mode": assets_mode,
        "scripts": scripts_info,
        "git_head": _git(root, "rev-parse", "HEAD"),
        "git_dirty_paths": [ln for ln in _git(root, "status", "--porcelain").splitlines()],
        "book_tree_hash_at_head": tree_hash_at_head(root, book.book_directory),
        "docker_image": image_ref(root),
        "source_date_epoch": sde,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        "staged_inputs": {
            "count": len(staging["files"]),
            "combined_sha256": hashlib.sha256(json.dumps(staging["files"], sort_keys=True).encode()).hexdigest(),
            "files": staging["files"],
        },
        "steps": [],
    }
    base_env = {"SOURCE_DATE_EPOCH": sde, "TZ": "UTC"}
    steps = plan(formats)
    produced: dict[str, str] = {}  # conversion -> generated dir name
    for conv in steps:
        if conv == "markdown-to-asciidoc":
            gen, art, net = "generated", "artifacts-unused", False
        else:
            fmt = CONV_TO_FORMAT[conv]
            _, dep, _, net = CONVERSIONS[fmt]
            gen = _out_dir_name(conv)
            art = "artifacts-" + _out_dir_name(conv)[4:]
            src = ws / produced.get(dep, "")
            if dep not in produced or not src.exists():
                manifest["steps"].append({"conversion": conv, "skipped": f"dependency {dep} missing"})
                continue
            for d in (ws / art, ws / gen):
                safe_rmtree(root, d)
            shutil.copytree(src, ws / art, symlinks=True)  # fresh copy, like a downloaded CI artifact
        env = dict(base_env, **action_env(book, conv, gen, art))
        cmd = docker_cmd(ws, root, env, network=net, scripts=scripts_dir)
        log = logs / f"{conv}.log"
        t = time.time()
        with open(log, "w", encoding="utf-8") as fh:
            fh.write("# " + " ".join(cmd) + "\n\n")
            fh.flush()
            rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
        step = {"conversion": conv, "rc": rc, "seconds": round(time.time() - t, 1), "network": net,
                "log": str(log.relative_to(root))}
        text = log.read_text(encoding="utf-8", errors="replace")
        step["warnings"] = sum(1 for ln in text.splitlines() if "WARNING" in ln or "warning:" in ln.lower())
        step["errors_in_log"] = sum(1 for ln in text.splitlines() if "ERROR" in ln)
        if rc == 0:
            produced[conv] = gen
        manifest["steps"].append(step)
    # collect
    collected: dict[str, dict] = {}
    adoc_src = ws / "generated" / main / "adoc"
    if adoc_src.exists():
        shutil.copytree(adoc_src, out_dir / "adoc", symlinks=True)
    for conv, gen in produced.items():
        fmt = CONV_TO_FORMAT.get(conv)
        if not fmt or not CONVERSIONS[fmt][2]:
            continue
        src = ws / gen / main / CONVERSIONS[fmt][2]
        if src.exists():
            shutil.copytree(src, out_dir / fmt, symlinks=(assets_mode == "full"))
    for fmt_dir in sorted(out_dir.iterdir()) if out_dir.exists() else []:
        collected[fmt_dir.name] = _hash_tree(fmt_dir)
    downloaded = {}
    for p in sorted(ws.glob("artifacts-*/**/assets/images/downloaded/**/*")):
        if p.is_file():
            downloaded[p.relative_to(ws).as_posix()] = {"sha256": sha256_file(p), "bytes": p.stat().st_size,
                                                        "magic": p.read_bytes()[:8].hex()}
    manifest["downloaded_remote_images"] = downloaded
    manifest["outputs"] = collected
    manifest["seconds_total"] = round(time.time() - t0, 1)
    manifest["ok"] = all(s.get("rc") == 0 for s in manifest["steps"] if "rc" in s) and not any("skipped" in s for s in manifest["steps"])
    mpath = out_root / "manifest" / f"{lang}__{main}.json"
    mpath.parent.mkdir(parents=True, exist_ok=True)
    mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest["manifest_path"] = str(mpath.relative_to(root))
    return manifest
