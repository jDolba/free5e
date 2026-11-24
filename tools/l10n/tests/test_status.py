import json
import tempfile
import unittest
from pathlib import Path

from free5e_l10n import status
from free5e_l10n.books import Book
from tests.test_inventory import BOOK, FILES, write

FIXTURE = Book(language="cs-CZ", date_format="%d.%m.%Y", book_directory="localization/fixtures/cs-CZ/TEST_X",
               book_main_file="TEST_X", fixture=True)


class StatusTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        write(self.root, FILES)

    def test_empty_tm_means_zero_coverage_and_fixture_is_excluded(self):
        rep = status.compute(self.root, [BOOK], [FIXTURE], tm_entries=[], target_language="cs-CZ")
        b = rep["books"][0]
        self.assertEqual((b["sections"], b["translated"], b["stale"], b["coverage_percent"]), (4, 0, 0, 0.0))
        self.assertEqual(rep["totals"]["translated"], 0)
        self.assertEqual(rep["excluded"], [{"book": "cs-CZ/TEST_X", "reason": "synthetic test fixture - never counted as translation"}])

    def test_tm_entry_counts_only_while_source_hash_matches(self):
        from free5e_l10n import inventory
        inv = inventory.inventory_book(self.root, BOOK)
        sec = inv["sections"][1]
        entry = {"id": sec["id"], "source_sha256": sec["sha256"], "source_rev": "x", "target_path": "t.md", "status": "approved"}
        rep = status.compute(self.root, [BOOK], [], tm_entries=[entry])
        self.assertEqual((rep["books"][0]["translated"], rep["books"][0]["stale"]), (1, 0))
        write(self.root, {"en-US/Book/01_Intro/Intro.md": FILES["en-US/Book/01_Intro/Intro.md"].replace("2d6", "3d6")})
        rep = status.compute(self.root, [BOOK], [], tm_entries=[entry])
        self.assertEqual((rep["books"][0]["translated"], rep["books"][0]["stale"]), (0, 1))

    def test_invalid_tm_lines_are_rejected(self):
        p = self.root / "tm.jsonl"
        p.write_text(json.dumps({"id": "a", "source_sha256": "0" * 64, "source_rev": "x", "target_path": "t", "status": "done"}) + "\n")
        with self.assertRaises(status.TmError):
            status.load_tm(p)
        p.write_text("{not json\n")
        with self.assertRaises(status.TmError):
            status.load_tm(p)


if __name__ == "__main__":
    unittest.main()
