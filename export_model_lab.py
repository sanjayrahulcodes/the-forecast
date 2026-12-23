"""Export the exact fitted 2026 models for a local, reproducible inference demo."""
import json
import numpy as np
import pandas as pd
import nominee_model as model
import neural_model as neural
from scipy.special import logsumexp
data=model.build_data()
meta=json.loads((model.ROOT/"research/metadata.json").read_text())
train=data[data.year<2026]
ballot=data[data.year==2026].sort_values("FilmId")
cols=model.FEATURES
beta,scale=model.fit(train,cols,meta["penalty"])
theta,mean,nscale=neural.fit(train,cols,meta["neural_comparison"]["penalty"])
W,b,v=neural.unpack(theta,len(cols))
x=ballot[cols].to_numpy(float)
l=x/scale@beta
n=np.tanh((x-mean)/nscale@W+b)@v
stored=pd.read_csv(model.ROOT/"research/heldout_probabilities.csv").query("year == 2026")
for name,s in [("academy_multi",l),("neural_small",n)]:
    exp=stored[stored.model==name].sort_values("FilmId")
    assert exp.FilmId.tolist()==ballot.FilmId.tolist()
    np.testing.assert_allclose(np.exp(s-logsumexp(s)),exp.probability,atol=1e-9)
out={"year":2026,"trained_through":2025,"features":cols,"logit":{"weights":(beta/scale).tolist()},"neural":{"mean":mean.tolist(),"scale":nscale.tolist(),"W":W.tolist(),"b":b.tolist(),"v":v.tolist()},"nominees":[{"film":r.Film,"id":r.FilmId,"x":[int(r[c]) for c in cols],"winner":bool(r.winner)} for _,r in ballot.iterrows()]}
(model.ROOT/"public/model-lab.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print("Verified both exported models reproduce all 2026 ballot probabilities.")
