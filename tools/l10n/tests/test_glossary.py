import tempfile
import unittest
from pathlib import Path

from free5e_l10n import glossary

HEADER = "Term,Usage & Notes,cs-CZ,Status\n"


class LayeredGlossaryTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "cs-CZ/Kniha").mkdir(parents=True)
        (self.root / "cs-CZ/glossary.csv").write_text(HEADER + "Conductor,GM title,Vypravěč,approved\nProne,condition,Ležící,proposed\n", encoding="utf-8")
        (self.root / "cs-CZ/Kniha/glossary.csv").write_text(HEADER + "Conductor,in this scenario a ship's role,Lodivod,approved\n", encoding="utf-8")

    def test_book_glossary_overrides_shared_terms(self):
        shared = glossary.load(self.root, "cs-CZ")
        self.assertEqual(shared["Conductor"]["cs"], "Vypravěč")
        book = glossary.load(self.root, "cs-CZ", "cs-CZ/Kniha")
        self.assertEqual(book["Conductor"]["cs"], "Lodivod")
        self.assertEqual(book["Conductor"]["source"], "cs-CZ/Kniha/glossary.csv")
        self.assertEqual(book["Prone"]["source"], "cs-CZ/glossary.csv")

    def test_bad_header_or_status_is_rejected(self):
        (self.root / "cs-CZ/glossary.csv").write_text("English,Czech\nA,B\n", encoding="utf-8")
        with self.assertRaises(glossary.GlossaryError):
            glossary.load(self.root, "cs-CZ")
        (self.root / "cs-CZ/glossary.csv").write_text(HEADER + "A,,B,done\n", encoding="utf-8")
        with self.assertRaises(glossary.GlossaryError):
            glossary.load(self.root, "cs-CZ")

    def test_missing_files_mean_empty_glossary(self):
        self.assertEqual(glossary.load(Path(tempfile.mkdtemp()), "cs-CZ"), {})


if __name__ == "__main__":
    unittest.main()
