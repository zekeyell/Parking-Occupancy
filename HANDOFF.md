# Handoff log

Newest first. One entry per work session: date, who, what changed, what the other member needs to know, what is next.

## 2026-10-27 — Ezekiel
- Reviewed Jose's PR #1 (T1): docs-only, looks good.
- Task swap agreed: Jose takes T2 (clean + scope) and T3 (occupancy) because they process the raw 42M-row file and his laptop has 16 GB RAM (Ezekiel's has 5.8 GB). Ezekiel takes T4 (literature), T5 (EDA), T6 (features), T7 (split + baselines), plus T10 (fix the FR-1 duration findings).
- Jose: if you already started T4, push what you have on a branch and tell Ezekiel, so it isn't duplicated.
- T2 is partly done on branch `ezekiel/T2-clean`; see "T2 handover" in `TASKS.md` for what is done and the remaining steps.
- Important data fix: `DurationMinutes` values >= 1000 are written like `"1,440"`. FR-1 treated them as missing, so the "max 999 (cap?)" finding is wrong; real max is at least 1,440 (one full day). Fixed by `parse_duration()` in `src/load.py`. FR-1 counts that involve durations (min/max/negatives) need re-checking; T2's profile will give the corrected numbers.
- Next (Ezekiel): T4 literature review; T6/T7 code on synthetic data until T3's table exists.

## 2026-10-27 — Jose
- T1 done: repo cloned, `.venv` on Python 3.14.7, `requirements.txt` installed, `pytest` 5 passed.
- `config.local.yaml` set to my zip path; `python -m src.load` with `inspect.max_rows: 100000` printed a summary (30 AreaNames, 85 bays, 0 unparseable times). Regenerated report not committed.
- Accepted T4–T7 as proposed (now `todo`). T8/T9 still TBD.
- For Ezekiel: the T3→T6 interface (columns at the end of `TASKS.md`) looks fine to me as proposed; confirm or change it when you start T3.
- Next (Jose): T4 Review of Related Literature (no dependencies).

## 2026-10-26 — Ezekiel
- Set up the GitHub repo (private) and invited Jose (`Amatsu3`).
- Done so far: FR-1 (`src/load.py`, 5 tests), full-file schema summary in `reports/schema_summary.md`, paper sections I, II, IV-B.
- New: `config.local.yaml` override (git-ignored). Each member puts their own dataset path there; see `config.local.example.yaml`.
- New coordination files: `.kiro/steering/project.md` (rules both Kiro agents load automatically), `TASKS.md`, this log.
- For Jose: start with T1 (setup) in `TASKS.md`. Tasks T4–T7 are proposed for you; accept or change them.
- Next (Ezekiel): T2 cleaning + scope.
