from pathlib import Path as _FixturePath
import unittest
import numpy as np
import nominee_model as model

@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["oscars.csv"]), "External source fixtures are not bundled in the public release")
class NomineePipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = model.build_data()
    def test_nominee_sets(self):
        d = self.data
        self.assertEqual(d.year.nunique(), 30)
        self.assertFalse(d.duplicated(["year", "FilmId"]).any())
        self.assertTrue((d.groupby("year").winner.sum() == 1).all())
        self.assertTrue(d[["pga", "dga", "sag", "bafta", "critics_choice", "golden_globes"]].isna().all().all())
    def test_probabilities_sum_to_one(self):
        p = model.walk(self.data, [2021, 2022], model.FEATURES, 1.0)
        self.assertTrue(np.allclose(p.groupby("year").probability.sum(), 1))
    def test_no_future_labels_used(self):
        d = self.data.copy()
        a = model.walk(d, [2021], model.FEATURES, 1.0)
        d.loc[d.year >= 2021, "winner"] = 0
        b = model.walk(d, [2021], model.FEATURES, 1.0)
        np.testing.assert_allclose(a.probability, b.probability)
