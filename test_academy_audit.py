from pathlib import Path as _FixturePath
import unittest
from nominee_model import build_data
if (_FixturePath(__file__).resolve().parent / "sources/academy/2026_browser.html").is_file():
    from sources.academy import audit_2026
@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["oscars.csv", "sources/academy/2026_browser.html"]), "External source fixtures are not bundled in the public release")
class AcademyAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_data()
    def test_snapshot_matches(self):
        audit_2026.check(self.data)
    def test_altered_count_rejected(self):
        data = self.data.copy()
        data.loc[(data.year == 2026) & (data.Film == "Sinners"), "nominations"] += 1
        with self.assertRaises(ValueError):
            audit_2026.check(data)
    def test_missing_nominee_rejected(self):
        data = self.data[~((self.data.year == 2026) & (self.data.Film == "F1"))]
        with self.assertRaises(ValueError):
            audit_2026.check(data)
    def test_known_ceremony_dates_are_metadata_only(self):
        d = self.data
        self.assertEqual(set(d.loc[d.year == 2026, "ceremony_date"]), {"2026-03-15"})
        self.assertTrue(d.loc[d.year == 2021, "ceremony_date_source"].str.contains("oscars.org").all())
        self.assertTrue(d.loc[d.year == 2020, "ceremony_date"].eq("").all())
        self.assertTrue(d.feature_available_date.eq("").all())
