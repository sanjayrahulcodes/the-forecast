"""Nominee-set conditional logit research pipeline; no precursor data without verified dates."""
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp
ROOT = Path(__file__).resolve().parent
FEATURES = ["nominations", "directing", "editing", "writing", "acting"]
def build_data():
    raw = pd.read_csv(ROOT / "oscars.csv", sep="\t", dtype=str, keep_default_na=False)
    raw["year"] = pd.to_numeric(raw.Ceremony) + 1928
    raw = raw[raw.year.between(1997, 2026)].copy()
    nominees = raw[raw.CanonicalCategory.eq("BEST PICTURE")][["year", "Film", "FilmId", "Winner"]].copy()
    nominees = nominees.drop_duplicates()
    nominees["winner"] = nominees.Winner.eq("True").astype(int)
    assert nominees.FilmId.ne("").all() and not nominees.duplicated(["year", "FilmId"]).any()
    assert nominees.groupby("year").winner.sum().eq(1).all()
    entries = raw[raw.FilmId.ne("")].drop_duplicates(["year", "FilmId", "CanonicalCategory", "Nominees", "Detail"]).copy()
    c = entries.CanonicalCategory.str.upper()
    entries["nominations"] = 1
    entries["directing"] = c.str.contains("DIRECTING", regex=False).astype(int)
    entries["editing"] = c.str.contains("FILM EDITING", regex=False).astype(int)
    entries["writing"] = c.str.contains("WRITING", regex=False).astype(int)
    entries["acting"] = ((entries.Class == "Acting") | c.str.contains("ACTOR", regex=False) | c.str.contains("ACTRESS", regex=False)).astype(int)
    counts = entries.groupby(["year", "FilmId"], as_index=False)[FEATURES].sum()
    data = nominees.merge(counts, on=["year", "FilmId"], validate="one_to_one")
    assert len(data) == len(nominees) and data[FEATURES].notna().all().all()
    dates = pd.read_csv(ROOT / "sources/academy/ceremony_dates.csv", dtype={"year": int}, keep_default_na=False)
    assert dates.year.is_unique and dates.ceremony_date.ne("").all() and dates.source_url.ne("").all()
    assert (pd.to_datetime(dates.ceremony_date).dt.year == dates.year).all()
    data = data.merge(dates.rename(columns={"source_url": "ceremony_date_source"}), on="year", how="left", validate="many_to_one")
    data[["ceremony_date", "ceremony_date_source"]] = data[["ceremony_date", "ceremony_date_source"]].fillna("")
    data["feature_available_date"] = ""
    data["date_status"] = np.where(data.ceremony_date.ne(""), "ceremony day checked; nomination availability unverified", "precise dates unverified")
    for f in ["pga", "dga", "sag", "bafta", "critics_choice", "golden_globes"]:
        data[f] = np.nan
    return data
def fit(train, columns, penalty):
    scale = train[columns].std(ddof=0).replace(0, 1).to_numpy()
    groups = [(g[columns].to_numpy(float) / scale, g.winner.to_numpy(float)) for _, g in train.groupby("year")]
    assert all(y.sum() == 1 for _, y in groups)
    def objective(beta):
        loss = penalty * np.dot(beta, beta) / 2
        for x, y in groups:
            scores = x @ beta
            loss += logsumexp(scores) - y @ scores
        return loss
    result = minimize(objective, np.zeros(len(columns)), method="BFGS")
    if not result.success:
        raise RuntimeError(result.message)
    return result.x, scale
def predict(train, test, columns, penalty):
    beta, scale = fit(train, columns, penalty)
    scores = test[columns].to_numpy(float) / scale @ beta
    probabilities = np.exp(scores - logsumexp(scores))
    assert np.isclose(probabilities.sum(), 1)
    return probabilities
def walk(data, years, columns, penalty):
    rows = []
    for year in years:
        train = data[data.year < year]
        test = data[data.year == year].sort_values("FilmId").copy()
        assert not train.empty and not test.empty and train.year.max() < year
        test["probability"] = predict(train, test, columns, penalty) if columns else 1 / len(test)
        rows.append(test[["year", "Film", "FilmId", "winner", "probability"]])
    return pd.concat(rows, ignore_index=True)
def score(pred):
    out = []
    for year, g in pred.groupby("year"):
        g = g.sort_values(["probability", "FilmId"], ascending=[False, True]).reset_index(drop=True)
        rank = int(np.flatnonzero(g.winner.to_numpy())[0]) + 1
        p = float(g.loc[g.winner.eq(1), "probability"].iloc[0])
        out.append(dict(year=int(year), pick=g.Film.iloc[0], actual=g.loc[g.winner.eq(1), "Film"].iloc[0], rank=rank, top1=int(rank == 1), top3=int(rank <= 3), log_loss=-np.log(p), brier=float(((g.probability-g.winner)**2).sum())))
    return pd.DataFrame(out)
def main():
    data = build_data()
    output = ROOT / "research"
    output.mkdir(exist_ok=True)
    data.to_csv(output / "nominees.csv", index=False)
    penalties = [0.1, 1.0, 10.0]
    validation = {p: float(score(walk(data, range(2011, 2021), FEATURES, p)).log_loss.mean()) for p in penalties}
    chosen = min(validation, key=validation.get)
    models = {"uniform": [], "nomination_count": ["nominations"], "academy_multi": FEATURES}
    models.update({f"without_{f}": [x for x in FEATURES if x != f] for f in FEATURES})
    summaries, predictions, year_scores = [], [], []
    for name, columns in models.items():
        pred = walk(data, range(2021, 2027), columns, chosen).assign(model=name)
        yearly = score(pred).assign(model=name)
        predictions.append(pred)
        year_scores.append(yearly)
        metrics = yearly[["top1", "top3", "log_loss", "brier"]].mean().to_dict()
        metrics["model"] = name
        summaries.append(metrics)
    from neural_model import evaluate as evaluate_neural
    neural_pred, neural_years, neural_summary, neural_metadata = evaluate_neural(data, FEATURES, score)
    predictions.append(neural_pred)
    year_scores.append(neural_years)
    summaries.append(neural_summary)
    pd.concat(predictions).to_csv(output / "heldout_probabilities.csv", index=False)
    pd.concat(year_scores).to_csv(output / "heldout_years.csv", index=False)
    pd.DataFrame(summaries).to_csv(output / "comparison.csv", index=False)
    full = predictions[2].copy()
    full["bin"] = pd.cut(full.probability, [0, .1, .2, .4, .6, 1], include_lowest=True)
    full.groupby("bin", observed=True).agg(n=("winner", "size"), predicted=("probability", "mean"), observed=("winner", "mean")).to_csv(output / "calibration.csv")
    hits = year_scores[2].top1.to_numpy()
    rng = np.random.default_rng(42)
    boot = rng.choice(hits, (10000, len(hits)), replace=True).mean(axis=1)
    beta, scale = fit(data[data.year < 2026], FEATURES, chosen)
    (output / "scenario_2026.json").write_text(json.dumps(dict(zip(FEATURES, (beta / scale).tolist())), indent=2), encoding="utf-8")
    metadata = {"validation_log_loss": validation, "penalty": chosen, "test_years": [2021, 2026], "bootstrap_top1_95": np.quantile(boot, [.025, .975]).tolist(), "source_sha256": hashlib.sha256((ROOT / "oscars.csv").read_bytes()).hexdigest()}
    metadata["ceremony_dates_sha256"] = hashlib.sha256((ROOT / "sources/academy/ceremony_dates.csv").read_bytes()).hexdigest()
    metadata["neural_comparison"] = neural_metadata
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(pd.DataFrame(summaries).to_string(index=False))
    print("Validation", validation, "chosen", chosen)
if __name__ == "__main__":
    main()


