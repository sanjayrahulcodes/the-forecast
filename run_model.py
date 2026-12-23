"""Run the published Best Picture model locally, without a server."""
import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def replay(year):
    data = json.loads((ROOT / "public/historical-replay.json").read_text(encoding="utf-8"))
    fold = next(f for f in data["years"] if f["year"] == year)
    assert fold["train_through"] < year
    scores = [sum(v * w for v, w in zip(f["x"], fold["weights"])) for f in fold["ballot"]]
    exp = [math.exp(s - max(scores)) for s in scores]
    return [(f["film"], f["id"], p / sum(exp)) for f, p in zip(fold["ballot"], exp)], fold["actual_id"]

def refit(year, model):
    import pandas as pd
    from nominee_model import FEATURES, predict
    from neural_model import predict as neural_predict
    data = pd.read_csv(ROOT / "research/nominees.csv")
    meta = json.loads((ROOT / "research/metadata.json").read_text(encoding="utf-8"))
    train = data[data.year < year]
    test = data[data.year == year].sort_values("FilmId")
    assert train.year.max() < year and test.winner.sum() == 1
    if model == "neural":
        p = neural_predict(train, test, FEATURES, meta["neural_comparison"]["penalty"])
    else:
        p = predict(train, test, FEATURES, meta["penalty"])
    return list(zip(test.Film, test.FilmId, p)), test.loc[test.winner.eq(1), "FilmId"].iloc[0]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, choices=range(2021, 2027), default=2026)
    parser.add_argument("--refit", action="store_true", help="Refit using only earlier ceremonies (requires requirements.txt).")
    parser.add_argument("--model", choices=["logit", "neural"], default="logit")
    args = parser.parse_args()
    if args.model == "neural" and not args.refit:
        parser.error("Use --refit with --model neural.")
    rows, actual_id = refit(args.year, args.model) if args.refit else replay(args.year)
    rows.sort(key=lambda row: (-row[2], row[1]))
    print(f"Best Picture {args.year}: {args.model}; {'refitted' if args.refit else 'saved weights'}")
    print(f"Training cutoff: {args.year - 1}")
    for rank, (film, _, p) in enumerate(rows, 1):
        print(f"{rank:2}. {film}: {p:.2%}")
    rank = next(i for i, r in enumerate(rows, 1) if r[1] == actual_id)
    print(f"Actual winner: {rows[rank - 1][0]} (rank {rank})")
    print("Correct" if rank == 1 else "Missed")

if __name__ == "__main__":
    main()
