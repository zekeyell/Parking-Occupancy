# Progress Report: Parking Space Occupancy Prediction

Ezekiel Jairus Solitario and Jose Salvador Rentoria, BSCS 3A. Data Mining thesis (group project).

## Status by milestone

| Phase | Deliverable | Status |
|---|---|---|
| 1. Setup and EDA | Repo, environment, schema documented, scope chosen, EDA plots | Done (EDA: T5) |
| 2. Occupancy pipeline | Cleaning + occupancy calculation with unit tests | Done (T2, T3) |
| 3. Features and split | Feature table, time-based split, baselines | Done (T6, T7; run on the real T3 table) |
| 4. Modeling | Tuned RF and GB, comparison table | Done (T8, T9, T11, T16) |
| 5. Interpretation | Feature importance, error by hour and zone | Done (T9, `reports/evaluation.md`) |
| 6. Writing | Methodology and results chapters, figures | Full draft in `paper/paper.md` (all sections); IEEE export done (T17, paper/paper_ieee.docx) |

## Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-1 | Load and inspect | Done (see `reports/schema_summary.md`) |
| FR-2 | Clean | Done (Jose, T2; `reports/clean_summary.md`) |
| FR-3 | Select scope | Done (Jose, T2; Mar–May 2019, all areas) |
| FR-4 | Occupancy rate | Done (Jose, T3; `data/shared/occupancy.parquet`, `reports/occupancy_summary.md`) |
| FR-5 | Features | Done (Ezekiel, T6; `reports/data_dictionary.md`) |
| FR-6 | Time-based split | Done (Ezekiel, T7; dates in `config.yaml`, log in `reports/baselines.md`) |
| FR-7 | Baselines | Done (Ezekiel, T7; `reports/baselines.md`) |
| FR-8 | Train models | Done (Ezekiel, T8; `reports/train_summary.md`) |
| FR-9 | Evaluate | Done (Jose, T9; `reports/evaluation.md`) |
| FR-10 | Interpret | Done (Jose, T9; permutation importance, error by hour/zone) |
| FR-11 | Visualize | Done (Jose, T9; `reports/figures/fig_eval_*.png`) |
| FR-12 | Persist artifacts | Done (Ezekiel/Jose, T8/T9/T15; `models/*.joblib`, `reports/`, Release v1.0) |

## Log

### 2026-10-26
- Read the PRD and three reference DA papers (Gym Equipment Detection, Market Basket Analysis, Land Transportation Vehicle Recognition). The paper will follow their IEEE outline and use CRISP-DM like the vehicle paper.
- Created project at `C:\Projects\parking-occupancy`: README, pinned `requirements.txt`, `config.yaml`, `.venv` (Python 3.14.3).
- Dataset: the zip (717 MB) holds one 7.45 GB CSV plus a `__MACOSX` entry. It is read directly from the zip; no unzipping needed.
- Real schema found: 20 columns. Includes a `VehiclePresent` flag, so rows look like bay status periods, not only arrivals. This affects FR-4.
- FR-1: `src/load.py` streams the CSV in chunks and builds a schema summary. 5 unit tests pass.
- Started the paper draft (`paper/paper.md`): Introduction, Background (formulas), Data Understanding, initial references.
- FR-1 full scan done (710 s): 42,672,743 rows, all of 2019, 5,013 bays, 6,665 devices, 37 areas, 123 streets. No unparseable timestamps.
  - VehiclePresent: 52.9% true, 47.1% false. Confirms rows are bay status periods (occupied or vacant). FR-4 must count only `true` minutes.
  - Issues for FR-2: 166 rows with departure before arrival, 31 negative durations, max duration exactly 999 (likely a cap; corrected 2026-10-27, see below), ≥333 exact duplicates, 18,229 rows missing AreaName, an AreaName called "All".
  - Sign/SignPlateID missing in 35%: restriction info is incomplete, so don't rely on it as a feature without care.
- Paper section IV-B updated with Table I.
- Confirmed group project: added Jose Salvador Rentoria as co-author (paper, README). Plan to move the code to a shared GitHub repository so both members contribute.
- Demo interface (e.g. Streamlit page: pick area/day/hour, show predicted occupancy) is under consideration, to be built after the model if pursued.
- (Ezekiel) Moved project to private GitHub repo `zekeyell/Parking-Occupancy`, invited Jose (`Amatsu3`). Added per-machine `config.local.yaml` override, shared Kiro steering file, `TASKS.md` task board with proposed split, and `HANDOFF.md` session log.

### 2026-10-27
- (Jose) T1 setup done on Jose's machine: cloned repo, `.venv` (Python 3.14.7), dependencies installed, 5 tests pass, dataset zip configured in `config.local.yaml`, `src.load` sample run (100k rows) works.
- (Jose) Accepted tasks T4 (literature review), T5 (EDA), T6 (FR-5 features), T7 (FR-6 split + FR-7 baselines).
- (Jose) T2: full-file extract (415 s) and profile (`reports/clean_profile.md`): DurationMinutes max 468,273 min, 999 is not a cap, "All" has 416 bays that never appear under a real area. Cleaning rules R1–R9 decided and implemented (`python -m src.clean clean`): Mar–May scope 10,117,066 → 10,087,808 rows, overlaps per bay trimmed (incl. the repeated DST hour on 2019-04-07). Summary in `reports/clean_summary.md`; 21 tests pass.
- (Ezekiel) Started T2: `src/clean.py` extracts the March–May 2019 scope from the zip into Parquet and profiles the whole file; 5 new tests (10 total pass).
- (Ezekiel) Found that durations of 1,000+ minutes are written with a comma ("1,440"), which FR-1 had read as missing. The FR-1 "max 999 / cap" finding was wrong; fixed the parser, corrected the paper text, figures to be finalized from the T2 profile (T10).
- Task swap: Jose takes T2–T3 (raw-data heavy, his laptop has 16 GB RAM); Ezekiel takes T4–T7 and T10.
- (Ezekiel) T4: wrote paper section III, Review of Related Literature: 10 verified studies (cruising for parking; tree ensembles vs. neural networks for occupancy prediction; studies on the Melbourne sensor data; time-series evaluation), Table II summary, and the research gap this study addresses. References now [1]–[16].
- (Ezekiel) T10: updated paper Table I and section IV-B, steering facts and a correction note in `reports/schema_summary.md` with Jose's whole-file profile (max duration 468,273 min, 11,729 periods of 999+ min, 21,046 zero-length, durations always match timestamps, "All" = 4.8% of records).
- Decision (Ezekiel and Jose): keep AreaName "All" as its own zone (416 bays that never appear under another area).
- (Jose) T3 / FR-4: `python -m src.occupancy` builds the hourly occupancy table per zone (36 zones x 2,208 hours = 79,488 rows, 95.1% with a rate; mean 53.4%). Shared as `data/shared/occupancy.parquet` so T5-T9 run without the raw file. Kensington (1 bay) and East Melbourne (most bays only from May) have low coverage. 33 tests pass.
- (Ezekiel) T6/T7: `src/features.py` (FR-5: calendar, holiday, zone and lag features with a configurable forecast horizon, plus a generated data dictionary), `src/split.py` (FR-6: train Mar 1–Apr 30, validation May 1–15, test May 16–31, order checks) and `src/baselines.py` (FR-7: training mean and same hour last week, RMSE/MAE). 20 new tests on a synthetic occupancy grid; 42 tests pass. Paper IV-C feature paragraph + Table III and IV-D split/baselines drafted.
- Decision (Ezekiel and Jose): exclude Kensington and East Melbourne from modelling (`features.exclude_areas`). On the real T3 table (34 zones), same-hour-last-week baseline: test RMSE 9.68, MAE 6.85 percentage points; training-mean baseline: RMSE 22.69, MAE 19.46.
- (Ezekiel) After Jose's review of #6: `month` dropped from the model inputs (training has no May rows); added a per-zone-and-hour training-mean baseline (test RMSE 12.01, MAE 8.99). Real-data `reports/baselines.md` and `reports/data_dictionary.md` committed.
- (Ezekiel) Reviewed and approved Jose's T3 (PR #5); occupancy math independently checked against a brute-force recount (0 mismatches at 60 and 30 min).
- (Jose) T5 EDA: `python -m src.eda` writes four 300-dpi figures to `reports/figures/` (hour x weekday heatmap; hourly profile for weekdays, Saturdays and Sundays; mean rate per zone; daily coverage per zone) and `reports/eda_summary.md`. Paper IV-C4 added with Figs. 1-4. Findings: weekday peaks 12:00 (73.9%) and 20:00 (70.6%); Saturday evenings and Sunday middays are the busiest windows; zones range 32.9-67.5%; city-wide coverage dip on 24 March 2019 (0.61). 62 tests pass.
- (Ezekiel) Reviewed and merged Jose's T5 (PR #9). T8 / FR-8: `python -m src.train` tunes Random Forest and Gradient Boosting on the validation set (20 candidates, ~10 min). Best validation RMSE/MAE: GB 6.44 / 4.63, RF 6.86 / 4.92, vs. same-hour-last-week 10.86 / 7.83. Checked the day-of-week feature: the weekend flag alone is 0.08-0.09 RMSE worse, so the full day of week stays. 66 tests pass.
- (Ezekiel) Decisions: 60-minute window, next-hour horizon, demo UI (T12, proposed for Jose). T11: next-day (24 h) models, validation RMSE GB 8.76 / RF 9.01 vs. baseline 10.87. Paper: Recommendations, Philippine relevance, tools list. 67 tests pass.
- (Ezekiel) T14: tied the paper to the course textbook (Maheshwari 2020, ref [17]): CRISP-DM phases, cleaning-practice mapping, split ratios, pre-pruning, metrics, privacy. Suggested R², per-hour/zone errors and baseline reference lines for T9.
- (Jose) Reviewed and merged PRs #10–#14 (all branches passed pytest locally; resolved #14's TASKS/HANDOFF conflicts). Retrained T8/T11 on a second machine: same validation scores. T9 / FR-9–12: `python -m src.evaluate` scores models and baselines on the test set. Test RMSE/MAE: GB 6.14 / 4.38 (R² 0.927), RF 6.38 / 4.53, same-hour-last-week 9.68 / 6.85; next-day GB 8.33. Zone error tracks zone size (Spearman −0.96 vs. bays). Six figures, paper IV-E and V A–C written. 72 tests pass.
- (Ezekiel) T15/T16: saved models compressed and Random Forest pre-pruned (min 5 samples per leaf, 100 trees): file 866 MB → 20 MB for +0.02 validation RMSE (6.88). Added linear regression as a third model: one-hot 7.04, plain integers 8.11. Ranking on validation: GB 6.44 < RF 6.88 < LR 7.04 < last week 10.86. README "Deliverables" section. 70 tests pass.
- (Ezekiel) Updated T9 results for the smaller RF and linear regression (test RMSE GB 6.14, RF 6.46, LR 6.81, last week 9.68). Drafted the Abstract, II-A, IV-A and the Conclusion; the paper has no TODO sections left.
- (Ezekiel) T17: IEEE two-column export (paper/paper_ieee.docx/.pdf, body 10 pages + references). T18: 21-slide deck with speaker notes (presentation/slides.pptx). 78 tests pass.

### 2026-10-27 (wrap-up) - Ezekiel
- Updated the task board: T9, T12, T15-T18 marked done (all PRs merged). Demo live at https://parking-occupancy-tup.streamlit.app.
- Rebuilt `presentation/slides.pptx` (25 slides; demo link on slide 22) and `paper/paper_ieee.docx/.pdf` from the current `paper.md` (body ends on page 10, references run onto page 11).
- Created GitHub Release v1.0 (models.zip, occupancy.parquet, features.parquet) for the hand-in.

### 2026-12-02 - Ezekiel
- (Ezekiel) T19: found the final demo requirement (`Data_Mining_Project_demo.docx`): a 12-15 min MP4 video graded on 11 sections, 100 points, where live demonstration (20), algorithm execution (10) and preprocessing (10) are half the grade. Rebuilt `presentation/slides.pptx` (29 slides) in that order without changing the design: new sample-record slide, occupancy-rate slide, system architecture slide and a three-part demo (launch, pipeline execution, outputs); objectives moved up, conclusion and recommendations merged, section tags added, speaker notes are the timed recording script (14:20). Rewrote `CONSULTATION.md` as the final demo guide with verbatim script, click-by-click demo steps, terminal command table and Q&A. 82 tests pass.
- (Ezekiel) Paper: added IV-F System Overview and Deployment (pipeline modules, config, Streamlit replay, architecture bullets, limitations), a fifth objective, Streamlit in the Abstract and II-F, IV intro updated to IV-A to IV-F. IEEE export rebuilt: 11 pages (body 10, references on 11).

## Open questions / decisions needed

1. Final title: approved title or "system" variant.
2. Granularity: per zone (`AreaName`), street segment, or bay. Default: per zone.
3. Weather data: include in v1 or not.
4. Demo interface (e.g. Streamlit): built (T12) and live.
5. Forecast horizon: next hour (main) and next day (comparison) both implemented.

## Next steps
- (Both) Record the 12-15 min final demo video from `CONSULTATION.md` (script, timings and clicks are final).
- (Both) Ask Prof. Lee about the final title, granularity and the IEEE template before hand-in.
- (Ezekiel) If the deck changes after recording, rebuild with `python -m tools.make_slides` and replace the Release assets.
