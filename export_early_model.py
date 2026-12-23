"""Export and independently verify the selected early classifier."""
import hashlib,json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import predictor as p
meta=json.loads((p.ROOT/"run_metadata.json").read_text())
assert meta["selected_model"]=="logistic"
for name,expected in meta["input_sha256"].items():
    assert hashlib.sha256((p.ROOT/name).read_bytes()).hexdigest()==expected
features,_=p.load_data()
train=features[features.year.between(1990,2026)]
future=features[features.year==2027]
m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,class_weight="balanced"))
m.fit(train[p.FEATURES],train.winner)
scaler,clf=m.steps[0][1],m.steps[1][1]
scored=future.assign(model_score=m.predict_proba(future[p.FEATURES])[:,1]).sort_values(["model_score","film"],ascending=[False,True])
saved=pd.read_csv(p.ROOT/"forecast_2027.csv")
assert scored.imdb.tolist()==saved.imdb.tolist()
np.testing.assert_allclose(scored.model_score,saved.model_score,atol=1e-9)
out={"trained_through":2026,"method":"Class-weighted logistic regression","features":p.FEATURES,"mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),"coef":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0]),"contenders":[{"film":row.film,"imdb":row.imdb,"x":[int(row[c]) for c in p.FEATURES]} for _,row in future.iterrows()]}
(p.ROOT/"public/early-model.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print("Verified exported model matches all",len(future),"saved ranks and scores.")
