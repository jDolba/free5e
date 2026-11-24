"""Characterization tests for mdparse.py.

NOTE (honesty): mdparse.py was written *before* the test-first requirement was
introduced, so these tests were not run RED first. They are recorded as
"characterization" in build/logs/tdd/INDEX.tsv. Expected auto-ids below were taken
from real kramdoc 2.1.1 output in the upstream Docker image (see
build/logs/autoid-oracle.json, produced by `make l10n-autoid-oracle`).
"""

import unittest

from free5e_l10n import mdparse


class AutoIdTest(unittest.TestCase):
    def test_contribution_guide_example(self):
        doc = mdparse.parse("#### Astral Projection\n", "Astral_Projection.md")
        self.assertEqual(doc.headings[0].anchor, "Astral_Projection_astral_projection")

    def test_czech_diacritics_kept_like_kramdoc(self):
        doc = mdparse.parse("### Příliš žluťoučký\n", "t.md")
        self.assertEqual(doc.headings[0].auto_id, "t_příliš_žluťoučký")

    def test_explicit_id_wins(self):
        doc = mdparse.parse("## Nadpis {#vlastni_id}\n", "t.md")
        self.assertEqual(doc.headings[0].anchor, "vlastni_id")
        self.assertEqual(doc.headings[0].text, "Nadpis")

    def test_duplicates_get_suffix(self):
        doc = mdparse.parse("## A\n\n## A\n", "f.md")
        self.assertEqual([h.anchor for h in doc.headings], ["f_a", "f_a_2"])

    def test_punctuation_and_quotes_dropped(self):
        doc = mdparse.parse("## Empty Body (18th Level)\n\n## Character's Codex\n", "Adept.md")
        self.assertEqual(doc.headings[0].anchor, "Adept_empty_body_18th_level")
        self.assertEqual(doc.headings[1].anchor, "Adept_characters_codex")

    def test_bug_inline_html_anchor_in_heading_becomes_heading_id(self):
        # Bug found by the auto-id oracle on 5e_Migration_Guide.md: kramdoc uses
        # '## <a id="class-name-changes"></a>Class Name Changes' -> [#class-name-changes]
        doc = mdparse.parse('## <a id="class-name-changes"></a>Class Name Changes\n', "5e_Migration_Guide.md")
        self.assertEqual(doc.headings[0].anchor, "class-name-changes")


class StructureTest(unittest.TestCase):
    def test_code_fence_hides_headings_and_links(self):
        doc = mdparse.parse("```\n# not a heading\n[x](y.md)\n```\n", "a.md")
        self.assertEqual(doc.headings, [])
        self.assertEqual(doc.links, [])
        self.assertIsNone(doc.unclosed_fence_line)

    def test_metadata_lines(self):
        doc = mdparse.parse('[_metadata_:spell_level]:- "1"\n', "a.md")
        self.assertEqual(doc.metadata, {"spell_level": "1"})

    def test_table_shape(self):
        doc = mdparse.parse("| a | b |\n|---|:-:|\n| 1 | 2 |\n| `x|y` | 3 |\n", "a.md")
        self.assertEqual(len(doc.tables), 1)
        self.assertEqual(doc.tables[0].header_cells, 2)
        self.assertEqual(doc.tables[0].rows, [2, 2])


class NumbersDiceTest(unittest.TestCase):
    def test_dice(self):
        self.assertEqual(mdparse.extract_dice("deal `2d6 + 3` or d20, `1d4−1`"), ["1d20", "1d4-1", "2d6+3"])

    def test_czech_dice_letter(self):
        self.assertEqual(mdparse.extract_dice("hoď 2k6", letters="dk"), ["2d6"])

    def test_numbers_en_vs_cs_normalised(self):
        self.assertEqual(mdparse.extract_numbers("1,000 gp and 1.5 lb", "en"), ["1.5", "1000"])
        self.assertEqual(mdparse.extract_numbers("1 000 zl a 1,5 lb", "cs"), ["1.5", "1000"])

    def test_numbers_ignore_dice_and_urls(self):
        self.assertEqual(mdparse.extract_numbers("roll 2d6 see https://x.y/a1", "en"), [])


if __name__ == "__main__":
    unittest.main()
