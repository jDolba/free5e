import unittest

from free5e_l10n import repro


class CompareTest(unittest.TestCase):
    def test_compare_manifest_outputs(self):
        m1 = {"outputs": {"pdf": {"a.pdf": {"sha256": "1"}}, "html": {"a.html": {"sha256": "2"}, "assets": {"symlink": "/x"}}}}
        m2 = {"outputs": {"pdf": {"a.pdf": {"sha256": "9"}}, "html": {"a.html": {"sha256": "2"}, "assets": {"symlink": "/x"}}, "epub": {"a.epub": {"sha256": "3"}}}}
        r = repro.compare(m1, m2)
        self.assertEqual(r["identical"], ["html/a.html", "html/assets"])
        self.assertEqual(r["different"], ["pdf/a.pdf"])
        self.assertEqual(r["only_in_one"], ["epub/a.epub"])
        self.assertFalse(r["reproducible"])


if __name__ == "__main__":
    unittest.main()
