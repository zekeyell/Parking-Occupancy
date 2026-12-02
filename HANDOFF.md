# Handoff log

Newest first. One entry per work session: date, who, what changed, what the other member needs to know, what is next.

## 2026-12-02 - Ezekiel: T19 final demo video (deck rebuilt to the rubric + recording script)
- **New requirement found:** `Data_Mining_Project_demo.docx` (Prof. Lee) asks for a **12-15 min MP4 demo video**, not the 20-30 min oral talk, and grades it on 11 sections / 100 points. Half the points are live demonstration (20) + algorithm execution (10) + preprocessing (10). Slides/screenshots alone are explicitly not enough.
- **Deck rebuilt** (`python -m tools.make_slides`, 29 slides, branch `ezekiel/T18-demo-video-deck`). Design is untouched (same palette, fonts, card/bullet/figure/table/stats layouts, badge, footer, progress bar, section dividers); slides were reordered, merged and added:
  - Objectives moved up into "Overview and objectives"; problem slide now names intended users + success criterion.
  - NEW "Inside one sensor record": a real CSV row as a sample-data table (rubric 3 asks for sample data).
  - NEW "From periods to an occupancy rate": the transformation + the 50% coverage rule; cleaning slide now carries the R1-R9 row counts.
  - NEW "System architecture and modules": 8-stage pipeline diagram + deployment band (rubric 6 was missing entirely).
  - NEW demo trio: launching/navigating, **running the pipeline in the terminal**, predictions + exported artifacts (rubric 7 and 8; execution was missing entirely).
  - Conclusion and recommendations merged; it answers all five objectives.
  - Small section tag under each title (INTRODUCTION, DATASET, SAMPLE DATA, PREPROCESSING, METHODOLOGY, SYSTEM, LIVE DEMO, EXECUTION, CONCLUSION) so the assessor can tick sections while watching.
  - Speaker notes are now the recording script with timings; total **14:20**.
- **`CONSULTATION.md` rewritten** as the final demo guide: rubric map, hard requirements, recording plan, run of show, verbatim script per slide, exact demo clicks, terminal command table, Q&A table, submission checklist. The old 5-minute consultation script and the long Taglish scripts are gone (superseded).
- **Jose, for the recording:** your parts are slides 7-10 (preprocessing/EDA), 17 + 19 (demo), 21-26 (results). The demo takes must be real screen captures: app + terminal, no screenshots. Your narration is written out in `CONSULTATION.md` section 4.
- 82 tests pass. Next: record the video, then replace the Release assets if the deck changes.
- **Paper (committed with this branch):** new **IV-F System Overview and Deployment** describing the pipeline modules, `config.yaml`, and the Streamlit replay (what it loads, the four results, the 24-hour chart, gaps for low coverage), plus the architecture in three bullets and the two limitations it exposes. Also: a fifth objective (deploy the saved models), the Streamlit sentence in the Abstract, Streamlit/Altair in II-F, and IV intro now says IV-A to IV-F. `paper_ieee.docx/.pdf` re-exported: 11 pages (body 10, references on 11), 8,712 words.
- **Paper review after the Copilot pass (fixed):** the Conclusion still said "the four objectives were met" while a fifth had been added, so it now says five and adds the deployment result; and IV-F claimed the chart shows "gaps" for low-coverage hours, which the Altair chart does not do (it drops the null points and connects the line), so it now says those hours have no actual value instead of a false zero. `paper_ieee.docx/.pdf` re-exported with both fixes (11 pages).
- **Demo 2 reassigned:** Jose's `123f19d` gives slide 18 (running the pipeline) to Jose, so the deck now credits Jose there too (`who=JO` in `tools/make_slides.py`, rebuilt); slide 18's speaker chip and notes match `CONSULTATION.md`.
- **Objective 5 added to the deck (was only in the paper):** slide 2 now lists five objectives (deploy the saved models in a simple interface) and slide 28 answers all five; the two intro bullets on slide 2 were merged into one to keep six lines. `CONSULTATION.md` slide 2 and 28 narration updated, total 14:20 (slide 29 window extended to 13:55-14:20).
- **Repo made public (2026-12-02):** audited the tree and all 75 commits first: no API keys/tokens/passwords, no `.env` or `config.local.yaml` ever committed, no phone numbers or student IDs, no dataset in git, models and the 2 MB occupancy table only. Commit author emails are the two Gmail addresses (decision: publish as-is). Added `LICENSE` (MIT) and a data-attribution note in the README (Melbourne data is CC BY 4.0, not ours). Repo topics + homepage set, release `v1.0` paper asset refreshed to the final PDF.
- **Video take 1 was 28:29** (recorded from the script, both members). Added `tools/trim_demo_video.py` (T20) and cut it to **19:00**: 233 silent gaps removed (-4.5 min) and a 1.263x tempo (`atempo`, pitch kept), then +4.5 dB with a limiter (-21.8 -> -17.2 LUFS). Output `Downloads/CS333_Demo_Solitario_Rentoria.mp4`, 1920x1080, 16 fps, 46.6 MB, original take untouched. Note: 19:00 is inside the 15-20 min target but still above the rubric's 12-15 min; a 16 min cut needs about 1.45x.

## 2026-11-10 - Ezekiel (Antigravity `agy` setup + Consultation & Demo Guide)
- **Switched from Kiro to Antigravity (`agy`):** Since both of us ran out of Kiro credits and now use `agy`, added `AGENTS.md` at the repo root (which `agy` loads automatically on startup, just like `.kiro/steering/project.md` in Kiro).
- **Added `CONSULTATION.md`:** Step-by-step guide for tomorrow's 5–10 minute progress consultation and model demo (no slides needed), including:
  - Who says what and exact timings (Ezekiel: overview, progress, terminal demo; Jose: Streamlit website walkthrough + headline results).
  - **How to present the website (`https://parking-occupancy-tup.streamlit.app` or local `streamlit run app/app.py`):** Exact 4-step click-by-click walkthrough and speaking script (Step 1: default City average at 12:00; Step 2: Chinatown Sat 18 May 20:00; Step 3: toggle Next-day 24h horizon; Step 4: Degraves 8-bay limitation).
  - Questions to ask Prof. Lee during the consultation, plus the full 25-slide guide & Q&A cheat sheet for the final defense later.
- **Added `tools/demo_predict.py`:** Quick terminal demo script (`.\.venv\Scripts\python.exe -m tools.demo_predict`) that loads the saved models, prints the inputs and predictions for a single test window (Chinatown Sat 18 May 20:00), and verifies test-set RMSE across all 12,944 test windows.
- **For Jose:** Just run `git pull` and tell your `agy`: *"read CONSULTATION.md and help me rehearse my part"*.

## 2026-10-27 (wrap-up) - Ezekiel
- Org invite accepted (admin on `parking-occupancy-tup`), so either of us can update the demo repo.
- `TASKS.md`: T9, T12, T15-T18 marked done. README: removed duplicate `src.evaluate` line. PROGRESS milestones 4-5 updated.
- Rebuilt `presentation/slides.pptx` (demo link is on slide 22) and `paper/paper_ieee.docx/.pdf` (body ends p. 10, refs on p. 11).
- GitHub Release **v1.0** created from `main`: models.zip, occupancy.parquet, features.parquet, paper_ieee.pdf. If the paper or models change before hand-in, replace the assets (`gh release upload v1.0 <file> --clobber`).
- Still open (later): final title, zone granularity, weather data; rehearsal.

## 2026-10-27 (evening) - Jose: T12 app, reworked to Ezekiel's demo-repo plan
- Reviewed and merged #19 (T17/T18): 78 tests pass, export_paper and make_slides rebuild cleanly. Merged main into `jose/T12-demo` (kept both sides of requirements/HANDOFF).
- Your #18 plan adopted. Org `parking-occupancy-tup` created by Jose (Free plan); **zekeyell invited as Owner, please accept**.
- PR #18 reworked: no model files in this repo (`app/models/` is covered by `models/` again, `app/data/` added to `.gitignore`). The earlier binary commit is still in the branch history, so **please squash-merge #18**.
- `app/app.py`: sidebar with horizon (next hour / next day), zone, date (16-31 May), hour; metrics for actual, GB, LR, same hour last week; 24-hour line chart; "How this works" box. No Random Forest in the demo.
- `python -m src.demo_data` writes GB + LR (both horizons) and `data/demo.parquet` into `app/` for local runs. `--out ../parking-occupancy-demo` also copies `app.py`, a 5-package `requirements.txt` with versions read from ours, and a README with the data credit and both authors.
- 82 tests pass (4 in `tests/test_demo_data.py`, incl. a Streamlit AppTest run on synthetic data). Real data check: Chinatown Sat 18 May 20:00, actual 81.5%, GB 84.8%, LR 81.8%, last week 91.2%.
- Next: create the public demo repo, deploy on share.streamlit.io (Python 3.14), put the link in the README and slide 18.
- Update: new UI (Claude design chosen by Jose: cards, gauge, banner, Altair day chart, "City average (34 zones)", zone "All" labelled "All (Albert St / Jolimont)"), light theme in `.streamlit/config.toml`, `altair==6.3.0` pinned. Public repo `parking-occupancy-tup/parking-occupancy-demo` created and pushed (only app, GB + LR models, demo data, pinned requirements, README). **Live: https://parking-occupancy-tup.streamlit.app** (opens without login, checked). Link added to README and slide 18 (`tools/make_slides.py`; regenerate the deck). To update the site: merge here, run `python -m src.demo_data --out ../parking-occupancy-demo`, commit + push there.

## 2026-10-27 (night 5) — Ezekiel: T12 deployment plan changed (see PR #18 comment)
- Streamlit Cloud needs repo admin to deploy, and a personal-account repo can't give collaborators admin. **New plan:** Jose creates a free GitHub org (e.g. `parking-occupancy-tup`) and invites `zekeyell` as Owner. A **public** `<org>/parking-occupancy-demo` repo holds only the app, the GB + LR models (~1.8 MB, no Random Forest) and `demo.parquet`; deploy from it with Python 3.14. This main repo stays **private** (it was public for a few minutes today, now private again) and keeps the app code, but no model binaries. Full steps are in the PR #18 comment.

## 2026-10-27 (night 4) — Ezekiel: T17 IEEE paper, T18 slides
- Checked `main` after #17: 75 tests pass, CI green. Branch `ezekiel/T17-T18-paper-slides`.
- T17: `python -m tools.export_paper --pdf` turns `paper/paper.md` into `paper/paper_ieee.docx` in IEEE conference layout (US Letter like 2 of the 3 sample papers, Times 10 pt, two 3.5" columns, small-caps heads, 8 pt captions/references) and uses Word (via PowerShell) for the PDF and page count. Result: **main body ends on page 10**, references run onto page 11. We don't have Prof. Lee's own template; if he sends it, run with `--template his.docx`. **The Markdown stays the source: edit `paper.md`, then re-export.**
- Fixed table numbering to order of appearance: the literature summary is now Table I, the data summary Table II.
- T18: `python -m tools.make_slides` builds `presentation/slides.pptx`, 25 slides (16:9, about 25 min; TUP maroon and gold design with section dividers, a headline-numbers slide, progress bar and fade transitions) with figures, the results table, and speaker notes saying who presents and what to say. Split: Ezekiel = intro, method, data, features, split, models, next-day, conclusion; Jose = data preparation, EDA, results, error analysis, importance, demo (slide 22, your T12). Edit `SLIDES` in the script or the .pptx directly.
- New pinned deps: `python-docx==1.2.0`, `python-pptx==1.0.2`. Run `pip install -r requirements.txt`.
- 78 tests pass (3 new in `tests/test_tools.py`).
## 2026-10-27 (late afternoon) — Jose: #16, #17 reviewed; T12 accepted, demo data (PR 1 of 2)
- Reviewed and merged #16 (T15/T16; reproduced test RMSE GB 6.14, RF 6.46, LR 6.81; RF file 20.1 MB) and #17 (every paper number checked against the reports).
- T12 accepted. Plan: Streamlit app on Streamlit Community Cloud that replays the test period (16–31 May 2019): pick zone, date, hour; show predicted vs. actual vs. same-hour-last-week and a 24-hour chart; optional next-day mode.
- Why `app/` holds binaries: the cloud runs from a git checkout, where `/models/` and `data/processed/` are git-ignored. `python -m src.demo_data` copies the six compressed models (both horizons, ~43 MB total, largest 20 MB, under GitHub's 100 MB limit; files > 50 MB skipped) to `app/models/` and the test-period feature rows to `app/data/demo.parquet` (13,056 rows, 0.7 MB). Rerun it whenever models are retrained.
- `.gitignore`: `models/` → `/models/` so only the root folder is ignored and `app/models/` can be committed.
- `streamlit==1.66.1` pinned in `requirements.txt`. 77 tests pass (2 new).
- This PR is data only so you can see `app/` first; the app (`app/app.py`) comes in PR 2 after this merges.
- Deploy notes: models need scikit-learn 1.7.2 (pinned); check if Streamlit Cloud offers Python 3.14, else nearest; private repo, so set the app's sharing so Prof. Lee can open it.

## 2026-10-27 (night 3) — Ezekiel: Abstract, Conclusion, remaining paper TODOs
- Checked `main` after #16: 75 tests pass, CI green.
- Branch `ezekiel/abstract-conclusion`, paper only. Drafted the Abstract (220 words), II-A Parking Occupancy, IV-A Domain Understanding (users, regression task, next-hour horizon, success criterion = beat same-hour-last-week on unseen data, 6 GB constraint), and VI Conclusion (objectives met, quality of results, limits). Intro and keywords now mention linear regression. No `[TODO]` left in the paper.
- Jose: please check the numbers against `reports/evaluation.md` (your T9) and the wording of V vs. VI.
- For T17: the body is about 7,300 words plus 5 tables and 10 figures, likely more than 10 IEEE pages. We may need to cut or move some detail (e.g. cleaning rule explanations, some figures) once it is in the template.

## 2026-10-27 (night 2) — Ezekiel: T15 smaller models, T16 linear regression
- Branch `ezekiel/T15-T16-models`. **Jose, for T9/T12: please re-run `python -m src.train` (and `--horizon 24` if you use it) after this merges.** The bundle format is unchanged (`model`, `features`, `params`, `val_rmse`, `val_mae`), so your loading code keeps working.
- T15: models are saved compressed and the Random Forest grid now uses 100 trees and `min_samples_leaf` 5/10/20. File 866 MB → 20 MB; validation RMSE 6.86 → 6.88 (MAE 4.92 unchanged). GB unchanged (6.44 / 4.63, now 0.9 MB). README has a "Deliverables" section; the GitHub Release (models.zip + processed Parquet files) is made at hand-in time from `main`.
- T16: new third model `linear_regression` (`models/linear_regression.joblib`, a few KB). Grid: categorical features (hour, day of week, zone) as plain integers or one-hot. Validation: plain 8.11 / 5.98, one-hot **7.04 / 5.18** (best, saved). Next-day: 9.52 / 7.24. So: GB 6.44 < RF 6.88 < LR 7.04 < last-week baseline 10.86. Please include it in T9's test table.
- Paper: II-D Linear Regression (Background renumbered: Evaluation Metrics is now II-E, Technology II-F); IV-D grid, model-size paragraph, linear-regression paragraph, next-day numbers updated.
- 70 tests pass (3 new).
- After merging #15 (T9) into this branch: small fix in Jose's `src/evaluate.py` so it handles the new model (label for `linear_regression`; impurity importance NaN for models without `feature_importances_`). Re-ran `python -m src.evaluate`: test RMSE/MAE/R² GB 6.14 / 4.38 / 0.927 (unchanged), RF **6.46** / 4.59 / 0.919 (was 6.38 with the 866 MB forest), LR 6.81 / 4.98 / 0.910; next-day GB 8.33, RF 8.55, LR 9.08 vs. 9.70. RF and GB now beat the baseline in all 34 zones, LR in 33. Updated `reports/evaluation.md`, the six `fig_eval_*` figures, paper IV-E and V-A/B/C (Table V has the LR row, plus a trees-vs-regression paragraph). 75 tests pass.

## 2026-10-27 (afternoon) — Jose: PR reviews, T9 evaluation
- Reviewed and merged #12, #10, #11, #13, #14 (pytest passed on each branch). #14 conflicted with main in TASKS/HANDOFF; kept both sides and marked T8/T11/T13/T14 done. Decisions in #11 (60 min, next hour, demo UI) confirmed by Jose.
- Reran `src.features` + `src.train` (+ `--horizon 24`) on Jose's machine: validation scores identical to Ezekiel's (GB 6.437, h24 GB 8.763).
- T9 on branch `jose/T9-evaluate`. `python -m src.evaluate` (~1 min) reads the saved models, scores everything on the test set (16–31 May, 12,944 rows, same rows for all methods), and writes `reports/evaluation.md`, six `reports/figures/fig_eval_*.png` (300 dpi) and `data/processed/test_predictions.parquet` (git-ignored; columns `AreaName, window_start, hour, day_of_week, occupancy_rate` + one column per method).
- Test results (RMSE / MAE / R²): GB 6.14 / 4.38 / 0.927, RF 6.38 / 4.53 / 0.921, last week 9.68 / 6.85, zone-hour mean 12.01, training mean 22.69. Next-day: GB 8.33, RF 8.53 vs. 9.70. Both models beat the baseline in every hour; GB beats it in all 34 zones.
- Findings: error peaks at 10:00 and 17:00, lowest at night; Saturdays hardest. Zone error is driven by zone size (Spearman −0.96 with bays; Degraves 8 bays = 14.4, Queensberry 636 bays = 3.0). Permutation importance: `occ_lag_1h` ≫ `hour`, `occ_lag_168h`; holiday flag 0 (no holidays in test).
- Added R² and error by hour/zone per Ezekiel's T14 suggestions. 24 March outage is in training, not test, so it does not show in T9 errors.
- FR-12: reloaded models reproduce stored validation RMSE exactly (table in the report). RF file size (T15) not changed.
- Paper: IV-E Evaluation, V-A/B/C with Table V and Figs. 5–10. Abstract and VI Conclusion still TODO (can be written now).
- Next: Jose has questions on T12 before accepting it.

## 2026-10-27 (evening) — Ezekiel: READ FIRST, summary of everything since your T5 PR
Jose (and Jose's Kiro): a lot happened on my side today. This note is on `main` so you see it first; details are in the open PRs.

**Open PRs, merge order matters (they are stacked):**
1. **#12 T13 CI** (base `main`, independent): GitHub Actions runs `pytest` on every push/PR. Small, tests pass. Please review first.
2. **#10 T8 training** (base `main`): `python -m src.train` tunes RF + GB on the validation set. Best validation RMSE/MAE: GB 6.44 / 4.63, RF 6.86 / 4.92 vs. same-hour-last-week 10.86 / 7.83. Full `day_of_week` kept (weekend flag alone is 0.08–0.09 worse, your T5 finding confirmed). Models saved to `models/*.joblib` (git-ignored); load format is in #10.
3. **#11 T11 next-day + decisions** (base #10): `--horizon 24` comparison (GB 8.76, RF 9.01, baseline 10.87). Also records decisions and proposes T12 for you.
4. **#13 T14 textbook** (base #11): ties the paper to Prof. Lee's book, Maheshwari, *Data Analytics Made Accessible* (2020), ref [17].

**Please confirm (written into the steering file in #11):** 60-minute window; main horizon next hour (1-hour lag allowed); demo UI yes. Still open: final title, weather data (I suggest "not in v1"), granularity.

**For you:** T12 Streamlit demo is `proposed` for you (in #11), accept or change. T9 can start once #10 is merged. Optional ideas for T9 from the textbook: add R², error by hour and zone (check 24 March), baseline as a reference line on charts.

**New from the course documents** (`CS333 project details`, `CS333 mysyllabus`, Ezekiel has them; ask him to share):
- Deliverables to hand in: **the dataset, the IEEE paper, the model, the source code**.
- Paper: Prof. Lee's IEEE two-column template, **6–10 pages**, ≥ 6 references (we have 17).
- **Oral presentation 20–30 min with visuals** (we have no slides yet).
- A 1–2 page proposal (title, abstract, data, task, tools, evaluation, ≥ 4 related papers, timeline). Ezekiel is checking whether it was already submitted.
- Project = 40% of the grade.
- Problem found: `models/random_forest.joblib` is **866 MB** (GB is 2.4 MB). Too big to hand in as is; needs compressing or smaller trees.

**Proposed tasks (see `TASKS.md`, all `proposed`, nothing started):** T15 package deliverables + shrink RF file; T16 add linear regression as a third model (syllabus outcome "differentiate decision trees to regression"); T17 convert paper to the IEEE template, check 6–10 pages; T18 presentation slides (split between us). Say which you want to take.
## 2026-10-27 (late 3) — Ezekiel: T14 course textbook
- Read our professor's reference book, Maheshwari, *Data Analytics Made Accessible* (2020), and tied the paper to it on branch `ezekiel/T14-textbook` (stacked on #11). New reference [17]. Cited for: CRISP-DM's six phases (IV intro), why RMSE/MAE instead of accuracy/confusion matrix (II-D), privacy note (IV-B), "prep takes 60–80% of the effort" (IV-C), a paragraph mapping R1–R9 to the book's cleaning checklist (IV-C2), our 63/18/19 split vs. the book's 60/20/20 and why no k-fold (IV-D), `max_depth`/`min_samples_leaf` as pre-pruning (IV-D).
- The book has no Random Forest, Gradient Boosting, RMSE/MAE or time-series material; keep [2], [3], [16] for those.
- Suggestions for T9 (Jose, your call), all from the book: report R² next to RMSE/MAE (Ch. 7); look beyond the averages, i.e. error by hour and by zone and the 24 March outage (Ch. 4, "Mistake #6: looking only at aggregated results"); draw the baseline as a reference line on charts (Ch. 5 tips). T12 demo = CRISP-DM's deployment step (Ch. 4).
- The [17] entry: found online that the 2020 edition is a self-published Kindle e-book, ASIN B00K2I2JL8 (Austin Community College lists it under that ASIN as a required textbook). Reference updated.

## 2026-10-27 (late 2) — Ezekiel: decisions, T11, T12 proposal, paper
- Decisions agreed by Ezekiel (please confirm, Jose): 60-minute window; main horizon next hour (1-hour lag allowed); demo UI yes. Recorded in steering "Decisions made". Still open: final title, weather data, granularity.
- T12 proposed for Jose in `TASKS.md`: Streamlit demo (pick zone/day/hour, show prediction from `models/*.joblib`). Accept or change it.
- T11 on branch `ezekiel/T11-horizon` (stacked on `ezekiel/T8-train`, merge PR #10 first). `python -m src.train --horizon 24` rebuilds features in memory without the 1-hour lag and writes `models/*_h24.joblib` and `reports/train_summary_h24.md`; config and the default run are unchanged. Validation: GB 8.76 / 6.43, RF 9.01 / 6.61 vs. last-week baseline 10.87 / 7.84 on the same rows. For T9: optionally score the `_h24` models on test too.
- Paper: IV-D next-day paragraph, II-E tools list, I Philippine relevance, VII Recommendations drafted. Abstract waits for T9 test numbers.

## 2026-10-27 (late) — Ezekiel: PR #9 review, T8 training
- Reviewed and merged Jose's PR #9 (T5): 62 tests passed, `src.eda` reproduced all four figures identically, paper numbers match `eda_summary.md`. T5 marked done.
- T8 on branch `ezekiel/T8-train`. `python -m src.train` (~10 min on 5.8 GB) tunes RF (12 candidates) and GB (8) on the validation set (FR-8 ambiguity resolved: validation set, not time-series CV), fit on train only, seed 42. Grids can be overridden in config under `train.grids`. Writes `reports/train_summary.md`.
- Validation results: RF best RMSE 6.86 / MAE 4.92 (`max_depth=20, min_samples_leaf=1, max_features=0.5`); GB best RMSE 6.44 / MAE 4.63 (`n_estimators=600, learning_rate=0.1, max_depth=5, subsample=0.8`). Same-hour-last-week baseline: 10.86 / 7.83.
- Day-of-week check (your T5 finding): `is_weekend` alone instead of `day_of_week` is 0.08–0.09 RMSE worse; `day_of_week` alone equals keeping both. Config unchanged (both stay).
- Interface for T9 (Jose): `models/random_forest.joblib` and `models/gradient_boosting.joblib` (git-ignored, so run `python -m src.features` then `python -m src.train` on your machine). Each is a dict: `model` (fitted estimator), `features` (column list, in order), `params`, `val_rmse`, `val_mae`. Predict with `b["model"].predict(df[b["features"]])` on `time_split(...).test`. Test set not touched yet.
- Paper: IV-D "Training and tuning (FR-8)" drafted.
- Next (Jose): T9 evaluation on test, importance, error by hour/zone (check 24 March).

## 2026-10-27 (night) — Jose: T5 EDA
- Branch `jose/T5-eda` (PR open). `python -m src.eda` reads `data/shared/occupancy.parquet` and writes `reports/figures/` (300 dpi PNG) and `reports/eda_summary.md`. Figs. 1-2 use the 34 modelled zones (`features.exclude_areas` removed); Figs. 3-4 show all 36 and mark the two excluded zones.
  1. `fig_heatmap_hour_weekday.png`, 2. `fig_hourly_day_type.png` (weekday / Saturday / Sunday), 3. `fig_zone_mean.png`, 4. `fig_coverage_zone_day.png`.
- Paper: new IV-C4 Exploratory Analysis with Figs. 1-4; Feature Engineering renumbered to IV-C5 (intro sentence of IV-C updated).
- Findings relevant to T8/T9: Saturday and Sunday behave differently (Saturday: quieter daytime, much busier evening; Sunday: busiest midday). `day_of_week` captures this, `is_weekend` alone wouldn't. The evening peak grows from Monday to Saturday. Coverage dip city-wide on Sun 24 March 2019 (0.61 vs ~0.85 normally), probably a feed outage; worth checking in T9 error analysis.
- Also fixed stale statuses in `TASKS.md` (T3, T4, T10 → done) and added `src.occupancy`/`src.eda` to the README run list. 62 tests pass (6 new in `tests/test_eda.py`).
- Next (Jose): T9 after T8.

## 2026-10-27 (end of day) — Ezekiel
- **T5 (EDA plots) is now Jose's task**, decided by Ezekiel and Jose. Jose does T5 and T9; Ezekiel does T8.
  - Input: `data/shared/occupancy.parquet` (all 36 zones, including Kensington and East Melbourne; mark those two as excluded from modelling in the charts).
  - Ideas from the PRD (FR-11) and `reports/occupancy_summary.md`: an hour × weekday heatmap, mean occupancy by hour (weekday vs weekend), mean occupancy by zone, and a coverage-by-zone chart that shows why the two zones are excluded. Save to `reports/figures/` at thesis resolution.
- Paper: author emails filled in (ezekieljairus.solitario@tup.edu.ph, josesalvador.rentoria@tup.edu.ph).
- State of `main`: PRs #1–#7 merged, 56 tests pass. Baselines to beat (test): same hour last week RMSE 9.68 / MAE 6.85.
- Next: Ezekiel T8 (train RF and GB); Jose T5, then T9 after T8.

## 2026-10-27 — Ezekiel: T6 features + T7 split and baselines
- Branch `ezekiel/T6-T7-features-split` (PR open). Built and tested on a synthetic occupancy grid in the agreed T3→T6 format (`tests/synthetic.py`), because `data/shared/occupancy.parquet` doesn't exist yet. 42 tests pass (20 new).
- `python -m src.features`: reads `features.input` (default `data/shared/occupancy.parquet`) and writes `data/processed/features.parquet` + `reports/data_dictionary.md`. Features: `hour, day_of_week, is_weekend, is_holiday, month, zone_id, occ_lag_1h, occ_lag_24h, occ_lag_168h`.
  - `features.horizon_hours` (default 1) removes lags shorter than the horizon; `occ_lag_168h` is always built because the FR-7 baseline needs it.
  - Lags are row shifts per zone, so **T3 must deliver a complete regular grid** (every zone, every window, no duplicates). `build_features` raises an error otherwise.
  - A NaN `occupancy_rate` (low coverage) gives NaN lags downstream; nothing is filled in.
  - `bays_observed` and `coverage` are not model features (only known after the window).
  - `features.exclude_areas: ["Kensington", "East Melbourne"]` (team decision): excluded before zone coding, so `zone_id` covers the 34 modelled zones. They stay in `occupancy.parquet` for T5.
- `python -m src.baselines`: time split from config `split` (train Mar 1–Apr 30, validation May 1–15, test May 16–31), prints the split log, and writes `reports/baselines.md` with RMSE/MAE of both baselines. Rows with a missing target or lag are excluded from every set (and counted), so models and baselines use the same rows.
- `config.yaml`: new `features` (horizon, lags, Victorian 2019 public holidays) and `split` sections. All holidays in scope (Mar 11, Apr 19–22, Apr 25) fall in training.
- Paper: IV-C "Feature engineering (FR-5)" paragraph + Table III, and IV-D split + baselines. I left the IV-C TODO line for your FR-2/3/4 text above my paragraph.
- For Jose (T3): `python -m src.features` and `python -m src.baselines` already run on your `occupancy.parquet` from #5. Real baselines with the two zones excluded (34 zones; test 12,944 rows): training mean RMSE 22.69 / MAE 19.46, training mean per zone and hour RMSE 12.01 / MAE 8.99, **same hour last week RMSE 9.68 / MAE 6.85**. That's the bar for T8. Committed `reports/baselines.md` and `reports/data_dictionary.md`.
- After Jose's review of #6: `month` is no longer a model input (`features.calendar`), because training has only Mar–Apr and validation/test are all May. It's still built for EDA. Added the per-zone-and-hour training-mean baseline (his suggestion 3).
- Next (Ezekiel): T8 training once the real table exists; T5 EDA on the same table.

## 2026-10-27 (night) — Jose: T3 occupancy
- T3 done on `jose/T3-occupancy`: `python -m src.occupancy` (12 s, low memory, chunked) reads `clean.parquet` and writes **`data/shared/occupancy.parquet`** (committed, 2.1 MB) and `reports/occupancy_summary.md`. Columns exactly as in the interface in `TASKS.md`.
- Table: 79,488 rows = 36 zones × 2,208 hourly windows (2019-03-01 00:00 to 2019-05-31 23:00), no duplicates. 75,556 rows (95.1%) have a rate; 3,932 are NaN (coverage < 0.5). Mean rate 53.4%, median 54.1%. `window_start` is naive local time; the 2019-04-07 02:00 DST window is one row computed normally.
- Patterns (for T5): weekday daytime peak 11:00–14:00 (~73%), evening peak 19:00–20:00 (~70–72%), low at 04:00 (~28%). Sunday daytime is higher than weekdays (~82% at 13:00 vs 73%), Mon/Tue lowest. Victoria Market (33%) and Queensberry (39%) lowest; Markilles (68%), Chinatown (65%) highest.
- Coverage warnings for T5–T7:
  - **Kensington** has 1 bay and rate only 28% of the time; **suggest excluding it** from modelling (a single bay's 0/100% is noise).
  - **East Melbourne**: 86 of its 133 bays only start reporting in May, so coverage is ~0.33 until 2019-05-06 and ~0.9 after; rate is NaN for 74% of rows. Its rates before May come from 47 bays. Consider excluding it or using `bays_observed` as a feature/filter; the NaN rule already removes the low-coverage part.
  - Other zones: median coverage 0.76–1.00, rate present in 94–100% of rows.
- Night hours have the same coverage as day (median 0.89), so all 24 hours are usable.
- Tests: `tests/test_occupancy.py`, 11 tests (PRD 15/60 = 25%, boundary split, multi-window, boundary end, clipping open-ended periods, gaps not vacant, 0–100 bound, complete grid + NaN threshold, bays counts, 30-min windows, chunking invariance, interface columns). All 33 pass.
- Next (Jose): paper IV-C cleaning + FR-3/FR-4 text; T9 after T8.

## 2026-10-27 (later) — Jose: T2 steps 1–2
- Step 1 done: full-file `python -m src.clean extract` (415 s). `reports/clean_profile.md` written; `data/processed/scope_raw.parquet` = 10,117,066 rows (Mar–May 2019), 4,371 bays, 2.2 GB in memory.
- Whole-file corrections for T10: DurationMinutes max 468,273 (not 999); 11,711 values >= 1000; 999 is an ordinary value (21 rows); DurationMinutes matches the timestamp difference within 1 min for every row; 21,046 zero-length periods; "All" = 2,042,347 rows, 416 bays, none of them ever under a real area; no bay has more than one AreaName.
- Answer to Ezekiel's T10 question (re-scan of DurationMinutes with `parse_duration()`): **165 negative values, min −493,289** (134 of them <= −1,000, written like "-1,234"). FR-1's "31, min −894" missed the comma-formatted ones. 165 is also close to the 166 reversed rows, as expected since duration = departure − arrival.
- Step 2 checks on the scope Parquet, with the proposed cleaning rules (applied in this order):

| # | Rule | Rows in scope | Evidence |
|---|---|---|---|
| R1 | Drop reversed periods (departure < arrival) | 122 | Same rows as negative DurationMinutes |
| R2 | Drop zero-length periods | 7,263 | No minutes; none have VehiclePresent = true |
| R3 | Drop exact duplicate rows (all columns), keep first | 78 | Across chunks |
| R4 | Drop (BayId, Arrival, Departure) groups whose VehiclePresent conflicts | 12 groups | Same bay and times, one row true and one false; can't tell which is right |
| R5 | Drop periods longer than 1,440 min | 13 | 9 to 325 days, start before scope (e.g. 2019-02-05 to 2019-12-27): sensor faults |
| R6 | Drop periods of exactly 1,440 min starting at midnight (**team decision**) | 1,481 (625 VP true) | Almost all on Sundays/Easter Sunday; 574 bays; look like "no restriction / not monitored" days, not a real all-day stay. Only 0.70% of VP-true minutes |
| R7 | Trim overlaps per bay: sort by (BayId, ArrivalTime); a period starting before the latest earlier departure of that bay starts at that departure instead; drop it if fully contained | 25,769 rows overlap (0.26%), 17,872 fully contained | Overlap = 1.0% of period minutes, 0.17% of VP-true minutes. Causes: (a) DST end on 2019-04-07 (02:00–03:00 local repeats; 7,084 rows), (b) two DeviceIds reporting for the same bay at once (sensor swap), (c) 1-second boundary jitter. Without trimming, a bay could count more than 60 monitored minutes per hour |
| R8 | AreaName null: fill from the same bay's other rows (each bay has one area); drop rows that stay empty | 2,824 dropped, 0 filled (1 bay, Little Collins St) | That bay never has an AreaName in scope, so nothing can be filled; the fill step matters if the scope widens |
| R9 | AreaName "All": keep as its own zone (**team decision**; alternative: drop) | 530,571 rows, 392 bays | Bays never appear under a real area. Mostly Albert St, Jolimont, Wellington Pde South (East Melbourne edge) |

- Not cleaning: gaps between periods of the same bay (123,780 gaps, p50 14 min, 3,636 > 1 day). FR-4 should use covered minutes (sum of period lengths after R1–R9) as the denominator, so gaps count as not monitored rather than as vacant.
- Note on time zone: times are naive local time. Apart from the DST overlap handled by R7, DST start (2019-10-06) is outside the current scope; revisit if the scope widens.
- Small areas: Kensington has 1 bay, Degraves 8, Tavistock 12 in scope. T3/T5 may want a minimum bay count per zone.
- Decisions (final): R6 drop midnight-to-midnight days and R9 keep "All" as its own zone, both agreed by Ezekiel and Jose (PR #4, steering "Decisions made"). R8 fill step added after Ezekiel's review. T8 → Ezekiel, T9 → Jose. T3→T6 interface finalized in `TASKS.md`.
- Step 3 done: `python -m src.clean clean` (47 s) applies R1–R9 to `scope_raw.parquet` and writes `data/processed/clean.parquet` plus `reports/clean_summary.md`. R6 and R9 are config options (`clean.drop_midnight_days: true`, `clean.all_area: "keep"` in `config.yaml`) set to my recommendation; flip them and re-run if the team decides otherwise.
- Result: 10,117,066 → 10,087,808 rows, 4,370 bays, 36 areas (incl. "All"), 0 overlaps left. Covered 504.1M bay-minutes, 47.8% with VehiclePresent = true.
- `clean.parquet` columns for T3: the 11 extract columns plus `Minutes` (float, period length after R7 trimming; use this, not `DurationMinutes`, which is the raw value). `ArrivalTime` may be later than the raw value for trimmed rows. Periods that straddle the scope boundaries are not clipped (earliest 2019-02-28 09:30, latest 2019-06-01 00:00); T3 must clip to scope windows.
- Tests: 11 new tests in `tests/test_clean.py` (one per rule, plus DST/device-swap overlap and a row-count check). All 21 pass.
- Waiting: merge of PR #3, then PR #4, and the go signal for T3.

## 2026-10-27 — Ezekiel (T10, "All" decision)
- Decision agreed by Ezekiel and Jose: keep AreaName "All" as its own zone. Do not drop it and do not merge it into "East Melbourne"/"Jolimont". Recorded in the steering file under "Decisions made".
- T10 done on PR #3: paper Table I and IV-B use Jose's whole-file profile numbers; steering data facts updated; correction note at the top of `reports/schema_summary.md`.
- For Jose (T2 step 2): please also report the count and minimum of negative `DurationMinutes` with the corrected parser. FR-1's "31, min −894" may have missed comma-formatted values like "-1,234". Table I marks it "to be re-verified".

## 2026-10-27 — Ezekiel (T4)
- T4 drafted on branch `ezekiel/T4-rrl` (stacked on `ezekiel/T2-clean`, so merge PR #2 first): paper section III with five parts (cost of cruising, ML for occupancy prediction, Melbourne-data studies, time-ordered evaluation, synthesis + Table II) and references [6]–[16]. Every reference was checked against Crossref / Semantic Scholar metadata (authors, venue, volume, pages, DOI).
- Section I now cites Shoup [6] for the cruising claim.
- For Jose (T2): Shao et al. [14] (same Melbourne dataset, 2017 edition) report that sensors record occupied and unoccupied periods and restart recording at midnight. So many periods are cut at 00:00 by the sensor, not by the vehicle (consistent with the full-day 00:00→00:00 rows seen in the sample). Keep this in mind when deciding rules for long periods and when checking overlaps/gaps per bay: a car parked across midnight probably appears as two periods.
- Next (Ezekiel): T6 features and T7 split + baselines on synthetic data until T3's table exists.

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
