# Final Demo Video Guide — Parking Space Occupancy Prediction

**Ezekiel Jairus Solitario · Jose Salvador Rentoria — BSCS 3A, CS333 Data Analytics, TUP Manila**

This file is the script for the **final project demo video** required by
`Data_Mining_Project_demo.docx` (*Data Mining Project – Demo Video Requirements and Assessment Rubric*).

It replaces the earlier 5-minute progress-consultation script. The matching deck is
`presentation/slides.pptx` (29 slides, rebuilt 2026-12-02 with `python -m tools.make_slides`);
every slide number, timing and speaker below is the same as in the deck's speaker notes.

- Live app: https://parking-occupancy-tup.streamlit.app
- Repo: https://github.com/zekeyell/Parking-Occupancy
- Paper: `paper/paper_ieee.pdf` · Results: `reports/evaluation.md`

---

## 0. The rubric at a glance

| # | Criterion | Pts | Slides | Speaker |
|---|---|---|---|---|
| 1 | Project introduction and background | 5 | 1–2 | Ezekiel |
| 2 | Problem background | 5 | 3 | Ezekiel |
| 3 | Dataset presentation | 5 | 5–6 | Ezekiel |
| 4 | Data preprocessing | 10 | 7–10 | Jose |
| 5 | Data mining methodology | 10 | 12–14 | Ezekiel |
| 6 | System overview | 5 | 15 | Ezekiel |
| 7 | System demonstration | 20 | 17, 19 | Jose |
| 8 | Data mining execution | 10 | 18 | Jose |
| 9 | Results and visualization | 10 | 21–26 | Jose |
| 10 | Performance evaluation | 10 | 22–24, 27 | Jose / Ezekiel |
| 11 | Conclusion and project contribution | 5 | 28 | Ezekiel |
| 11b | Video presentation and technical quality | 10 | whole video | both |

Scoring: each criterion is rated 1–5, then **score = (rating ÷ 5) × criterion points**
(rating 4 on the 20-point demo = 16). Half of the grade is "show the system actually running".

---

## 1. Hard requirements (check before submitting)

| Requirement | What we do |
|---|---|
| **12–15 minutes** | Script totals **14:20** (see the run of show) |
| **MP4, 720p minimum, 1080p recommended** | Record 1920×1080, 30 fps, export H.264 MP4 |
| One video per group | one file, both members |
| **All members participate** | Ezekiel: intro, data, method, architecture, next-day, conclusion; Jose: preprocessing, EDA, all three demos, results |
| Actual screen recordings of the working system | live Streamlit app + live terminal, not screenshots |
| Actual dataset and generated results | Melbourne 2019 zip, `data/shared/occupancy.parquet`, `models/*.joblib` |
| Algorithm implemented and executed | `python -m src.train` / `src.evaluate` / `tools.demo_predict` run on camera |
| Graphs, metrics and findings explained | every figure gets one sentence of interpretation |
| Dataset sources and references acknowledged | City of Melbourne open data named on slide 5 and in the video description |
| Editing allowed, must be truthful | cuts between takes are fine; no fake output |

---

## 2. Recording plan

1. **Setup.** 1920×1080 display, 100% scale, notifications off, browser bookmarks bar hidden,
   terminal font 18 pt or larger so the commands are readable in the video.
2. **Audio.** Record narration separately (headset mic) and lay it over the screen capture;
   room noise is the most common reason to lose quality points. Both voices must be audible.
3. **Two passes.**
   - Pass A — slides 1–16 and 20–29, narrated from the script below (PowerPoint → Slide Show → Record).
   - Pass B — slides 17–19, real screen capture of the app and the terminal (OBS or PowerPoint record).
4. **Open the app 5 minutes early** — Streamlit Community Cloud sleeps when unused and takes ~1 minute to wake.
5. **Do a 10-second test** (video + audio) before the full take.
6. **Export** as `CS333_Demo_Solitario_Rentoria.mp4`, keep a backup copy in Google Drive.

---

## 3. Run of show

| Time | Slide | Section | Speaker |
|---|---|---|---|
| 0:00–0:20 | 1 | Title | Ezekiel |
| 0:20–0:55 | 2 | Overview and objectives (rubric 1) | Ezekiel |
| 0:55–1:30 | 3 | Problem and intended users (rubric 2) | Ezekiel |
| 1:30–1:35 | 4 | Section 01 — The data | — |
| 1:35–2:05 | 5 | The dataset (rubric 3) | Ezekiel |
| 2:05–2:40 | 6 | Inside one sensor record (rubric 3) | Ezekiel |
| 2:40–3:15 | 7 | Nine cleaning rules (rubric 4) | Jose |
| 3:15–3:50 | 8 | Periods → occupancy rate (rubric 4) | Jose |
| 3:50–4:15 | 9 | What the data shows (rubric 4, 9) | Jose |
| 4:15–4:40 | 10 | Occupancy by hour and weekday | Jose |
| 4:40–4:45 | 11 | Section 02 — Method and system | — |
| 4:45–5:20 | 12 | Features (rubric 5) | Ezekiel |
| 5:20–5:55 | 13 | Time-based split and baselines (rubric 5) | Ezekiel |
| 5:55–6:30 | 14 | Models and tuning (rubric 5) | Ezekiel |
| 6:30–7:05 | 15 | System architecture and modules (rubric 6) | Ezekiel |
| 7:05–7:10 | 16 | Section 03 — Demonstration | — |
| 7:10–8:10 | 17 | Demo 1: launching and navigating (rubric 7) | Jose |
| 8:10–9:25 | 18 | Demo 2: running the pipeline (rubric 8) | Jose |
| 9:25–10:15 | 19 | Demo 3: predictions and exports (rubric 7) | Jose |
| 10:15–10:20 | 20 | Section 04 — Results | — |
| 10:20–10:50 | 21 | Headline results (rubric 9, 10) | Jose |
| 10:50–11:20 | 22 | Results on the test set (rubric 10) | Jose |
| 11:20–11:45 | 23 | Error by hour (rubric 10) | Jose |
| 11:45–12:10 | 24 | Error by zone (rubric 10) | Jose |
| 12:10–12:30 | 25 | Predicted vs. actual (rubric 9) | Jose |
| 12:30–12:55 | 26 | What drives the prediction (rubric 9) | Jose |
| 12:55–13:20 | 27 | Next-day forecast (rubric 10) | Ezekiel |
| 13:20–13:55 | 28 | Conclusion and recommendations (rubric 11) | Ezekiel |
| 13:55–14:20 | 29 | Thank you | Both |

---

## 4. Script

Say the lines in the block quotes; the notes in italics tell you what to click or point at.

### 0:00 — Slide 1 · Title (Ezekiel)

> *"Good morning, Prof. Lee and classmates. We are Ezekiel Jairus Solitario and Jose Salvador Rentoria
> from BSCS 3A. For our CS333 Data Mining final project we built a machine learning model that predicts
> how full on-street parking zones will be in the next hour, using real parking-sensor data from the City
> of Melbourne. In this video we follow the required sections: the introduction and problem, the dataset,
> data preprocessing, our methodology, the system itself, a live demonstration, the actual execution of
> the algorithm, our results, the evaluation, and our conclusion."*

### 0:20 — Slide 2 · Overview and objectives (Ezekiel) — *rubric 1*

> *"Our project is a regression problem: we predict the occupancy rate of a parking zone from 0 to 100
> percent, one hour ahead. The data are 42.7 million in-ground sensor records from the City of Melbourne
> in 2019. We had five objectives: first, turn raw sensor periods into an hourly occupancy rate per zone;
> second, train Random Forest, Gradient Boosting and linear regression and compare them with simple
> baselines; third, evaluate on later weeks the models never saw, using RMSE and MAE in percentage points;
> fourth, find which features matter and where the predictions fail; and fifth, deploy the saved models in
> a simple interface where a zone, day and hour can be looked up. The deliverables are this demonstration,
> the live web app, an IEEE paper, and a tested codebase with 82 unit tests."*

### 0:55 — Slide 3 · The problem and who uses it (Ezekiel) — *rubric 2*

> *"Why does this matter? Studies of cruising, starting with Shoup, find that between 8 and 74 percent of
> downtown traffic is drivers looking for a space — that is congestion and emissions. Cities cannot
> anticipate where spaces will be scarce, so pricing and enforcement are set in advance, from averages.
> Melbourne already has in-ground sensors in thousands of bays and years of records, but those records
> contain no occupancy figure — the number has to be built. The intended users are drivers choosing where
> to park, and planners or enforcers deciding where to send patrols. We fixed the success criterion before
> modelling: the model must beat 'same hour last week' on weeks it has never seen."*

### 1:30 — Slide 4 · Section divider "The data"

> *"First, the dataset and how we prepared it."*

### 1:35 — Slide 5 · The dataset (Ezekiel) — *rubric 3*

> *"The source is the City of Melbourne On-street Car Parking Sensor Data for 2019, published as open
> data. The download is a 717 megabyte zip holding one 7.45 gigabyte CSV. It has 42,672,743 rows and 20
> columns, covering 5,013 parking bays, 6,665 devices, 37 area names and 123 streets. Each row is not a
> car: it says that one bay was occupied or vacant from an arrival time to a departure time. So there is
> no occupancy column anywhere in the file — we had to build it. For modelling we use March to May 2019,
> which is 10.1 million rows, 4,370 bays and 36 zones; the other months are used to profile the file and
> to prove the pipeline handles it."*

### 2:05 — Slide 6 · Inside one sensor record (Ezekiel) — *rubric 3, sample data*

*Point at each row of the table while speaking.*

> *"Here is one real row from the file, from Bourke Street in Windsor. Device 23915 reports that bay 1753
> was occupied from 07:03:41 until 07:14:12 — eleven minutes later. The AreaName is Windsor, which is the
> zone we predict for, and VehiclePresent is true, meaning a car was there. Across the whole file 52.9
> percent of periods are true and 47.1 percent are false, so vacant time is recorded too — that is what
> lets us compute a rate instead of only counting cars. The file has 20 columns; after cleaning we keep 11."*

### 2:40 — Slide 7 · Nine cleaning rules (Jose) — *rubric 4*

> *"Jose here. Data preparation took most of the project, which matches the course book: 60 to 80 percent
> of the effort. We wrote nine rules. R1 to R5 remove periods with the departure before the arrival,
> zero-length periods, exact duplicates, pairs of rows for the same bay and time that disagree on whether
> a car was there, and periods longer than a day. R6 handles a special case: 1,481 periods run exactly from
> midnight to midnight. Those are not cars parked for 24 hours — they are bays the sensor was not
> monitoring, they fall almost all on Sundays, and they are only 0.7 percent of occupied minutes. R7 trims
> overlapping periods per bay, including the repeated hour when daylight saving ended on 7 April. R8 and R9
> deal with the area name: one bay has none, and 'All' is kept as its own zone. The result is 10,117,066
> rows cleaned to 10,087,808, with no overlaps left, 4,370 bays and 36 zones."*

### 3:15 — Slide 8 · From periods to an occupancy rate (Jose) — *rubric 4*

> *"Then we transform. Every period is split at the hour boundary and we count bay-minutes: occupied
> minutes are the minutes where VehiclePresent is true, monitored minutes are true plus false. The
> occupancy rate is occupied minutes divided by monitored minutes, times 100. The important rule is the
> last one: if less than half of a zone's bays reported in that hour, the hour gets no value at all. A dead
> sensor is not an empty bay — filling it with zero would teach the model that outages mean free parking.
> The output is 79,488 rows: 36 zones times 2,208 hours, and 95.1 percent of them have a rate."*

### 3:50 — Slide 9 · What the data shows (Jose)

> *"Two quick findings from the exploratory analysis. Weekdays have a clear pattern: about 25 percent
> occupied at 4 in the morning, a peak of 74 percent at noon, and a second peak of 71 percent at 8 in the
> evening. Saturdays are quieter in the daytime but much busier in the evening, and Sundays peak at midday.
> That weekly rhythm is exactly why 'same hour last week' is a strong baseline — and why our models have to
> work harder than it looks."*

### 4:15 — Slide 10 · Occupancy by hour and weekday (Jose)

> *"The heatmap shows the same thing by day. The evening peak grows from Monday to Saturday, so the day of
> the week carries information that a simple weekend flag would lose. We tested that: using only a weekend
> flag is worse, so the full day of week stays in the model."*

### 4:40 — Slide 11 · Section divider "Method and system"

> *"Now the methodology and the system that runs it."*

### 4:45 — Slide 12 · Features (Ezekiel) — *rubric 5*

> *"We use eight inputs. Four are calendar: hour of day, day of week, weekend and public holiday. One is
> location: the zone, as an integer code for the 34 zones we model. Three are the past occupancy of the
> same zone — one hour, 24 hours and 168 hours, or one week, earlier. Nothing in the model comes from the
> future: every lag is already known before the hour being predicted. That is the whole leakage check: if a
> value would not exist at prediction time, it is not a feature."*

### 5:20 — Slide 13 · Time-based split and baselines (Ezekiel) — *rubric 5*

> *"We split the data by time, not at random. Training is 1 March to 30 April, validation is 1 to 15 May,
> and the test set is 16 to 31 May — about 63, 18 and 19 percent. A random split would let the model see
> future hours while learning, so every score would be inflated. For the same reason we do not use k-fold
> cross-validation here. Our baselines are the training mean at 22.7 RMSE, the zone-and-hour mean at 12.0,
> and 'same hour last week' at 9.7. The test set is 12,944 zone-hours, and we score it once."*

### 5:55 — Slide 14 · Models and tuning (Ezekiel) — *rubric 5*

> *"Three models. Random Forest with 100 trees, with depth and leaf size tuned — that is pre-pruning, and it
> also shrank the model file from 866 megabytes to 20. Gradient Boosting with 600 trees, depth 5, learning
> rate 0.1 and 80 percent subsampling. And linear regression, with hour, day and zone as dummy variables.
> We tried more than 20 settings and kept the best on validation RMSE: Gradient Boosting 6.44, Random Forest
> 6.88, linear regression 7.04, against 10.86 for last week's value. So all three learned something beyond
> the weekly pattern before they ever touched the test set."*

### 6:30 — Slide 15 · System architecture and modules (Ezekiel) — *rubric 6*

> *"This is the system as software. There is one module per stage, and each stage can be run on its own.
> The raw data module reads the CSV straight from the zip, so the 7.45 gigabytes are never unpacked. Cleaning
> applies the nine rules and writes a Parquet file. Occupancy builds the hourly zone table. Features adds the
> eight inputs. Then the time split, training and evaluation. Each stage writes its output to disk, so the
> later stages never re-read the raw file — that is what made this work on a laptop with 6 gigabytes of RAM.
> At the end we have saved models, reports and figures. The deployment band at the bottom is the demo app:
> a Streamlit interface that reads the saved models and the demo table and shows a prediction. Every stage is
> covered by unit tests — 82 of them — and CI runs them on every push."*

### 7:05 — Slide 16 · Section divider "Demonstration"

> *"Now the working system."*

### 7:10 — Slide 17 · Demo 1: launching and navigating (Jose) — *rubric 7*

*Screen recording of the app. Open https://parking-occupancy-tup.streamlit.app before recording;
show the URL bar clearly.*

> *"This is our deployed app — the live system running on the actual saved models. It replays our test
> period, 16 to 31 May 2019, which are dates the models never saw during training. On the left there
> are four controls: the forecast horizon, the zone, the date and the hour. In the center there is a
> banner showing the overall test-set accuracy, and four scorecards below it: the actual sensor reading,
> our Gradient Boosting prediction, linear regression, and the same-hour-last-week baseline. At the
> bottom, the whole day plotted as a line chart so you can see how the prediction tracks the actual
> from midnight to midnight.*
>
> *I will start on the default view — city average across all 34 zones, Thursday 16 May at noon. The
> sensors recorded 74.2 percent occupied, and Gradient Boosting predicted 75.6 — 1.4 percentage points
> away. That is what a good prediction looks like: close enough to be useful for a driver or a planner."*

### 8:10 — Slide 18 · Demo 2: running the pipeline (Jose) — *rubric 8*

*Switch to a terminal at the repo root. Run the fast commands live and show the real output;
for the slow ones cut to the already-captured output and state the runtime.*

> *"Now I will show the algorithm actually executing on the dataset. Everything runs from one command
> per pipeline stage.*
>
> *First, `python -m src.load`. This streams the CSV from inside the zip — 100,000 rows in our capped
> run — and prints the schema. You can see 20 columns: DeviceId, ArrivalTime, DepartureTime,
> DurationMinutes, BayId, AreaName, VehiclePresent and 13 more. SignPlateID and Sign are null in
> 34.6 percent of rows, and VehiclePresent is true in 56 percent of this chunk. That is the raw
> data quality picture before we touch anything.*
>
> *`python -m src.clean extract` then filters to March–May and writes scope_raw.parquet — that
> takes about 7 minutes on the full 7.45 GB file. `python -m src.clean clean` applies the nine
> rules — negative durations, zero-length periods, duplicates, overlaps, midnight-to-midnight
> sensor restarts — in about one minute and writes clean.parquet.*
>
> *`python -m src.occupancy` builds the hourly zone table. Here is the real output: 79,488 rows,
> 36 zones, 2,208 hours each, 95.1 percent of them have a valid rate. The mean occupancy is 53.4
> percent and coverage is 0.89. It finishes in 13 seconds.*
>
> *`python -m src.features` adds the eight model inputs — hour, day of week, weekend, holiday, zone
> ID and three lags — and writes features.parquet with 75,072 rows. That is under 10 seconds.*
>
> *`python -m src.train` tunes and fits all three models using the validation month — this takes
> about 10 minutes and writes the joblib files to models/.*
>
> *`python -m src.evaluate` scores the held-out test weeks. Here is what it prints: Gradient
> Boosting RMSE 6.14, Random Forest 6.46, linear regression 6.81, same-hour-last-week 9.68 —
> all on the same 12,944 zone-hours the models never saw. It also saves six figures and the
> evaluation report. That runs in about one minute.*
>
> *And finally `python -m tools.demo_predict`. This reloads the saved Gradient Boosting model
> from disk and runs one prediction for Chinatown, Saturday 18 May at 8 PM. It prints every
> input the model sees: hour 20, day_of_week 5, is_weekend 1, occ_lag_1h 75.8,
> occ_lag_168h 91.2. Actual was 81.5 percent; Gradient Boosting predicted 84.8; same-hour-last-week
> guessed 91.2. That confirmation — model on disk matches model we scored — is the deployment
> check."*

*After running tools.demo_predict, stay in the terminal for a moment so viewers can read the output,
then switch back to the app.*

### 9:25 — Slide 19 · Demo 3: predictions and exported results (Jose) — *rubric 7*

*Back to the app.*

> *"Back in the app. Let me navigate to that exact same prediction we just saw in the terminal:
> Chinatown, Saturday 18 May, 8 in the evening. The sensors measured 81.5 percent. Same-hour-last-week
> guesses 91.2 — almost 10 points too high. Gradient Boosting predicts 84.8, about 3 points off, and
> linear regression gives 81.8. The reason it beats last week is the one-hour lag: Chinatown was only
> 75.8 percent an hour earlier, so the model corrects downward instead of assuming the same peak.*
>
> *Now I switch the horizon to next day — the 24-hour models load and you can see the RMSE changes
> to 8.33 versus 9.70 for the baseline. The model still beats last week even without the one-hour lag.*
>
> *Let me also show Degraves. It has only 8 bays, so one car moves the rate by 12.5 percentage points —
> the actual line is much more jagged and the error is higher. That is not a modelling failure; it is
> a data-size floor. The evaluation report quantifies this: Degraves has the highest zone error at 14.4,
> Queensberry with 636 bays has the lowest at 3.0.*
>
> *Finally, the exported artifacts: models/gradient_boosting.joblib, models/random_forest.joblib,
> reports/evaluation.md with the full metrics table, and six 300-dpi figures in reports/figures/.
> These are what we submit alongside the paper."*

### 10:15 — Slide 20 · Section divider "Results"

> *"Finally, the results on the unseen weeks."*

### 10:20 — Slide 21 · Headline results (Jose) — *rubric 9, 10*

> *"Three numbers. Gradient Boosting reaches an RMSE of 6.14 percentage points on the test set — that is the
> typical size of a big miss. It cuts the error by 37 percent compared with 'same hour last week', which
> scores 9.68. And R squared is 0.927, so the model explains 92.7 percent of the variance in occupancy."*

### 10:50 — Slide 22 · Results on the test set (Jose) — *rubric 10*

> *"The full table, all on the same 12,944 rows. Gradient Boosting 6.14 RMSE and 4.38 MAE. Random Forest
> 6.46 and 4.59. Linear regression 6.81 and 4.98. Same hour last week 9.68 and 6.85. Training mean 22.69.
> All three models beat every baseline, and the ranking on the test set is the same as on validation — that
> is the sign that the tuning did not overfit the validation month."*

### 11:20 — Slide 23 · Error by hour (Jose) — *rubric 10*

> *"Where does the error come from? It is lowest at night, when the city is nearly empty, and highest at
> 10 in the morning and 5 in the afternoon — the hours when cars arrive and leave. Our model beats the
> baseline in every single hour, including those peaks."*

### 11:45 — Slide 24 · Error by zone (Jose) — *rubric 10*

> *"By zone, the error runs from 3.0 in Queensberry, which has 636 bays, to 14.4 in Degraves, which has 8.
> That is not a modelling accident: in an 8-bay zone one car moves the rate 12.5 points, so the target
> itself is noisier. The rank correlation between error and zone size is minus 0.96 — almost perfect. The
> honest conclusion is that zone-level prediction needs a minimum number of bays."*

### 12:10 — Slide 25 · Predicted vs. actual (Jose) — *rubric 9*

> *"Here are the best, median and worst zones over the first test week. In all three the model follows the
> shape of the day; in the small zone it flattens the peaks, which is exactly the safe direction for a
> driver — it does not promise a space that is not there."*

### 12:30 — Slide 26 · What drives the prediction (Jose) — *rubric 9*

> *"Permutation importance ranks the inputs: occupancy one hour ago dominates, then hour of day, then the
> value from one week ago. The holiday flag contributes nothing, simply because there were no holidays in
> the test weeks — we report that instead of hiding it."*

### 12:55 — Slide 27 · Next-day forecast (Ezekiel) — *rubric 10*

> *"One more check. If we remove the one-hour lag and forecast a full 24 hours ahead, Gradient Boosting
> still scores 8.33 against 9.70 for the weekly baseline. So the model is not just copying the last hour:
> the calendar and weekly patterns carry most of the signal. The next-hour model suits drivers; the next-day
> model suits planning and enforcement."*

### 13:20 — Slide 28 · Conclusion and recommendations (Ezekiel) — *rubric 11*

> *"To close. Objective one: we built a tested pipeline that turns 10 million raw sensor records into hourly
> zone occupancy. Objectives two and three: all three models beat every baseline on unseen weeks, and
> Gradient Boosting is best at 6.14 RMSE, 37 percent lower error than last week's value. Objective four:
> occupancy one hour ago dominates, errors peak at 10 and 17 and in the smallest zones. Objective five: the
> saved models ship as a Streamlit app that replays the test weeks for any zone, day and hour. The
> limitations are honest ones: three months, one city, zones rather than single bays, and no holidays in
> the test weeks. Next steps are the full year, weather and events, per-street models, and reusing this
> pipeline in Philippine cities that collect bay-level data from RFID, barriers or CCTV counters. The
> practical contribution is that a city can get a usable hourly forecast from data it already has — and
> that data preparation mattered as much as the algorithm."*

### 13:55 — Slide 29 · Thank you (Both)

> **Ezekiel:** *"Thank you for watching. The app and the code are linked in the description."*
> **Jose:** *"We are happy to answer questions."*

---

## 5. Demo 1 and 3 — exact clicks

| Step | Control | Value | What to point out |
|---|---|---|---|
| 1 | default view | Next hour · City average (34 zones) · Thu 16 May 2019 · 12:00 | actual 74.2%, GB 75.6%, +1.4 pp |
| 2 | Zone | Chinatown | busy evening zone |
| 3 | Date | Sat 18 May 2019 | test period |
| 4 | Hour | 20:00 | actual 81.5%, GB 84.8%, LR 81.8%, last week 91.2% |
| 5 | Horizon | Next day (24 h ahead) | banner switches to RMSE 8.33 vs 9.70 |
| 6 | Horizon | Next hour | back |
| 7 | Zone | Degraves | 8 bays, jagged actual line, hours with too little coverage have no value |
| 8 | — | `reports/figures/`, `models/` | exported artifacts |

**Offline fallback:** `python -m src.demo_data` once, then `streamlit run app/app.py` (localhost:8501).

---

## 6. Demo 2 — commands and expected output

**Speaker: Jose** (reassigned from Ezekiel 2026-12-02)

| Command | What appears | Runtime |
|---|---|---|
| `python -m src.load` | 100k-row chunk, 20-column schema, SignPlateID 34.6% null, VehiclePresent 56% true | ~1 s (capped run); ~12 min full scan |
| `python -m src.clean extract` | `scope_raw.parquet`, cleaning profile | ~7 min |
| `python -m src.clean clean` | R1–R9 counts, `clean.parquet` | ~1 min |
| `python -m src.occupancy` | 79,488 rows, 36 zones, 95.1% with rate, mean 53.4%, finishes in 13 s | ~15 s |
| `python -m src.features` | `features.parquet` 75,072 rows, data dictionary | ~10 s |
| `python -m src.train` | validation grid, `models/*.joblib` | ~10 min |
| `python -m src.evaluate` | GB 6.14 / RF 6.46 / LR 6.81 / last-week 9.68, 6 figures, `reports/evaluation.md` | ~1 min |
| `python -m tools.demo_predict` | Chinatown 20:00 — actual 81.5%, GB 84.8%, last-week 91.2%; whole-period RMSE table | ~10 s |

Run `src.load`, `src.occupancy`, `src.features`, `src.evaluate` and `tools.demo_predict` live on camera.
For `src.clean extract` (~7 min) and `src.train` (~10 min), cut to the pre-recorded real terminal output
and state the runtime; do not fake it.

---

## 7. Questions we expect (live defense)

| Question | Answer |
|---|---|
| Accuracy of the model? | It is regression, so we report R² 0.927, MAE 4.38 and RMSE 6.14 percentage points; 68% of test hours are within ±5 points. |
| Why not deep learning / LSTM? | On tabular parking data, tree ensembles match or beat deep models, train in minutes on 6 GB of RAM, and give interpretable importances (Section III). |
| Is `occ_lag_1h` leakage? | No: a forecast made at 19:59 for 20:00 may use the 19:00 reading. The 24-hour model without that lag still beats the baseline (8.33 vs 9.70). |
| Why no k-fold? | Shuffling hours lets the model see the future. We use a chronological train/validation/test split. |
| Dead sensor vs. empty bay? | Both true and false periods count as monitored; gaps are unmonitored, and hours below 50% coverage get no value instead of 0%. |
| Why did GB beat RF? | Boosting fits trees on the residuals of earlier trees, capturing sharp interactions between the lag, hour and zone; RF averages independent trees (6.14 vs 6.46). |
| Why exclude Kensington and East Melbourne? | Kensington has 1 bay (0% or 100%); 86 of East Melbourne's 133 bays only start reporting in May, so its earlier rates are not comparable. |
| Why only March–May? | The full file is 42.7M rows and 7.45 GB; the whole file is profiled in FR-1/FR-2, and three full months give train, validation and test on a 6 GB laptop. |
| Random Forest in the demo? | It is trained and scored in the paper (6.46 RMSE) but not deployed: 20 MB per file vs 0.9 MB for the better GB model. |
| Reusable in the Philippines? | Yes — any zone with arrival/departure timestamps (RFID, barriers, CCTV counters) can use the same pipeline. |

---

## 8. Submission checklist

- [ ] Video is 12–15 minutes (target 14:20), MP4, 1920×1080, audio clear
- [ ] Both members speak on camera/voice
- [ ] Dataset source named on screen (slide 5) and in the description
- [ ] The app is the real deployed app, and the terminal runs are real
- [ ] All 11 rubric sections appear in order (slides 1–28)
- [ ] Every figure is explained in one sentence
- [ ] Paper (`paper/paper_ieee.pdf`) and repo link in the video description
- [ ] File named `CS333_Demo_Solitario_Rentoria.mp4`, backup uploaded
- [ ] Deck rebuilt with `python -m tools.make_slides` and committed with the video
