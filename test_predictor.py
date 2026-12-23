from pathlib import Path as _FixturePath
import unittest
from unittest.mock import patch
import pandas as pd
from predictor import FEATURES, backtest, load_data, rank

@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["oscars.csv", "awards-db.csv", "forecast_2027.csv"]), "External source fixtures are not bundled in the public release")
class PredictorTests(unittest.TestCase):
    def test_count_ties_and_feature_preservation(self):
        frame = pd.DataFrame({"film": ["Z", "A", "B"], "total": [2, 2, 1], "score": [9, 8, 7]})
        ranked = rank("count", None, frame)
        self.assertEqual(ranked.film.tolist(), ["A", "Z", "B"])
        self.assertEqual(ranked.score.tolist(), [8, 9, 7])
        self.assertEqual(ranked.model_score.tolist(), [2, 2, 1])
    def test_snapshot_invariants(self):
        features, winners = load_data()
        self.assertEqual(len(winners), 37)
        self.assertTrue(winners.year.is_unique)
        self.assertFalse(features.duplicated(["year", "imdb"]).any())
        self.assertTrue((features[FEATURES] >= 0).all().all())
        self.assertGreater(len(features[features.year == 2027]), 0)
        self.assertTrue((features[features.year == 2027].winner == 0).all())
    def test_chronology_and_out_of_pool_misses(self):
        years = list(range(2011, 2027))
        features = pd.DataFrame({"year": [2010] + years, "imdb": ["tt_c"] * 17, "film": ["Candidate"] * 17, "winner": [1] + [0] * 16})
        winners = pd.DataFrame({"year": years, "Film": ["Winner"] * 16, "FilmId": ["tt_w"] * 16})
        def fake_rank(method, train, test):
            self.assertLess(train.year.max(), test.year.iloc[0])
            return test
        with patch("predictor.rank", side_effect=fake_rank):
            results = backtest(features, winners)
        self.assertEqual(len(results), 48)
        self.assertFalse(results.in_pool.any())
        self.assertTrue((results.hit == 0).all())
        self.assertTrue(results.actual_rank.isna().all())
                