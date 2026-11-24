import unittest

from free5e_l10n import qa

PDFFONTS = """name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
7241eb+AtkinsonHyperlegibleNext-B    TrueType          WinAnsi          yes no  yes      8  0
Helvetica                            Type 1            WinAnsi          no  no  no      12  0
"""


class PdfFontsTest(unittest.TestCase):
    def test_parse_and_flag_unembedded_fonts(self):
        fonts = qa.parse_pdffonts(PDFFONTS)
        self.assertEqual([f["name"] for f in fonts], ["AtkinsonHyperlegibleNext-B", "Helvetica"])
        self.assertEqual([f["embedded"] for f in fonts], [True, False])
        self.assertEqual(qa.unembedded(fonts), ["Helvetica"])


BBOX = """<doc>
  <page width="595.000000" height="842.000000">
    <word xMin="50.0" yMin="40.0" xMax="120.0" yMax="60.0">Příliš</word>
    <word xMin="560.0" yMin="80.0" xMax="610.5" yMax="95.0">nejneobhospodařovávatelnějšími</word>
  </page>
  <page width="595.000000" height="842.000000">
    <word xMin="-3.0" yMin="10.0" xMax="20.0" yMax="20.0">x</word>
  </page>
</doc>"""


class OverflowTest(unittest.TestCase):
    def test_words_outside_page_box_are_reported(self):
        out = qa.words_outside_page(BBOX)
        self.assertEqual([(o["page"], o["word"]) for o in out], [(1, "nejneobhospodařovávatelnějšími"), (2, "x")])


class HtmlTest(unittest.TestCase):
    def test_html_report_finds_toc_broken_anchors_missing_assets_and_external_fonts(self):
        import tempfile
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        (d / "img").mkdir()
        (d / "img/a.png").write_bytes(b"x")
        html = """<html><head><style>@import url(//fonts.googleapis.com/css?family=Roboto);
@font-face{font-family:A;src:url("./fonts/a.woff2") format("woff2")}</style></head>
<body><div id="toc"><a href="#s1">S1</a><a href="#nope">X</a></div>
<h2 id="s1">S1</h2><img src="img/a.png"><img src="img/missing.png"><a href="https://example.org">e</a></body></html>"""
        (d / "b.html").write_text(html)
        r = qa.html_report(d / "b.html")
        self.assertTrue(r["has_toc"])
        self.assertEqual(r["broken_fragments"], ["nope"])
        self.assertEqual(r["missing_local_refs"], ["img/missing.png"])
        self.assertEqual(r["external_resources"], ["//fonts.googleapis.com/css?family=Roboto"])
        self.assertEqual(r["missing_font_files"], ["./fonts/a.woff2"])
        self.assertEqual(r["external_links"], 1)


class ExpectedStringsTest(unittest.TestCase):
    def test_bug_expected_word_must_not_match_inside_longer_word(self):
        # Bug: QA reported toc-title "Obsah" as present because the text contained "Obsahuje".
        text = "Rámeček ověřuje převod. Obsahuje diakritiku.\n"
        self.assertEqual(qa.missing_expected(text, ["Obsah", "Rámeček ověřuje"]), ["Obsah"])
        self.assertEqual(qa.missing_expected("1 Obsah\n", ["Obsah"]), [])


class AutoIdOracleTest(unittest.TestCase):
    def test_heading_ids_are_read_from_generated_asciidoc(self):
        adoc = "[appendix]\n[#Conditions_conditions]\n== Conditions\n\n[#Conditions_prone.role]\n=== Prone\n\n[id=A_b.c]\n=== X\n\ntext [#not_heading]\n"
        self.assertEqual(qa.adoc_heading_ids(adoc), ["Conditions_conditions", "Conditions_prone", "A_b.c"])

    def test_bug_discrete_heading_ids_are_read(self):
        # Bug: oracle missed "[discrete#id]" (kramdoc marks headings that skip a level as discrete).
        self.assertEqual(qa.adoc_heading_ids("[discrete#Pravidla_x]\n==== X\n"), ["Pravidla_x"])


if __name__ == "__main__":
    unittest.main()
