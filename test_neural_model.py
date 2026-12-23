from pathlib import Path as _FixturePath
import unittest
import numpy as np
import nominee_model as model
import neural_model as neural

@unittest.skipUnless(all((_FixturePath(__file__).resolve().parent / f).is_file() for f in ["oscars.csv"]), "External source fixtures are not bundled in the public release")
class NeuralComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=model.build_data()
    def test_ballot_probabilities(self):
        p=neural.walk(self.data,[2021,2022],model.FEATURES,1.0)
        self.assertTrue(np.allclose(p.groupby("year").probability.sum(),1))
        self.assertTrue((p.probability>0).all())
    def test_future_labels_do_not_affect_predictions(self):
        a=neural.walk(self.data,[2021],model.FEATURES,1.0)
        altered=self.data.copy()
        altered.loc[altered.year>=2021,"winner"]=0
        b=neural.walk(altered,[2021],model.FEATURES,1.0)
        np.testing.assert_allclose(a.probability,b.probability)
