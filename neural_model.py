"""Tiny ballot-normalized neural network, an exploratory comparison to conditional logit."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp

WIDTH = 4
SEED = 42
PENALTIES = (0.1, 1.0, 10.0)

def unpack(theta, d):
    return theta[:d*WIDTH].reshape(d, WIDTH), theta[d*WIDTH:d*WIDTH+WIDTH], theta[-WIDTH:]

def fit(train, columns, penalty):
    assert train.groupby("year").winner.sum().eq(1).all()
    mean = train[columns].mean().to_numpy(float)
    scale = train[columns].std(ddof=0).replace(0, 1).to_numpy(float)
    groups = [((g[columns].to_numpy(float)-mean)/scale, g.winner.to_numpy(float)) for _,g in train.groupby("year")]
    d = len(columns)
    def loss_grad(theta):
        W, b, v = unpack(theta, d)
        loss = penalty * float(theta @ theta) / 2
        gW = penalty * W.copy(); gb = penalty * b.copy(); gv = penalty * v.copy()
        for x, y in groups:
            h = np.tanh(x @ W + b)
            s = h @ v
            z = logsumexp(s)
            loss += z - float(y @ s)
            residual = np.exp(s-z) - y
            gv += h.T @ residual
            back = residual[:,None] * v[None,:] * (1-h*h)
            gW += x.T @ back
            gb += back.sum(axis=0)
        return loss, np.concatenate([gW.ravel(), gb, gv])
    rng = np.random.default_rng(SEED)
    init = rng.normal(0, 0.15, d*WIDTH+2*WIDTH)
    result = minimize(loss_grad, init, jac=True, method="L-BFGS-B", options={"maxiter":500,"ftol":1e-10})
    if not result.success:
        raise RuntimeError(result.message)
    return result.x, mean, scale

def predict(train, test, columns, penalty):
    theta, mean, scale = fit(train, columns, penalty)
    W,b,v = unpack(theta, len(columns))
    s = np.tanh((test[columns].to_numpy(float)-mean)/scale @ W+b) @ v
    p = np.exp(s-logsumexp(s))
    assert np.isfinite(p).all() and np.isclose(p.sum(),1)
    return p

def walk(data, years, columns, penalty):
    output=[]
    for year in years:
        train=data[data.year<year]
        test=data[data.year==year].sort_values("FilmId").copy()
        assert not train.empty and not test.empty and train.year.max()<year
        test["probability"]=predict(train,test,columns,penalty)
        output.append(test[["year","Film","FilmId","winner","probability"]])
    return pd.concat(output,ignore_index=True)

def evaluate(data, columns, score):
    validation={p:float(score(walk(data,range(2011,2021),columns,p)).log_loss.mean()) for p in PENALTIES}
    chosen=min(validation,key=validation.get)
    pred=walk(data,range(2021,2027),columns,chosen).assign(model="neural_small")
    yearly=score(pred).assign(model="neural_small")
    summary=yearly[["top1","top3","log_loss","brier"]].mean().to_dict()
    summary["model"]="neural_small"
    metadata={"architecture":[len(columns),WIDTH,1],"activation":"tanh","output":"per-ballot softmax","trainable_parameters":len(columns)*WIDTH+2*WIDTH,"seed":SEED,"validation_log_loss":validation,"penalty":chosen,"test_years":[2021,2026],"note":"Exploratory benchmark added after existing held-out results were known. Architecture fixed; penalty selected using 2011-2020 only. Not a fresh blind test."}
    return pred,yearly,summary,metadata
