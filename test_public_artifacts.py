import csv, json, math, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class PublicArtifactTests(unittest.TestCase):
    def test_probability_sums(self):
        with (ROOT/"research/heldout_probabilities.csv").open(encoding="utf-8") as f:
            groups={}
            for r in csv.DictReader(f):
                key=(r["year"],r["model"])
                groups.setdefault(key,[]).append(float(r["probability"]))
            for v in groups.values(): self.assertAlmostEqual(sum(v),1.0,places=8)
    def test_models_available(self):
        with (ROOT/"research/comparison.csv").open(encoding="utf-8") as f:
            r={x["model"]:x for x in csv.DictReader(f)}
        self.assertIn("academy_multi",r)
        self.assertIn("neural_small",r)
        self.assertEqual(float(r["academy_multi"]["top1"]),0.5)
    def test_exported_2026_model_matches_results(self):
        d=json.loads((ROOT/"public/model-lab.json").read_text())
        def dot(a,b):return sum(x*y for x,y in zip(a,b))
        def neural(x):
            p=d["neural"]
            h=[math.tanh(b+sum((v-p["mean"][i])/p["scale"][i]*p["W"][i][j] for i,v in enumerate(x))) for j,b in enumerate(p["b"])]
            return dot(h,p["v"])
        with (ROOT/"research/heldout_probabilities.csv").open(encoding="utf-8") as f:
            scores={(r["model"],r["FilmId"]):float(r["probability"]) for r in csv.DictReader(f) if r["year"]=="2026"}
        for name,func in [("academy_multi",lambda x:dot(x,d["logit"]["weights"])),("neural_small",neural)]:
            values=[func(f["x"]) for f in d["nominees"]]; m=max(values); ex=[math.exp(x-m) for x in values]
            for f,p in zip(d["nominees"],ex):self.assertAlmostEqual(p/sum(ex),scores[(name,f["id"])],places=8)
