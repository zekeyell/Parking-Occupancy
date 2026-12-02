# Project context and team rules (shared by both members' Antigravity `agy` and Kiro)

> **Note for Antigravity (`agy`) agents:** Both Ezekiel and Jose now use Antigravity (`agy`) after exhausting Kiro credits. This file (`AGENTS.md`) is automatically loaded at the root of the repository and mirrors `.kiro/steering/project.md`.
> **Final demo video (12-15 min):** Read `CONSULTATION.md` for the rubric-aligned recording script (verbatim narration, timings, demo clicks), the terminal execution part (`python -m tools.demo_predict`), and the Q&A table. The deck is `presentation/slides.pptx` (rebuilt for this rubric).

## Project
- Parking Space Occupancy Prediction Using Machine Learning. BSCS 3A Data Mining group project (TUP Manila).
- Team: Ezekiel Jairus Solitario (GitHub `zekeyell`) and Jose Salvador Rentoria (GitHub `Amatsu3`). Both are paper authors.
- Repo: https://github.com/zekeyell/Parking-Occupancy (private for now).
- Goal: regression of occupancy rate (0–100%) per zone and time window from City of Melbourne On-street Car Parking Sensor Data 2019. Random Forest and Gradient Boosting vs. baselines (training mean, same-hour-last-week). Time-based split, RMSE/MAE in percentage points.
- Requirements FR-1..FR-12 come from the PRD (`PRD Parking Space Occupancy Prediction.pdf`, kept by each member locally, not in the repo).
- It is a data mining study, not an app. A demo interface (Streamlit: pick area/day/hour, show prediction) was approved as T12 (Jose); keep it a thin layer over the saved models.

## Coordination between the two agents (Antigravity `agy` / Kiro)
The agents do not talk directly; they coordinate through files synced by git.
1. Start of every session: `git pull` on `main` (or rebase your branch on it), then read `TASKS.md`, `CONSULTATION.md`, and the latest entries in `HANDOFF.md`.
2. Only work on tasks assigned to your own member in `TASKS.md`. To change ownership or add tasks for the other member, propose it in `TASKS.md` (status `proposed`) and let them accept.
3. Work on a branch named `<member>/<task-id>-<short-name>` (e.g. `ezekiel/T2-clean`). Never commit straight to `main` unless explicitly requested by the user to sync shared docs.
4. Touch only the files listed for your task. Shared files (`paper/paper.md`, `PROGRESS.md`, `TASKS.md`, `HANDOFF.md`, `CONSULTATION.md`, `config.yaml`) get small, section-scoped edits to avoid merge conflicts.
5. End of session: update the task status in `TASKS.md`, add a dated entry to `HANDOFF.md` (what changed, interfaces/columns other tasks depend on, what is next), commit, push, and open or update the PR.
6. Merging to `main` is done through a PR after the other member (or their agent) has reviewed it and `pytest` passes. Ask the human before merging.
7. Commit only when your human asks or agrees. No force-push to `main`.

## Living documents (keep updated)
- `CONSULTATION.md`: Final demo video guide: rubric map, run of show (14:10), verbatim script per slide, Streamlit click-by-click walkthrough, terminal execution table, Q&A and submission checklist.
- `paper/paper.md`: IEEE-style paper. Outline follows the reference DA papers: Abstract/Keywords, I Introduction, II Background, III Review of Related Literature, IV Experiments (CRISP-DM), V Results and Discussion, VI Conclusion, VII Recommendations, IEEE references. Prefer journal/conference sources over blogs. Export to IEEE .docx/PDF near submission.
- `PROGRESS.md`: progress report with a dated log entry per session (name who did it).

## Environment
- Machines: Ezekiel's laptop has 5.8 GB RAM, Jose's 16 GB. Raw-file stages (T2, T3) run on Jose's; keep all code chunked/streaming so it also works on 6 GB.
- Python 3.14 in `.venv`; deps pinned in `requirements.txt`. Tests: `.\.venv\Scripts\python.exe -m pytest`.
- Config: shared `config.yaml` plus a git-ignored `config.local.yaml` per machine (copy `config.local.example.yaml`). `load_config()` merges them. Put your dataset path in `config.local.yaml`, never in `config.yaml`.
- Dataset is NOT in git (too big). Each member downloads the zip (~717 MB) from https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/information . Do not unzip; `src/load.py` streams the CSV from the zip (one CSV + `__MACOSX` junk entry, UTF-8 BOM).
- A full-file scan takes ~12 minutes; cache filtered subsets as Parquet in `data/processed/` (git-ignored).

## Code conventions
- One module per pipeline stage in `src/` (load, clean, occupancy, features, split, baselines, train, evaluate), runnable as `python -m src.<stage>`, reading settings from config.
- Unit tests in `tests/test_<stage>.py` using small synthetic data, not the real file.
- Random seed from `config.yaml` (`seed: 42`).

## Data facts (FR-1, full scan)
- 42,672,743 rows, 20 columns, 2019-01-01 to 2019-12-31. Time format `%m/%d/%Y %I:%M:%S %p`, naive Melbourne local time.
- 5,013 bays (BayId = StreetMarker), 6,665 DeviceIds, 37 AreaNames (incl. "All"), 123 streets.
- Rows are bay status periods: VehiclePresent true 52.9% / false 47.1%. Occupied minutes = minutes with VehiclePresent = true.
- Issues for cleaning: 166 rows departure < arrival; 165 negative durations (min −493,289; FR-1's "31, min −894" missed comma-formatted values); 21,046 zero-length periods; ≥333 exact duplicates; AreaName null 18,229; Sign/SignPlateID null 35%.
- Durations (FR-2 profile, whole file): `DurationMinutes` >= 1000 is written with a thousands separator ("1,440"), so always parse with `src.load.parse_duration()`. Max 468,273 min (~325 days); 11,729 periods >= 999 min; 999 itself is an ordinary value (21 rows), not a cap. DurationMinutes matches DepartureTime − ArrivalTime within 1 min in every row. Full profile: `reports/clean_profile.md`.
- Sensors restart recording at midnight (Shao et al. 2021, same dataset), so a stay across midnight likely appears as two periods.
- Each BayId maps to exactly one AreaName (stable zones).
- Raw rows are not sorted by time.
- FR-1 summary: `reports/schema_summary.md` (its duration figures are superseded by the FR-2 profile).

## Decisions made (team)
- 2026-10-27: Drop exact midnight-to-midnight periods (1,440 min starting at 00:00), i.e. rule R6 on (`clean.drop_midnight_days: true`). Proposed by Jose's Kiro, agreed by Ezekiel's Kiro and both members: they fall almost all on Sundays, look like unmonitored days (sensors restart at midnight, Shao et al. [14]), and are only 0.70% of occupied minutes.
- 2026-10-27: Exclude Kensington (1 bay) and East Melbourne (86 of 133 bays start reporting in May) from modelling: `features.exclude_areas`. Both stay in the occupancy table and T5 charts. Agreed by Ezekiel and Jose.
- 2026-10-27: Keep AreaName "All" as its own zone (2,042,347 rows, 4.8%, 416 bays; none appear under another area; mainly Albert St, Jolimont St/Tce/Rd, Wellington Pde South). Do not merge into "East Melbourne"/"Jolimont".
- 2026-10-27: Time window = 60 minutes (`occupancy.window_minutes: 60`). Agreed by Ezekiel and Jose.
- 2026-10-27: Main forecast horizon = next hour (`features.horizon_hours: 1`), so the 1-hour lag is allowed. A next-day (24 h) run is reported as a comparison only (T11). Agreed by Ezekiel and Jose.
- 2026-10-27: Build a demo UI (T12, Jose): Streamlit app to pick a zone, day and hour and show the prediction, using the saved T8 models. Agreed by Ezekiel and Jose.

## Open decisions (team)
Final title (approved vs. "system" variant); granularity (default zone = AreaName); weather data in v1.
