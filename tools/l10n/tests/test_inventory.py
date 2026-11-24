import subprocess
import tempfile
import unittest
from pathlib import Path

from free5e_l10n import inventory
from free5e_l10n.books import Book

FILES = {
    "en-US/Book/Book.md": "---\nlang: en\n---\n# Book\n\n[**Intro**](./01_Intro/Intro.md)\n",
    "en-US/Book/01_Intro/Intro.md": "# Intro\n\nHello 2d6.\n\n## Rules\n\nA | B\n\n## Rules\n\nAgain.\n",
}
BOOK = Book(language="en-US", date_format="%m/%d/%Y", book_directory="en-US/Book", book_main_file="Book")


def write(root: Path, files: dict) -> None:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


class InventoryTest(unittest.TestCase):
    def test_sections_have_stable_ids_and_hashes(self):
        root = Path(tempfile.mkdtemp())
        write(root, FILES)
        inv = inventory.inventory_book(root, BOOK)
        ids = [s["id"] for s in inv["sections"]]
        self.assertEqual(ids, [
            "en-US/Book/Book.md#Book_book",
            "en-US/Book/01_Intro/Intro.md#Intro_intro",
            "en-US/Book/01_Intro/Intro.md#Intro_rules",
            "en-US/Book/01_Intro/Intro.md#Intro_rules_2",
        ])
        h1 = {s["id"]: s["sha256"] for s in inv["sections"]}
        write(root, {"en-US/Book/01_Intro/Intro.md": FILES["en-US/Book/01_Intro/Intro.md"].replace("Hello 2d6.", "Hello 2d6.   ")})
        h2 = {s["id"]: s["sha256"] for s in inventory.inventory_book(root, BOOK)["sections"]}
        self.assertEqual(h1, h2, "trailing whitespace must not change hashes")
        intro = inv["sections"][1]
        self.assertEqual(intro["dice"], 1)
        self.assertEqual(inv["totals"]["sections"], 4)

    def test_orphan_files_not_reached_by_includes_are_listed(self):
        root = Path(tempfile.mkdtemp())
        write(root, dict(FILES, **{"en-US/Book/02_X/Lost.md": "# Lost\n"}))
        inv = inventory.inventory_book(root, BOOK)
        self.assertEqual(inv["orphan_files"], ["en-US/Book/02_X/Lost.md"])
        self.assertFalse(inv["sections"][-1]["included"])


class BaselineDiffTest(unittest.TestCase):
    def test_diff_between_git_revisions_classifies_changes(self):
        root = Path(tempfile.mkdtemp())
        git = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True)
        git("init", "-q")
        git("config", "user.email", "t@example.invalid")
        git("config", "user.name", "t")
        write(root, FILES)
        git("add", "-A")
        git("commit", "-qm", "base")
        new = FILES["en-US/Book/01_Intro/Intro.md"].replace("Hello 2d6.", "Hello 3d6.").replace("## Rules\n\nAgain.\n", "## Renamed Rules\n\nAgain.\n")
        write(root, {"en-US/Book/01_Intro/Intro.md": new + "\n## Added\n\nNew.\n"})
        git("commit", "-qam", "change")
        old_inv = inventory.inventory_book(root, BOOK, rev="HEAD~1")
        new_inv = inventory.inventory_book(root, BOOK, rev="HEAD")
        d = inventory.diff(old_inv, new_inv)
        self.assertEqual(d["changed"], ["en-US/Book/01_Intro/Intro.md#Intro_intro"])
        self.assertEqual(d["added"], ["en-US/Book/01_Intro/Intro.md#Intro_added"])
        self.assertEqual(d["removed"], [])
        # same body under a new heading -> ID changed: flagged for review, mapping proposed
        self.assertEqual(d["renamed"], [["en-US/Book/01_Intro/Intro.md#Intro_rules_2", "en-US/Book/01_Intro/Intro.md#Intro_renamed_rules"]])
        self.assertEqual(d["unchanged"], 2)


if __name__ == "__main__":
    unittest.main()
