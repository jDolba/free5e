"""Regression tests: CLI values must never make the tools delete/write outside <repo>/build/."""

import os
import tempfile
import unittest
from pathlib import Path

from free5e_l10n import build, pathsafety
from free5e_l10n.books import Book


class SafeBuildPathTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()).resolve()
        (self.root / "build").mkdir()
        self.victim = Path(tempfile.mkdtemp()).resolve()  # "another project"
        (self.victim / "keep.txt").write_text("precious")

    def test_legit_paths_inside_build_are_accepted(self):
        for v in ["build/out", "build/repro-1", "build/qa", str(self.root / "build/out")]:
            p = pathsafety.safe_build_path(self.root, v)
            self.assertTrue(str(p).startswith(str(self.root / "build") + os.sep))

    def test_out_outside_build_is_rejected(self):
        for v in [str(self.victim), "..", "../x", "build/../../x", "build", ".", "tools", "/tmp", "build/out/../../src"]:
            with self.assertRaises(pathsafety.UnsafePath, msg=v):
                pathsafety.safe_build_path(self.root, v)

    def test_symlink_escape_is_rejected(self):
        (self.root / "build/link").symlink_to(self.victim)
        with self.assertRaises(pathsafety.UnsafePath):
            pathsafety.safe_build_path(self.root, "build/link")
        with self.assertRaises(pathsafety.UnsafePath):
            pathsafety.safe_build_path(self.root, "build/link/sub")

    def test_build_itself_symlinked_elsewhere_is_rejected(self):
        root2 = Path(tempfile.mkdtemp()).resolve()
        (root2 / "build").symlink_to(self.victim)
        with self.assertRaises(pathsafety.UnsafePath):
            pathsafety.safe_build_path(root2, "build/out")

    def test_labels_must_be_simple_names(self):
        for bad in ["../../..", "..", ".", "a/b", "/abs", "", "a\\b", "x\x00"]:
            with self.assertRaises(pathsafety.UnsafePath, msg=repr(bad)):
                pathsafety.safe_label(bad)
        self.assertEqual(pathsafety.safe_label("repro-1"), "repro-1")

    def test_safe_rmtree_refuses_outside_build(self):
        with self.assertRaises(pathsafety.UnsafePath):
            pathsafety.safe_rmtree(self.root, self.victim)
        self.assertTrue((self.victim / "keep.txt").exists())
        d = self.root / "build/out/x"
        d.mkdir(parents=True)
        pathsafety.safe_rmtree(self.root, d)
        self.assertFalse(d.exists())


class RunBookRejectsBeforeWritingTest(unittest.TestCase):
    def test_run_book_with_unsafe_out_or_label_touches_nothing(self):
        root = Path(tempfile.mkdtemp()).resolve()
        (root / "build").mkdir()
        victim = Path(tempfile.mkdtemp()).resolve()
        (victim / "en-US").mkdir()
        (victim / "en-US/keep.txt").write_text("precious")
        book = Book(language="en-US", date_format="%d", book_directory="en-US/B", book_main_file="B")
        with self.assertRaises(pathsafety.UnsafePath):
            build.run_book(book, ["pdf"], victim, root=root)
        with self.assertRaises(pathsafety.UnsafePath):
            build.run_book(book, ["pdf"], Path("build/out"), root=root, label="../../..")
        self.assertEqual((victim / "en-US/keep.txt").read_text(), "precious")
        self.assertEqual(sorted(p.name for p in (root / "build").iterdir()), [])


class QaRejectsUnsafeQaDirTest(unittest.TestCase):
    def test_qa_dir_outside_build_is_rejected_before_deleting(self):
        import argparse
        from free5e_l10n import qa
        victim = Path(tempfile.mkdtemp()).resolve()
        for bad in [str(victim), "../../..", "build/../.."]:
            a = argparse.Namespace(book=["TEST_Cestina_Fixture"], language=None, out="build/out", qa_dir=bad, pages="")
            with self.assertRaises(pathsafety.UnsafePath, msg=bad):
                qa.main(a)
        self.assertTrue(victim.exists())


class CliWriteTargetsTest(unittest.TestCase):
    def test_cli_report_writes_are_limited_to_build_or_status_file(self):
        from free5e_l10n import cli, repo_root
        victim = Path(tempfile.mkdtemp()).resolve() / "x.json"
        for argv in (["inventory", "--book", "5e_Migration_Guide", "--json", str(victim)],
                     ["status", "--json", "../../x.json"],
                     ["status", "--markdown", str(victim)],
                     ["status", "--markdown", "README.md"]):
            with self.assertRaises(pathsafety.UnsafePath, msg=argv):
                cli.main(argv)
        self.assertFalse(victim.exists())
        self.assertEqual(pathsafety.safe_output_file(repo_root(), "cs-CZ/STATUS.md"), repo_root() / "cs-CZ/STATUS.md")


if __name__ == "__main__":
    unittest.main()
