# The Forecast — Best Picture research

**A project by Sanjay Rahul Mogilipuri.** Independent applied machine learning and probability research using Academy Award nominations to forecast Best Picture. This is a research prototype, not an official Academy or Cannes site.

**Live demo:** https://the-forecast-public.vercel.app/

## Research question

How well can information available before an Academy Awards ceremony distinguish the Best Picture winner from the other official nominees? The 2027 ballot opens only after the ten official nominees are announced on January 21, 2027. No final 2027 forecast has been published.

## Results (retrospective chronological evaluation)

| Model | Top 1 | Top 3 | Log loss ↓ | Brier ↓ |
|---|---:|---:|---:|---:|
| Uniform | 0/6 | 1/6 | 2.265 | 0.896 |
| Nomination count | 2/6 | 3/6 | 2.116 | 0.862 |
| Regularized conditional logistic regression | 3/6 | 5/6 | 1.855 | 0.788 |
| Small neural network (exploratory) | 3/6 | 5/6 | 1.861 | 0.796 |

Training uses the 1997–2026 historical nominee data, with walk-forward validation in 2011–2020 and six held-out ceremonies in 2021–2026. Each year's model fits only earlier ceremonies. The five features are nomination count, directing, editing, writing and acting nominations. The neural network uses five inputs, four tanh hidden units and a ballot-level softmax, with L2 regularization selected on 2011–2020 only. This model was added after the original holdout results were known, so its evaluation is exploratory, not a new blind test. Only six independent test ceremonies; the results are not definitive. Conditional logistic regression remains primary.

The web app includes historical results, a real-time inference lab using fitted 2026 model weights, model comparison, calibration, sensitivity and methodology. It does not claim calibrated chances before the official nominee ballot. Precursor-award value is an open research question; no unverified precursor is used as a model input.

## Run the model from the release ZIP

Extract the ZIP and open a terminal in its project folder. Python 3.11+ is sufficient for replaying the saved conditional logistic model; no packages or API keys are needed.

```sh
python run_model.py --year 2024
python run_model.py --year 2022
```

On Windows, use `py` in place of `python` if necessary. Choose a ceremony from 2021–2026. The script computes the weighted scores, ballot softmax, and ranking from saved fitted weights before revealing the winner. 

To refit either model on the included **prepared nominee dataset** (using only years preceding the chosen ceremony, with previously selected regularization):

```sh
python -m pip install -r requirements.txt
python run_model.py --year 2026 --refit
python run_model.py --year 2026 --refit --model neural
```

This reproduces model fitting from the published feature table, not raw-source reconstruction or a fresh hyperparameter search. See the Reproduction section for those steps. The 2027 official ballot is not yet available.

## Run the demo
- Node.js and npm: npm ci; npm run build; npm start.
- Visit http://127.0.0.1:3000. The saved research outputs are provided, so training data and API keys aren't needed to browse the demo.
- npm test checks the API and CSV parsing. python -B -m unittest -v checks public artifacts and the archive integrity logic; fixture-dependent model/audit tests skip if source files are absent.
- Hosted static preview uses the same research JSON, exported by node build_static.cjs. It serves precomputed outputs rather than training on a request; the model lab calculates real inference in the browser.

## Reproduction
The original upstream datasets and saved third-party pages are intentionally not redistributed in this public copy. Obtain oscars.csv from [DLu/oscar_data](https://github.com/DLu/oscar_data) and data/awards-db.csv from [fluzao/film-awards-db](https://github.com/fluzao/film-awards-db) (save the latter as awards-db.csv in the project root). Check the SHA-256 values against run_metadata.json; do not silently substitute a changed snapshot. The upstream datasets are BSD-2-Clause and MIT respectively; see THIRD_PARTY_NOTICES.txt. Some source records reference Academy/Wikipedia/IMDb material. Follow upstream source terms when obtaining them.
Install Python dependencies from requirements.txt, then run python nominee_model.py and python export_model_lab.py. predictor.py and export_early_model.py preserve an earlier exploratory Golden Globes-only methodology, not the active 2027 forecast. To reproduce source-specific audits, obtain the corresponding officially published pages named in SOURCE_AUDIT.md and save them at the indicated local paths. Do not publish these raw HTML files or copyrighted promotional artwork.

See DATA_DICTIONARY.md and SOURCE_AUDIT.md for provenance and limitations. Unlicensed promotional posters are excluded. The public site uses licensed Unsplash and Creative Commons photographs; see IMAGE_CREDITS.md.

## Status
Research demo complete for the current retrospective experiment. Official 2027 nominee forecast, independent precursor-feature validation, and eventual result scoring are pending. No endorsement by the Academy or Festival de Cannes.

## Historical replay
Select a held-out ceremony (2021–2026), click Predict, and inspect the score, softmax ranking and actual result. The exported weights are fitted only on ceremonies prior to the selected year; the browser performs genuine inference and checks the winner only after computing the ranking. It does not retrain on click. Reproduce via python export_historical_replay.py with the documented historical source dataset.

## License
Original project source code and documentation are MIT licensed. Third-party data and assets retain their respective licenses and notices; no rights to third-party imagery are implied.