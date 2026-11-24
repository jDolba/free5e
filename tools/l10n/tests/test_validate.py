import unittest

from free5e_l10n import validate


def codes(issues):
    return sorted({i.code for i in issues})


class SingleFileSyntaxTest(unittest.TestCase):
    def test_unclosed_code_fence_is_error(self):
        issues = validate.check_text("# T\n\n```\ncode\n", "x/T.md")
        self.assertIn("MD-FENCE", codes(issues))
        self.assertTrue(all(i.severity == "error" for i in issues if i.code == "MD-FENCE"))
        self.assertEqual(validate.check_text("# T\n\n```\ncode\n```\n", "x/T.md"), [])

    def test_table_row_with_wrong_cell_count_is_error(self):
        bad = "| Lvl | Bonus |\n|---|---|\n| 1 | +2 |\n| 2 | +2 | extra |\n"
        issues = validate.check_text(bad, "x/T.md")
        self.assertEqual([(i.code, i.line) for i in issues], [("MD-TABLE", 4)])
        self.assertEqual(validate.check_text(bad.replace(" extra |", ""), "x/T.md"), [])

    def test_unclosed_html_comment_is_error(self):
        issues = validate.check_text("# T\n\n<!-- spell-checker:words foo\n\ntext\n", "x/T.md")
        self.assertEqual([(i.code, i.line) for i in issues], [("MD-COMMENT", 3)])

    def test_malformed_metadata_line_is_error(self):
        good = '#### Alarm\n[_metadata_:spell_level]:- "1"\n'
        bad = '#### Alarm\n[_metadata_:spell_level]: "1"\n'
        self.assertEqual(validate.check_text(good, "x/Alarm.md"), [])
        self.assertEqual([(i.code, i.line) for i in validate.check_text(bad, "x/Alarm.md")], [("MD-METADATA", 2)])

    def test_sidebar_without_bold_title_line_is_error(self):
        # format-sidebars.py raises "Unexpected line" for this input and the build aborts
        good = "<!-- style:sidebar -->\n> **Titulek** \\\n> obsah\n"
        bad = "<!-- style:sidebar -->\n> Titulek bez tučného písma\n> obsah\n"
        self.assertEqual(validate.check_text(good, "x/T.md"), [])
        self.assertEqual([(i.code, i.line) for i in validate.check_text(bad, "x/T.md")], [("MD-SIDEBAR", 1)])

    def test_unbalanced_inline_backticks_in_paragraph_is_error(self):
        good = "Hoď `2d6` a pak ``a`b``.\n"
        bad = "Hoď `2d6 a pak dál.\n\nDalší odstavec.\n"
        self.assertEqual(validate.check_text(good, "x/T.md"), [])
        self.assertEqual([(i.code, i.line) for i in validate.check_text(bad, "x/T.md")], [("MD-BACKTICK", 1)])

    def test_bug_indexed_metadata_keys_are_valid(self):
        # Bug found by running the validator on upstream en-US (Ammunition_plus.md):
        # multi-item files use "[_metadata_:1:item_name]:- ..." which must not be flagged.
        text = '#### Ammunition\n[_metadata_:1:item_name]:- "Ammunition, +1"\n[_metadata_:2:item_name]:- "Ammunition, +2"\n'
        self.assertEqual(validate.check_text(text, "x/Ammunition_plus.md"), [])


    def test_bug_czech_closing_quotes_break_in_kramdoc(self):
        # Found by fixture PDF QA: kramdoc 2.1.1 maps U+201C/U+2018 (Czech *closing* quotes)
        # to AsciiDoc opening curved-quote markup, output "„text\"`". Entities survive.
        bad = "# T\n\nŘekl „ahoj“ a ‚čau‘.\n"
        good = "# T\n\nŘekl „ahoj&#8220; a ‚čau&#8216;.\n"
        self.assertEqual([(i.code, i.line) for i in validate.check_text(bad, "x/T.md", language="cs-CZ")], [("CS-QUOTES", 3)])
        self.assertEqual(validate.check_text(good, "x/T.md", language="cs-CZ"), [])
        self.assertEqual(validate.check_text(bad, "x/T.md", language="en-US"), [])

    def test_bug_czech_en_dash_becomes_em_dash(self):
        # Found by fixture PDF/HTML review: kramdoc writes U+2013 as "--", which Asciidoctor
        # renders as an EM dash (U+2014). Czech needs the en dash; the entity survives.
        bad = "# T\n\nPomlčka – test.\n"
        good = "# T\n\nPomlčka &#8211; test.\n"
        self.assertEqual([(i.code, i.severity) for i in validate.check_text(bad, "x/T.md", language="cs-CZ")], [("CS-DASH", "warning")])
        self.assertEqual(validate.check_text(good, "x/T.md", language="cs-CZ"), [])

    def test_czech_dice_use_k_notation(self):
        # Decision D-04 (owner, 2026-11-24): Czech text writes dice as 2k6, not 2d6.
        bad = "# T\n\nHoď `2d6 + 1` a pak d20.\n"
        good = "# T\n\nHoď `2k6 + 1` a pak k20.\n"
        self.assertEqual([(i.code, i.severity) for i in validate.check_text(bad, "x/T.md", language="cs-CZ")], [("CS-DICE", "error")])
        self.assertEqual(validate.check_text(good, "x/T.md", language="cs-CZ"), [])
        self.assertEqual(validate.check_text(bad, "x/T.md", language="en-US"), [])

    def test_imperial_units_in_czech_text_are_flagged(self):
        # D-05: metric units in Czech text
        bad = "# T\n\nDosah 30 stop, unese 1 000 liber, 2 míle.\n"
        good = "# T\n\nDosah 9 m, unese 500 kg, 3 km.\n"
        self.assertEqual([(i.code, i.severity) for i in validate.check_text(bad, "x/T.md", language="cs-CZ")], [("CS-UNITS", "warning")])
        self.assertEqual(validate.check_text(good, "x/T.md", language="cs-CZ"), [])


# ---------------------------------------------------------------- book level
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402


def make_book(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="l10n-test-"))
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return root


MINI_BOOK = {
    "xx-XX/Kniha/Kniha.md": "---\nlang: xx\ndoctype: book\n---\n# Kniha\n\n[**Úvod**](./01_Uvod/Uvod.md)\n\n[**Příloha**](./A_Priloha/Priloha.md)\n",
    "xx-XX/Kniha/01_Uvod/Uvod.md": "# Úvod\n\n## Pravidla\n\nViz [Stavy](#Stavy_stavy).\n",
    "xx-XX/Kniha/A_Priloha/Priloha.md": "# Příloha\n\n[**Stavy**](./01_Stavy/Stavy.md)\n",
    "xx-XX/Kniha/A_Priloha/01_Stavy/Stavy.md": "## Stavy\n\nZpět na [pravidla](#Uvod_pravidla).\n",
}


class BookLevelTest(unittest.TestCase):
    def test_clean_mini_book_has_no_issues(self):
        root = make_book(MINI_BOOK)
        self.assertEqual(validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX"), [])

    def test_link_to_missing_file_is_error(self):
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/01_Uvod/Uvod.md"] += "\n[**Chybí**](./Neexistuje.md)\n"
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, Path(i.path).name, i.line) for i in issues], [("LNK-FILE", "Uvod.md", 7)])

    def test_link_to_unknown_anchor_is_reported(self):
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/01_Uvod/Uvod.md"] = files["xx-XX/Kniha/01_Uvod/Uvod.md"].replace("#Stavy_stavy", "#Stavy_neexistuje")
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, i.line) for i in issues], [("LNK-ANCHOR", 5)])

    def test_missing_local_image_is_error_remote_image_is_info(self):
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/01_Uvod/Uvod.md"] += "\n![chybí](../../../assets/images/Kniha/nic.png)\n\n![web](https://example.org/a.png)\n"
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, i.severity, i.line) for i in issues], [("IMG-FILE", "error", 7), ("IMG-REMOTE", "info", 9)])

    def test_structure_rules_from_translation_guide(self):
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/01_Uvod/Druhy.md"] = "# Druhý soubor v 01_\n"
        files["xx-XX/Kniha/A_Priloha/02_Prazdna/.keep"] = ""
        root = make_book(files)
        (root / "xx-XX/Kniha/A_Priloha/02_Prazdna/.keep").unlink()
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        got = sorted((i.code, Path(i.path).name) for i in issues)
        self.assertEqual(got, [("STR-APPENDIX", "02_Prazdna"), ("STR-PREFACE", "01_Uvod")])

    def test_missing_main_file_is_error(self):
        root = make_book(MINI_BOOK)
        issues = validate.check_book(root / "xx-XX/Kniha", "Jina_Kniha", "xx-XX")
        self.assertIn("STR-MAIN", [i.code for i in issues])

    def test_localized_admonition_marker_is_error(self):
        # kramdoc 2.1.1 recognises only English markers (Note:, Tip:, ...); a Czech
        # "**Poznámka:**" silently becomes a plain quote. Captions are localised via attributes.adoc.
        bad = "# T\n\n> **Poznámka:**\n> text\n"
        good = "# T\n\n> **Note:**\n> text\n"
        self.assertEqual([(i.code, i.line) for i in validate.check_text(bad, "x/T.md", language="cs-CZ")], [("CS-ADMONITION", 3)])
        self.assertEqual(validate.check_text(good, "x/T.md", language="cs-CZ"), [])

    def test_main_file_lang_must_match_language_directory(self):
        files = dict(MINI_BOOK)
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "cs-CZ")
        self.assertEqual([i.code for i in issues], ["STR-LANG"])

    def test_bug_crossfile_md_link_is_error(self):
        # Found by building the cs-CZ fixture: "[x](../Other.md#anchor)" inside a sentence is
        # converted to link:../Other.md#anchor[] and is broken in PDF/EPUB (epubcheck RSC-007).
        # Upstream convention: cross-file links use the bare anchor "#anchor" (single combined
        # document); only a line *starting* with a local .md link is an include.
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/A_Priloha/01_Stavy/Stavy.md"] = "## Stavy\n\nViz [pravidla](../../01_Uvod/Uvod.md#Uvod_pravidla).\n"
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, i.line) for i in issues], [("LNK-CROSSFILE", 3)])

    def test_bug_appendix_part_file_must_start_at_level_2(self):
        # Found by building the fixture: an appendix part starting with "# X" becomes a level-0
        # part; markdown-to-asciidoc.sh prefixes it with [appendix] (and [preface] for 01_*),
        # and asciidoctor fails: "invalid part, must have at least one section".
        # Upstream (en-US Character's Codex) appendix parts start with "## X".
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/A_Priloha/01_Stavy/Stavy.md"] = "# Stavy\n\n## Ležící\n"
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, i.line) for i in issues], [("STR-APPENDIX-LEVEL", 1)])

    def test_bug_anchor_matching_a_heading_title_is_only_a_warning(self):
        # Bug (false positive) found by checking the built CC HTML: "[Dream](#Dream)" has no id
        # "Dream", but Asciidoctor resolves <<Dream,Dream>> by section TITLE -> href="#Dream_dream".
        files = dict(MINI_BOOK)
        files["xx-XX/Kniha/01_Uvod/Uvod.md"] = files["xx-XX/Kniha/01_Uvod/Uvod.md"].replace("#Stavy_stavy", "#Stavy")
        root = make_book(files)
        issues = validate.check_book(root / "xx-XX/Kniha", "Kniha", "xx-XX")
        self.assertEqual([(i.code, i.severity) for i in issues], [("LNK-ANCHOR-TITLE", "warning")])


if __name__ == "__main__":
    unittest.main()
