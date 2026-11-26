"""EN source vs CS target consistency checks.

All sentences below are synthetic test strings written for these tests; they are not
Free5e text and not translations of it.
"""

import unittest

from free5e_l10n import pairs

SRC = "#### Test Item\n\nThe box costs 1,000 gp, the lid 2.5 gp. Roll `2d6 + 1`.\n"


def codes(issues):
    return [i.code for i in issues]


class NumbersTest(unittest.TestCase):
    def test_czech_number_formatting_is_accepted(self):
        tgt = "#### Testovací předmět {#Item_test_item}\n\nKrabice stojí 1 000 zl, víko 2,5 zl. Hoď `2k6 + 1`.\n"
        self.assertEqual(pairs.compare(SRC, tgt, "Item.md", "Item.md"), [])

    def test_changed_number_is_error(self):
        tgt = "#### Testovací předmět {#Item_test_item}\n\nKrabice stojí 100 zl, víko 2,5 zl. Hoď `2k6 + 1`.\n"
        self.assertEqual(codes(pairs.compare(SRC, tgt, "Item.md", "Item.md")), ["PAIR-NUMBERS"])


class DiceTest(unittest.TestCase):
    def test_d_notation_in_czech_target_is_error(self):
        # D-04: target must use k; "2d6" in the Czech file is not counted as the source's dice
        bad = "#### Testovací předmět {#Item_test_item}\n\nKrabice stojí 1\u00a0000 zl, víko 2,5 zl. Hoď `2d6 + 1`.\n"
        self.assertIn("PAIR-DICE", codes(pairs.compare(SRC, bad, "Item.md", "Item.md")))

    def test_k_notation_accepted_but_changed_dice_is_error(self):
        ok = "#### Testovací předmět {#Item_test_item}\n\nKrabice stojí 1\u00a0000 zl, víko 2,5 zl. Hoď `2k6 + 1`.\n"
        bad = ok.replace("2k6 + 1", "2k8 + 1")
        self.assertEqual(pairs.compare(SRC, ok, "Item.md", "Item.md"), [])
        self.assertEqual(codes(pairs.compare(SRC, bad, "Item.md", "Item.md")), ["PAIR-DICE"])


class StableIdsTest(unittest.TestCase):
    def test_target_heading_must_keep_source_anchor_as_explicit_id(self):
        src = "# Spells\n\n## Fire Bolt\n\nText.\n"
        ok = "# Kouzla {#Spells_spells}\n\n## Ohnivá střela {#Spells_fire_bolt}\n\nText.\n"
        no_id = "# Kouzla {#Spells_spells}\n\n## Ohnivá střela\n\nText.\n"
        wrong_level = "# Kouzla {#Spells_spells}\n\n### Ohnivá střela {#Spells_fire_bolt}\n\nText.\n"
        self.assertEqual(pairs.compare(src, ok, "Spells.md", "Spells.md"), [])
        self.assertEqual([(i.code, i.line) for i in pairs.compare(src, no_id, "Spells.md", "Spells.md")], [("PAIR-ID", 3)])
        self.assertEqual(codes(pairs.compare(src, wrong_level, "Spells.md", "Spells.md")), ["PAIR-HEADINGS"])


class LinksImagesTablesTest(unittest.TestCase):
    SRC = ("# Rules\n\nSee [Conditions](../A_Appendix/Conditions.md#Conditions_prone) and [site](https://example.org).\n\n"
           "![Map](../../../assets/images/X/map.png)\n\n| A | B |\n|---|---|\n| x | y |\n")
    OK = ("# Pravidla {#Rules_rules}\n\nViz [Stavy](../A_Appendix/Conditions.md#Conditions_prone) a [web](https://example.org).\n\n"
          "![Mapa](../../../assets/images/X/map.png)\n\n| A | B |\n|---|---|\n| x | y |\n")

    def test_identical_targets_pass(self):
        self.assertEqual(pairs.compare(self.SRC, self.OK, "Rules.md", "Rules.md"), [])

    def test_changed_or_lost_link_is_error(self):
        bad = self.OK.replace("#Conditions_prone", "#Conditions_lezici")
        self.assertEqual(codes(pairs.compare(self.SRC, bad, "Rules.md", "Rules.md")), ["PAIR-LINKS"])

    def test_lost_image_is_error(self):
        bad = self.OK.replace("![Mapa](../../../assets/images/X/map.png)", "Mapa")
        self.assertEqual(codes(pairs.compare(self.SRC, bad, "Rules.md", "Rules.md")), ["PAIR-IMAGES"])

    def test_table_shape_change_is_error(self):
        bad = self.OK.replace("| x | y |", "| x | y |\n| z | w |")
        self.assertEqual(codes(pairs.compare(self.SRC, bad, "Rules.md", "Rules.md")), ["PAIR-TABLES"])


class MetadataAndMarkersTest(unittest.TestCase):
    SRC = ('#### Spark\n[_metadata_:spell_level]:- "0"\n[_metadata_:range]:- "60 feet"\n\n'
           "**Range:** 60 feet\n\n<<<\n\n<!-- style:sidebar -->\n> **Box** \\\n> text\n")
    OK = ('#### Jiskra {#Spark_spark}\n[_metadata_:spell_level]:- "0"\n[_metadata_:range]:- "18 m"\n\n'
          "**Dosah:** 18 m\n\n<<<\n\n<!-- style:sidebar -->\n> **Rámeček** \\\n> text\n")

    def test_ok(self):
        self.assertEqual(pairs.compare(self.SRC, self.OK, "Spark.md", "Spark.md"), [])

    def test_metadata_value_change_is_error(self):
        bad = self.OK.replace('spell_level]:- "0"', 'spell_level]:- "1"')
        self.assertIn("PAIR-METADATA", codes(pairs.compare(self.SRC, bad, "Spark.md", "Spark.md")))

    def test_lost_page_break_or_sidebar_is_error(self):
        bad = self.OK.replace("<<<\n", "").replace("<!-- style:sidebar -->\n", "")
        self.assertEqual(codes(pairs.compare(self.SRC, bad, "Spark.md", "Spark.md")), ["PAIR-MARKERS"])

    def test_lost_statblock_label_is_warning(self):
        bad = self.OK.replace("**Dosah:** 18 m", "Dosah 18 m")
        got = pairs.compare(self.SRC, bad, "Spark.md", "Spark.md")
        self.assertEqual([(i.code, i.severity) for i in got], [("PAIR-LABELS", "warning")])


class MetricUnitsTest(unittest.TestCase):
    # D-05 (owner decision 2026-11-24): Czech text uses metric units with the game
    # convention 5 ft = 1,5 m, 1 mile = 1,5 km, 1 lb = 0,5 kg, 1 inch = 2,5 cm, 1 gallon = 4 l.
    SRC = "# Range\n\nRange 30 feet, a 20-foot cube, up to 1 mile away, weighs 500 pounds (2 lb each).\n"

    def test_converted_quantities_pass(self):
        ok = "# Dosah {#Range_range}\n\nDosah 9 m, krychle o hraně 6 m, až 1,5 km daleko, váží 250 kg (1 kg za kus).\n"
        self.assertEqual(pairs.compare(self.SRC, ok, "Range.md", "Range.md"), [])

    def test_unconverted_or_wrong_quantity_is_error(self):
        kept_feet = "# Dosah {#Range_range}\n\nDosah 30 stop, krychle o hraně 6 m, až 1,5 km daleko, váží 250 kg (1 kg za kus).\n"
        wrong = "# Dosah {#Range_range}\n\nDosah 30 m, krychle o hraně 6 m, až 1,5 km daleko, váží 250 kg (1 kg za kus).\n"
        self.assertIn("PAIR-UNITS", codes(pairs.compare(self.SRC, kept_feet, "Range.md", "Range.md")))
        self.assertEqual(codes(pairs.compare(self.SRC, wrong, "Range.md", "Range.md")), ["PAIR-UNITS"])


class UnitKindsTest(unittest.TestCase):
    """Three kinds of quantities (owner feedback 2026-11-26 on D-05)."""

    def test_physical_conversion_is_accepted_as_info(self):
        # real-world size: 5 feet tall -> 152 cm (5 x 0.3048 m), not the game 1,5 m
        src = "# Hero\n\nShe stands 5 feet tall.\n"
        tgt = "# Hrdinka {#Hero_hero}\n\nMěří 152 cm.\n"
        self.assertEqual([(i.code, i.severity) for i in pairs.compare(src, tgt, "Hero.md", "Hero.md")], [("PAIR-UNITS-PHYSICAL", "info")])

    def test_marked_approximate_rendering_is_accepted(self):
        src = "# Road\n\nThe tower is about 1 mile away.\n"
        marked = "# Cesta {#Road_road}\n\nVěž je asi kilometr a půl daleko. <!-- l10n:approx 1 mile -->\n"
        unmarked = "# Cesta {#Road_road}\n\nVěž je asi kilometr a půl daleko.\n"
        self.assertEqual(pairs.compare(src, marked, "Road.md", "Road.md"), [])
        self.assertEqual(codes(pairs.compare(src, unmarked, "Road.md", "Road.md")), ["PAIR-UNITS"])

    def test_approx_marker_must_name_a_real_source_quantity(self):
        src = "# Road\n\nThe tower is about 1 mile away.\n"
        wrong = "# Cesta {#Road_road}\n\nVěž je asi kilometr a půl daleko. <!-- l10n:approx 2 miles -->\n"
        self.assertIn("PAIR-UNITS", codes(pairs.compare(src, wrong, "Road.md", "Road.md")))

    def test_metadata_values_are_localized_with_game_convention(self):
        # like upstream de-DE: [_metadata_:range]:- "9 m" for "30 feet"
        src = '#### Spark\n[_metadata_:range]:- "30 feet"\n[_metadata_:spell_level]:- "1"\n'
        ok = '#### Jiskra {#Spark_spark}\n[_metadata_:range]:- "9 m"\n[_metadata_:spell_level]:- "1"\n'
        kept = '#### Jiskra {#Spark_spark}\n[_metadata_:range]:- "30 feet"\n[_metadata_:spell_level]:- "1"\n'
        self.assertEqual(pairs.compare(src, ok, "Spark.md", "Spark.md"), [])
        self.assertEqual(codes(pairs.compare(src, kept, "Spark.md", "Spark.md")), ["PAIR-METADATA"])


if __name__ == "__main__":
    unittest.main()
