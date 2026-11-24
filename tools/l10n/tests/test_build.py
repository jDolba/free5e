import tempfile
import unittest
from pathlib import Path

from free5e_l10n import build
from free5e_l10n.books import Book

CC = Book(language="en-US", date_format="%m/%d/%Y", book_directory="en-US/Characters_Codex", book_main_file="Characters_Codex",
          front_image_file="../../../assets/images/Characters_Codex/00_Cover/Free5e_Playerbook.png")


class ContainerInvocationTest(unittest.TestCase):
    def test_env_mirrors_github_action_inputs(self):
        env = build.action_env(CC, "asciidoc-to-pdf", generated="out-pdf", artifacts="artifacts-pdf")
        self.assertEqual(env["INPUT_LANGUAGE"], "en-US")
        self.assertEqual(env["INPUT_DATE_FORMAT"], "%m/%d/%Y")
        self.assertEqual(env["INPUT_BOOK_DIRECTORY"], "en-US/Characters_Codex")
        self.assertEqual(env["INPUT_BOOK_MAIN_FILE"], "Characters_Codex")
        self.assertEqual(env["INPUT_CONVERSION"], "asciidoc-to-pdf")
        self.assertEqual(env["INPUT_FRONT_IMAGE_FILE"], CC.front_image_file)
        # scripts read INPUT_ARTIFACTS_TARGET_DIR (not ..._DIRECTORY like action.yml declares)
        self.assertEqual(env["INPUT_ARTIFACTS_TARGET_DIR"], "artifacts-pdf")
        self.assertEqual(env["INPUT_GENERATED_FILES_TARGET_DIRECTORY"], "out-pdf")

    def test_docker_command_is_pinned_unprivileged_and_offline_unless_downloading(self):
        ws = Path("/w/ws")
        cmd = build.docker_cmd(ws, Path("/repo"), {"A": "b"}, network=False, uid=1000, gid=1000)
        joined = " ".join(cmd)
        self.assertIn("@sha256:", joined)
        self.assertIn("--network none", joined)
        self.assertIn("-u 1000:1000", joined)
        self.assertIn(f"-v {ws}:{ws}", joined)
        self.assertIn("/repo/.git:/w/ws/.git:ro", joined)
        self.assertIn("/repo/.github/convert-files/conversion-scripts:/free5e/conversion-scripts:ro", joined)
        self.assertNotIn("--privileged", joined)
        self.assertNotIn("--network none", " ".join(build.docker_cmd(ws, Path("/repo"), {}, network=True, uid=1, gid=1)))


class StagingTest(unittest.TestCase):
    def test_stage_copies_book_and_only_referenced_assets(self):
        root = Path(tempfile.mkdtemp())
        files = {
            "xx-XX/B/B.md": "# B\n\n![a](../../assets/images/B/a.png)\n",
            "xx-XX/B/themes/pdf-theme.yml": "title-page:\n  logo:\n    image: image:../../../assets/images/logo.png[pdfwidth=20%]\n",
            "shared/attributes.adoc": ":toc-title: Obsah\n",
            "assets/images/B/a.png": "PNG-A",
            "assets/images/B/big.tif": "HUGE",
            "assets/images/logo.png": "LOGO",
            "assets/images/cover.png": "COVER",
            "assets/fonts/f.ttf": "FONT",
            "css/free5e.scss": "body{}",
        }
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text)
        (root / "xx-XX/attributes.adoc").symlink_to("../shared/attributes.adoc")
        book = Book(language="xx-XX", date_format="%d.%m.%Y", book_directory="xx-XX/B", book_main_file="B",
                    front_image_file="../../assets/images/cover.png")
        ws = root / "build/ws"
        plan = build.stage_workspace(root, book, ws, assets_mode="referenced")
        staged = sorted(p.relative_to(ws).as_posix() for p in ws.rglob("*") if p.is_file())
        self.assertEqual(staged, sorted([
            "xx-XX/B/B.md", "xx-XX/B/themes/pdf-theme.yml", "xx-XX/attributes.adoc",
            "assets/images/B/a.png", "assets/images/logo.png", "assets/images/cover.png",
            "assets/fonts/f.ttf", "css/free5e.scss",
        ]))
        self.assertFalse((ws / "xx-XX/attributes.adoc").is_symlink())
        self.assertEqual((ws / "xx-XX/attributes.adoc").read_text(), ":toc-title: Obsah\n")
        self.assertIn("assets/images/B/a.png", plan["files"])
        self.assertEqual(plan["assets_mode"], "referenced")


class BugSvgPngSiblingTest(unittest.TestCase):
    def test_png_sibling_of_referenced_svg_is_staged(self):
        # Bug: CC EPUB failed (epubcheck RSC-007) because asciidoc-to-epub.sh rewrites
        # every '.svg' to '.png', but referenced-assets staging copied only the .svg.
        root = Path(tempfile.mkdtemp())
        for rel, text in {"xx-XX/B/B.md": "# B\n\n![qr](../../assets/images/qr/code.svg)\n",
                          "assets/images/qr/code.svg": "<svg/>", "assets/images/qr/code.png": "PNG"}.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text)
        book = Book(language="xx-XX", date_format="%d", book_directory="xx-XX/B", book_main_file="B")
        self.assertEqual(build.referenced_assets(root, book), ["assets/images/qr/code.png", "assets/images/qr/code.svg"])


class PlanTest(unittest.TestCase):
    def test_formats_expand_to_ci_job_graph(self):
        self.assertEqual(build.plan(["pdf", "html"]), ["markdown-to-asciidoc", "asciidoc-to-pdf", "asciidoc-to-html"])
        self.assertEqual(build.plan(["docx"]), ["markdown-to-asciidoc", "asciidoc-to-docbook", "docbook-to-docx"])
        self.assertEqual(build.plan(["validate", "docx", "odt"]),
                         ["markdown-to-asciidoc", "validate-asciidoc", "asciidoc-to-docbook", "docbook-to-docx", "docbook-to-odt"])
        with self.assertRaises(ValueError):
            build.plan(["braille"])


class BugUncommittedBookTest(unittest.TestCase):
    def test_tree_hash_of_uncommitted_book_dir_is_none_not_crash(self):
        # Bug: run_book() crashed with CalledProcessError (git rev-parse HEAD:<dir>)
        # when building a book directory that is not committed yet.
        import subprocess
        root = Path(tempfile.mkdtemp())
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.invalid", "-c", "user.name=t",
                        "commit", "-q", "--allow-empty", "-m", "x"], check=True)
        (root / "new").mkdir()
        self.assertIsNone(build.tree_hash_at_head(root, "new"))


class PatchedScriptsTest(unittest.TestCase):
    def test_upstream_mode_uses_repo_scripts_unchanged(self):
        from free5e_l10n import repo_root
        root = repo_root()
        d, info = build.prepare_scripts(root, "upstream", root / "build/test-tmp/scripts-upstream")
        self.assertEqual(d, root / ".github/convert-files")
        self.assertEqual(info["patches"], [])

    def test_bug_attributes_include_patch(self):
        # Bug: markdown-to-asciidoc.sh inserts include::attributes.adoc[] only before a line
        # '^:toc:$', but kramdoc writes ':toc: true', so language attributes are never applied
        # (affects de-DE too). The local patch matches ':toc:' with a value and inserts no
        # blank line (a blank line would end the AsciiDoc header).
        from free5e_l10n import repo_root
        root = repo_root()
        d, info = build.prepare_scripts(root, "patched", root / "build/test-tmp/scripts-patched")
        script = (d / "conversion-scripts/markdown-to-asciidoc.sh").read_text()
        self.assertIn("/^:toc:/i", script)
        self.assertNotIn("/^:toc:$/i", script)
        self.assertEqual(len(info["patches"]), 1)
        self.assertEqual((root / ".github/convert-files/conversion-scripts/markdown-to-asciidoc.sh").read_text().count("/^:toc:$/i"), 1)


if __name__ == "__main__":
    unittest.main()
