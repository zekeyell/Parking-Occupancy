# Task board

Status: `proposed` → `todo` → `in progress` → `review` (PR open) → `done`.
Owner edits their own rows. Proposals for the other member stay `proposed` until they accept.

| ID | Task | Owner | Files | Depends on | Status |
|---|---|---|---|---|---|
| T0 | Project setup, FR-1 load and inspect, schema summary | Ezekiel | `src/load.py`, `tests/test_load.py`, `reports/schema_summary.md` | – | done |
| T1 | Jose's machine setup (see below) | Jose | `config.local.yaml` (local only) | – | proposed |
| T2 | FR-2 cleaning + FR-3 scope, cache dev subset as Parquet | Ezekiel | `src/clean.py`, `tests/test_clean.py` | T0 | todo |
| T3 | FR-4 occupancy rate per zone and window | Ezekiel | `src/occupancy.py`, `tests/test_occupancy.py` | T2 | todo |
| T4 | Paper III: Review of Related Literature (5–8 journal/conference studies) | Jose | `paper/paper.md` section III, References | – | proposed |
| T5 | EDA plots on the dev subset (occupancy by hour, weekday, area) | Jose | `src/eda.py` or `notebooks/`, `reports/figures/` | T3 | proposed |
| T6 | FR-5 features | Jose | `src/features.py`, `tests/test_features.py` | T3 | proposed |
| T7 | FR-6 time-based split + FR-7 baselines | Jose | `src/split.py`, `src/baselines.py`, tests | T6 | proposed |
| T8 | FR-8 train RF and GB | TBD | `src/train.py` | T7 | proposed |
| T9 | FR-9 evaluate, FR-10 interpret, FR-11 visualize, FR-12 persist | TBD | `src/evaluate.py` | T8 | proposed |

## T1 details: Jose's setup
1. Install Python 3.14 and git. Accept the GitHub invite to `zekeyell/Parking-Occupancy`.
2. `git clone https://github.com/zekeyell/Parking-Occupancy.git` then `cd Parking-Occupancy`.
3. `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `pip install -r requirements.txt`.
4. `.\.venv\Scripts\python.exe -m pytest`: all tests should pass.
5. Download the dataset zip (link in README). Copy `config.local.example.yaml` to `config.local.yaml` and set `data.raw_zip` to the zip's path.
6. Quick check: set `inspect.max_rows: 100000` in `config.local.yaml`, run `python -m src.load`, confirm it prints a summary. Do not commit the regenerated report.
7. Mark T1 `done` and accept or change the proposed tasks, then add a `HANDOFF.md` entry.

## Interface contract between T3 and T6 (to agree before T6 starts)
Proposed FR-4 output: one row per (AreaName, window_start) with columns
`AreaName, window_start, occupied_minutes, monitored_bay_minutes, occupancy_rate` (rate in 0–100).
