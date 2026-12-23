"""Export the six held-out conditional-logit fits for interactive historical replay."""
import json
import numpy as np
import pandas as pd
from scipy.special import logsumexp
import nominee_model as model
data=model.build_data()
meta=json.loads((model.ROOT/"research/metadata.json").read_text())
stored=pd.read_csv(model.ROOT/"research/heldout_probabilities.csv")
out={"features":model.FEATURES,"years":[]}
for year in range(2021,2027):
    train=data[data.year<year]
    ballot=data[data.year==year].sort_values("FilmId")
    beta,scale=model.fit(train,model.FEATURES,meta["penalty"])
    weights=beta/scale
    scores=ballot[model.FEATURES].to_numpy(float)@weights
    expected=stored[(stored.year==year)&(stored.model=="academy_multi")].sort_values("FilmId")
    assert ballot.FilmId.tolist()==expected.FilmId.tolist()
    np.testing.assert_allclose(np.exp(scores-logsumexp(scores)),expected.probability,atol=1e-9)
    out["years"].append({"year":year,"train_from":int(train.year.min()),"train_through":int(train.year.max()),"training_ceremonies":int(train.year.nunique()),"weights":weights.tolist(),"ballot":[{"film":r.Film,"id":r.FilmId,"x":[int(r[c]) for c in model.FEATURES]} for _,r in ballot.iterrows()],"actual_id":ballot.loc[ballot.winner.eq(1),"FilmId"].iloc[0]})
(model.ROOT/"public/historical-replay.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print("Verified all six replay models reproduce their held-out probabilities.")
