"""Early Best Picture forecasts using pre-ceremony Golden Globe nominations."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
FEATURES = ["total", "drama", "comedy", "director", "screenplay", "lead", "support", "score", "song", "animated", "foreign", "boxoffice"]

def load_data():
    a = pd.read_csv(ROOT / "awards-db.csv", dtype=str, keep_default_na=False)
    a = a[(a.award == "Golden Globes") & (a.scope == "main") & (a.work_type == "film") & (a.imdb != "")].copy()
    a["year"] = pd.to_numeric(a.ceremony_year)
    a = a[a.year.between(1990, 2027)].drop_duplicates(subset=["year", "imdb", "category", "nominees", "detail"])
    c = a.category.str.lower()
    a["total"] = 1
    a["drama"] = (c.str.startswith("best motion picture") & c.str.contains("drama")).astype(int)
    a["comedy"] = (c.str.startswith("best motion picture") & c.str.contains("comedy")).astype(int)
    a["director"] = c.str.startswith("best director").astype(int)
    a["screenplay"] = c.str.startswith("best screenplay").astype(int)
    a["support"] = c.str.startswith("best supporting").astype(int)
    a["lead"] = (c.str.startswith("best actor in a motion picture") | c.str.startswith("best actress in a motion picture")).astype(int)
    a["score"] = c.str.startswith("best original score").astype(int)
    a["song"] = c.str.startswith("best original song").astype(int)
    a["animated"] = c.str.startswith("best animated").astype(int)
    a["boxoffice"] = c.str.startswith("cinematic and box office").astype(int)
    a["foreign"] = (c.str.startswith("best motion picture") & c.str.contains("non-english")).astype(int)
    features = a.groupby(["year", "imdb"], as_index=False)[FEATURES].sum()
    names = a.groupby(["year", "imdb"], as_index=False).film.first()
    features = features.merge(names, on=["year", "imdb"], validate="one_to_one")
    o = pd.read_csv(ROOT / "oscars.csv", sep="\t", dtype=str, keep_default_na=False)
    winners = o[(o.CanonicalCategory == "BEST PICTURE") & (o.Winner == "True")].copy()
    winners["year"] = pd.to_numeric(winners.Ceremony) + 1928
    winners = winners[winners.year.between(1990, 2026)][["year", "Film", "FilmId"]]
    assert winners.year.is_unique and len(winners) == 37, "Missing or duplicate Best Picture winners"
    features["winner"] = features.imdb.eq(features.year.map(winners.set_index("year").FilmId)).astype(int)
    return features, winners

def rank(method, train, test):
    if method == "count":
        return test.assign(model_score=test.total).sort_values(["model_score", "film"], ascending=[False, True])
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")) if method == "logistic" else RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=1)
    model.fit(train[FEATURES], train.winner)
    return test.assign(model_score=model.predict_proba(test[FEATURES])[:, 1]).sort_values(["model_score", "film"], ascending=[False, True])

def backtest(features, winners):
    rows = []
    for year in range(2011, 2027):
        train = features[features.year < year]
        test = features[features.year == year]
        assert not test.empty and train.winner.sum() > 0, f"Coverage missing for {year}"
        actual = winners.set_index("year").loc[year]
        for method in ("count", "logistic", "forest"):
            ranked = rank(method, train, test).reset_index(drop=True)
            positions = np.flatnonzero(ranked.imdb.to_numpy() == actual.FilmId)
            pos = int(positions[0]) + 1 if len(positions) else None
            rows.append(dict(year=year, method=method, pick=ranked.iloc[0].film, actual=actual.Film, in_pool=pos is not None, actual_rank=pos, hit=int(pos == 1), top3=int(pos is not None and pos <= 3)))
    return pd.DataFrame(rows)

def main():
    features, winners = load_data()
    results = backtest(features, winners)
    results.to_csv(ROOT / "hindcasts.csv", index=False)
    validation = results[results.year <= 2020]
    metrics = validation.groupby("method")[["hit", "top3"]].sum()
    selected = max(("logistic", "forest"), key=lambda m: (metrics.loc[m, "hit"], metrics.loc[m, "top3"], m == "logistic"))
    summary = results.assign(period=np.where(results.year <= 2020, "validation", "holdout")).groupby(["period", "method"]).agg(years=("hit", "size"), top1=("hit", "sum"), top3=("top3", "sum"), in_pool=("in_pool", "sum"))
    summary.to_csv(ROOT / "metrics.csv")
    train = features[features.year.between(1990, 2026)]
    future = features[features.year == 2027]
    assert not future.empty, "No 2027 Globe nominations found"
    forecast = rank(selected, train, future)[["film", "imdb", "model_score"] + FEATURES]
    forecast.to_csv(ROOT / "forecast_2027.csv", index=False)
    hashes = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in ("awards-db.csv", "oscars.csv")}
    (ROOT / "run_metadata.json").write_text(json.dumps({"selected_model": selected, "input_sha256": hashes}, indent=2), encoding="utf-8")
    print("Validation and holdout (counts):\n", summary.to_string())
    print("\nSelected by validation:", selected)
    recent = results[(results.year >= 2021) & (results.method == selected)]
    print("\nRecent hindcasts:\n", recent[["year", "pick", "actual", "in_pool", "actual_rank", "hit"]].to_string(index=False))
    print("\n2027 ranking (scores are not calibrated probabilities):\n", forecast[["film", "model_score"]].head(10).to_string(index=False))

if __name__ == "__main__":
    main()
