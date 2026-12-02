# Task board

Status: `proposed` → `todo` → `in progress` → `review` (PR open) → `done`.
Owner edits their own rows. Proposals for the other member stay `proposed` until they accept.

| ID | Task | Owner | Files | Depends on | Status |
|---|---|---|---|---|---|
| T0 | Project setup, FR-1 load and inspect, schema summary | Ezekiel | `src/load.py`, `tests/test_load.py`, `reports/schema_summary.md` | – | done |
| T1 | Jose's machine setup (see below) | Jose | `config.local.yaml` (local only) | – | done |
| T2 | FR-2 cleaning + FR-3 scope, cache dev subset as Parquet | Jose (from Ezekiel) | `src/clean.py`, `tests/test_clean.py` | T0 | done |
| T3 | FR-4 occupancy rate per zone and window | Jose (from Ezekiel) | `src/occupancy.py`, `tests/test_occupancy.py`, `data/shared/occupancy.parquet`, `reports/occupancy_summary.md` | T2 | done (PR #5) |
| T4 | Paper III: Review of Related Literature (5–8 journal/conference studies) | Ezekiel (from Jose) | `paper/paper.md` section III, References | – | done (PR #3) |
| T5 | EDA plots on the dev subset (occupancy by hour, weekday, area) | Jose (reassigned 2026-10-27) | `src/eda.py`, `tests/test_eda.py`, `reports/figures/`, `reports/eda_summary.md`, paper IV-C4 | T3 | done (PR #9) |
| T6 | FR-5 features | Ezekiel (from Jose) | `src/features.py`, `tests/test_features.py` | T3 (can start on synthetic data) | done (PR #6) |
| T7 | FR-6 time-based split + FR-7 baselines | Ezekiel (from Jose) | `src/split.py`, `src/baselines.py`, tests | T6 | done (PR #6) |
| T8 | FR-8 train RF and GB | Ezekiel | `src/train.py`, `tests/test_train.py`, `reports/train_summary.md`, paper IV-D | T7 | done (PR #10) |
| T9 | FR-9 evaluate, FR-10 interpret, FR-11 visualize, FR-12 persist | Jose | `src/evaluate.py`, `tests/test_evaluate.py`, `reports/evaluation.md`, `reports/figures/fig_eval_*.png`, paper IV-E, V | T8 | done (PR #15) |
| T11 | Next-day horizon comparison (retrain with `--horizon 24`, no 1-hour lag) | Ezekiel | `src/train.py`, `tests/test_train.py`, `reports/train_summary_h24.md`, paper IV-D | T8 | done (PR #11) |
| T12 | Demo UI: Streamlit app, pick zone/day/hour, show predicted occupancy from the saved T8 models (team decision 2026-10-27) | Jose (accepted 2026-10-27) | `app/app.py`, `src/demo_data.py`, `tests/test_demo_data.py`, `requirements.txt` (streamlit, pinned), public repo `parking-occupancy-tup/parking-occupancy-demo` | T8, T9 | done (PR #18; live at parking-occupancy-tup.streamlit.app) |
| T14 | Tie the paper to the course textbook (Maheshwari, *Data Analytics Made Accessible*, 2020): CRISP-DM, cleaning practices, split, pruning, metrics, privacy; ref [17] | Ezekiel | `paper/paper.md` (IV intro, II-D, IV-B, IV-C, IV-D, References) | – | done (PR #13) |
| T10 | Correct FR-1 duration findings (comma-formatted durations) in paper Table I, schema summary, steering | Ezekiel | `paper/paper.md` IV-B, `reports/schema_summary.md`, `.kiro/steering/project.md` | T2 profile numbers | done (PR #3) |
| T13 | GitHub Actions CI: run pytest on every push and PR (fills "Check status") | Ezekiel | `.github/workflows/tests.yml` | – | done (PR #12) |
| T15 | Package deliverables (dataset, model, code) for hand-in, e.g. GitHub Release; shrink the 866 MB Random Forest file (compression or smaller trees) | Ezekiel | `src/train.py`, README | T8 | done (PR #16; Release v1.0) |
| T16 | Add linear regression as a third model (syllabus outcome: differentiate decision trees to regression) | Ezekiel | `src/train.py`, `tests/test_train.py` | T8 | done (PR #16) |
| T17 | Convert `paper/paper.md` to the IEEE two-column template, check 6-10 pages | Ezekiel | `tools/export_paper.py`, `paper/paper_ieee.docx/.pdf` | T9 results | done (PR #19) |
| T18 | Oral presentation slides, 20-30 min with visuals (split sections between both) | Ezekiel (deck), both present | `tools/make_slides.py`, `presentation/slides.pptx` | T9 | done (PR #19, #20) |
| T19 | Final demo video: rebuild the deck in the order of the CS333 demo-video rubric (12-15 min, 11 required sections) and rewrite `CONSULTATION.md` as the recording script | Ezekiel | `tools/make_slides.py`, `presentation/slides.pptx`, `CONSULTATION.md` | T9 | review (PR open) |

Swap agreed 2026-10-27: Jose's laptop (16 GB RAM) runs the heavy raw-data stages T2–T3; Ezekiel's (5.8 GB) takes the light ones. After T3 the data is a small table (~80k rows for Mar–May), so T5–T9 run fine on either machine.

## T2 handover (Ezekiel → Jose)
Branch: `ezekiel/T2-clean` (PR open). Continue on it or branch from it as `jose/T2-clean`.
Done:
- `src/clean.py extract`: streams the zip in 250k-row chunks (low memory), keeps 11 columns with compact dtypes, keeps periods that overlap `scope.start`..`scope.end` (and `scope.areas` if set), writes `data/processed/scope_raw.parquet`, and profiles the whole file into `reports/clean_profile.md`.
- Found and fixed: `DurationMinutes` >= 1000 is written with a thousands separator (`"1,440"`). FR-1 read these as missing, so "max 999 / cap" in FR-1 is wrong. `parse_duration()` in `src/load.py` fixes it. In a 200k-row sample: max 1,440, 85 such rows, and DurationMinutes matches the timestamp difference within 1 minute for every row.
- Rows are not sorted by time in the raw file.
- Tests: `tests/test_clean.py` (5 tests). All 10 tests pass.
Not done:
1. Run `python -m src.clean extract` on the full file (~12–15 min) and commit `reports/clean_profile.md` (not the Parquet).
2. Read the profile and decide the cleaning rules (write them in HANDOFF.md):
   - reversed / negative periods: drop;
   - exact duplicates (now including cross-chunk, do it on the Parquet): drop;
   - zero-length periods: probably drop (no minutes);
   - long periods (up to 1,440 min, many exactly midnight to midnight): check whether day-long `VehiclePresent=true` periods are real or sensor faults; consider a cap;
   - `AreaName` null and `"All"`: profile shows whether "All" bays also appear under a real area (then remap) or not (then drop or keep as own zone);
   - overlapping periods for the same bay (check on the Parquet: sort by BayId, ArrivalTime): decide merge/trim, since it affects the occupancy denominator.
3. Add a `clean` command that applies the rules to `scope_raw.parquet` and writes `data/processed/clean.parquet`, with tests per rule.
4. Then T3 (FR-4); confirm the T3→T6 interface below with Ezekiel.

## T1 details: Jose's setup
1. Install Python 3.14 and git. Accept the GitHub invite to `zekeyell/Parking-Occupancy`.
2. `git clone https://github.com/zekeyell/Parking-Occupancy.git` then `cd Parking-Occupancy`.
3. `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `pip install -r requirements.txt`.
4. `.\.venv\Scripts\python.exe -m pytest`: all tests should pass.
5. Download the dataset zip (link in README). Copy `config.local.example.yaml` to `config.local.yaml` and set `data.raw_zip` to the zip's path.
6. Quick check: set `inspect.max_rows: 100000` in `config.local.yaml`, run `python -m src.load`, confirm it prints a summary. Do not commit the regenerated report.
7. Mark T1 `done` and accept or change the proposed tasks, then add a `HANDOFF.md` entry.

## Interface contract between T3 and T6 (agreed 2026-10-27 in PR #4)
FR-4 output `data/shared/occupancy.parquet` (committed, small): one row per (AreaName, window_start) for every window in the scope (complete grid), with columns
`AreaName, window_start, occupied_minutes, monitored_bay_minutes, occupancy_rate, bays_observed, bays_in_area, coverage`.
- `monitored_bay_minutes`: minutes of all cleaned periods (VehiclePresent true or false) clipped to the window; `occupied_minutes`: same for VehiclePresent = true. Gaps count as not monitored.
- `bays_observed`: distinct bays with any coverage in the window; `bays_in_area`: distinct bays seen in the zone over the whole scope.
- `coverage = monitored_bay_minutes / (bays_in_area × window_minutes)`; `occupancy_rate` (0–100) is NaN when `coverage < occupancy.min_coverage` (default 0.5). Raw minutes are always filled.
- Window 60 min (`occupancy.window_minutes`). The repeated DST hour (2019-04-07 02:00) is computed normally.
