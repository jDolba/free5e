import unittest

from free5e_l10n import books


class RegistryFromCiWorkflowsTest(unittest.TestCase):
    """The book registry is read from the upstream CI workflow files (single source of truth)."""

    def test_en_us_books_match_ci_inputs(self):
        reg = books.load_ci_books()
        en = {b.book_main_file: b for b in reg if b.language == "en-US"}
        self.assertEqual(set(en), {"Characters_Codex", "Conductors_Companion", "Monstrous_Manuscript", "5e_Migration_Guide"})
        cc = en["Characters_Codex"]
        self.assertEqual(cc.book_directory, "en-US/Characters_Codex")
        self.assertEqual(cc.date_format, "%m/%d/%Y")
        self.assertEqual(cc.front_image_file, "../../../assets/images/Characters_Codex/00_Cover/Free5e_Playerbook.png")
        self.assertEqual(en["5e_Migration_Guide"].book_directory, "en-US/Migration_Guide")
        self.assertEqual(en["Conductors_Companion"].front_image_file, "")


if __name__ == "__main__":
    unittest.main()
