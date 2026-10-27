# Parking Space Occupancy Prediction Using Machine Learning

Data Mining thesis (regression), BSCS 3A group project by Ezekiel Jairus Solitario and Jose Salvador Rentoria.
Predicts on-street parking occupancy rate (0–100%) per zone and time window from the
City of Melbourne On-street Car Parking Sensor Data 2019, using Random Forest and
Gradient Boosting regressors compared against simple baselines.

## Layout

```
config.yaml        scope, window size, split dates, seed
src/               pipeline stages (load, clean, occupancy, features, split, baselines, train, evaluate)
tests/             unit tests (pytest)
data/processed/    generated subsets / feature tables (not committed)
reports/           generated summaries and figures
paper/paper.md     living IEEE-style paper, updated as work progresses
PROGRESS.md        progress report
```

## Setup

```powershell
git clone https://github.com/zekeyell/Parking-Occupancy.git
cd Parking-Occupancy
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item config.local.example.yaml config.local.yaml   # then set data.raw_zip
```

`config.local.yaml` is git-ignored and overrides `config.yaml` for your machine only.

## Team workflow

Group project (Ezekiel and Jose). Work is coordinated through `TASKS.md` (who does what) and
`HANDOFF.md` (dated session notes). Rules for both members and their Kiro agents are in
`.kiro/steering/project.md`: pull first, work on a `<member>/<task>` branch, open a PR, merge after review.

## Data

Download "On-street Car Parking Sensor Data - 2019" (CSV export) from
https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/information
The download is a zip (~717 MB; the CSV inside is ~7.45 GB). Do not unzip it; set
`data.raw_zip` in your `config.local.yaml` to its path. The pipeline streams the CSV from the zip.

## Running

```powershell
python -m src.load          # FR-1: schema summary -> reports/schema_summary.md
python -m src.clean extract # FR-2/3: scope extract + profile (raw zip, ~7 min on 16 GB RAM)
python -m src.clean clean   # FR-2: cleaning rules R1-R9 -> data/processed/clean.parquet
python -m src.occupancy     # FR-4: occupancy per zone and hour -> data/shared/occupancy.parquet
python -m src.eda           # T5: EDA figures -> reports/figures/ + reports/eda_summary.md
python -m src.features      # FR-5: data/shared/occupancy.parquet -> features + reports/data_dictionary.md
python -m src.baselines     # FR-6/7: time-based split + baselines -> reports/baselines.md
python -m src.train         # FR-8: tune RF + GB + linear regression on validation -> models/*.joblib (compressed) + reports/train_summary.md
python -m src.train --horizon 24   # T11: next-day comparison -> models/*_h24.joblib + reports/train_summary_h24.md
python -m src.evaluate      # T9: test-set results -> reports/evaluation.md + reports/figures/fig_eval_*.png
python -m tools.export_paper --pdf   # T17: paper/paper.md -> paper/paper_ieee.docx (+ .pdf and page count via Word)
python -m tools.make_slides          # T18: presentation/slides.pptx (speaker notes included)
python -m src.evaluate      # FR-9..12: test-set scores, importance, figures -> reports/evaluation.md + reports/figures/fig_eval_*
python -m src.demo_data     # T12: GB + LR models and test-period rows -> app/ (git-ignored); --out <demo repo clone> for deployment
streamlit run app/app.py    # T12: demo in the browser (http://localhost:8501)
pytest                      # unit tests
```

## Dataset schema (FR-1)

Real column names, recorded from the raw file:

| Column | Notes |
|---|---|
| DeviceId | sensor device ID |
| ArrivalTime | start of status period, `MM/DD/YYYY hh:mm:ss AM/PM`, local time |
| DepartureTime | end of status period, same format |
| DurationMinutes | integer minutes |
| StreetMarker | bay marker painted on street |
| SignPlateID, Sign | parking restriction sign |
| AreaName | precinct name (candidate "zone") |
| StreetId, StreetName | street |
| BetweenStreet1ID/1, BetweenStreet2ID/2 | cross streets bounding the segment |
| SideOfStreet, SideOfStreetCode, SideName | side of street |
| BayId | parking bay ID |
| InViolation | true/false |
| VehiclePresent | true/false: whether a vehicle occupied the bay during the period |

Statistics (row count, date range, nulls) are in `reports/schema_summary.md`.

## Deliverables (CS333 hand-in)

The course asks for the dataset, the model, the source code, and the IEEE paper.

- Source code: this repository.
- Dataset: the raw file is too large for git. Download it from the [City of Melbourne Open Data portal](https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/information) (717 MB zip). The processed tables are attached to the GitHub Release: `occupancy.parquet` (FR-4, 2 MB) and `features.parquet` (FR-5, 4 MB).
- Model: `models/*.joblib` (git-ignored), attached to the GitHub Release as `models.zip` (about 22 MB). Rebuild with `python -m src.features` then `python -m src.train` (about 10 minutes). Each file is a dict with `model`, `features`, `params`, `val_rmse`, `val_mae`; predict with `b["model"].predict(df[b["features"]])`.

The release is created at hand-in time from `main`, after the final run:

```powershell
Compress-Archive -Path models\*.joblib -DestinationPath models.zip -Force
gh release create v1.0 models.zip data\shared\occupancy.parquet data\processed\features.parquet --title "CS333 deliverables" --notes "Models, processed data; raw data: see README"
```
