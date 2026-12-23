from pathlib import Path as _FixturePath
import unittest
from pathlib import Path
from sources.fckg.extract_pga_leads import extract_leads

@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["sources/fckg/pga_nominations.ttl"]), "External source fixtures are not bundled in the public release")
class PgaLeadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = Path("sources/fckg/pga_nominations.ttl").read_text(encoding="utf-8")
        cls.block = next(x for x in cls.text.split("\n\n") if 'msh:yearFilm "2014"' in x and "msh:winner true" in x)
        cls.block = next(x for x in cls.text.split("\n\n") if "msh:Nomination_pga_2014_best_theatrical_motion_picture_birdman_" in x and "msh:winner true" in x)
    def test_duplicate_film_key_is_visible(self):
        rows = extract_leads(self.text)
        dup = [r for r in rows if r["same_film_year_records"] > 1]
        self.assertEqual(len(dup), 2)
        self.assertEqual({r["film_year"] for r in dup}, {2014})
        self.assertEqual(len({r["nomination_uri"] for r in dup}), 2)
        self.assertEqual(len({r["film_uri"] for r in dup}), 1)

    def test_duplicate_nomination_uri_fails(self):
        with self.assertRaises(ValueError):
            extract_leads(self.block + "\n\n" + self.block)

    def test_missing_year_fails(self):
        with self.assertRaises(ValueError):
            extract_leads(self.block.replace("msh:yearFilm", "msh:missingYear"))
