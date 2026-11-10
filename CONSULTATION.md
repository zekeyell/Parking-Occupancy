# Progress Consultation & Model Demo Guide (Ezekiel & Jose)

This guide is shared between **Ezekiel** and **Jose** (and both of our Antigravity `agy` agents) for tomorrow's consultation and model demonstration, plus the full slide presentation guide for later.

---

## Standalone Website Demo Script (5 Minutes, Website Only)

- **Website Link:** https://parking-occupancy-tup.streamlit.app *(Open 5 minutes early so it wakes up!)*
- **Offline Backup (if Wi-Fi is slow):** Run `.\.venv\Scripts\streamlit run app/app.py` in the project folder.

### Part 1: Intro & Default Screen (Ezekiel — 1.5 min)
*(Keep the website on its default view when it first loads: **Next hour · City average (34 zones) · Thu 16 May 2019 · 12:00**)*

1. **Greet & Explain the Project (30 sec):**
   > *"Good morning/afternoon Prof. Lee. For our Data Mining project, we built a machine learning model that predicts how full on-street parking zones will be from **0% to 100%**. We trained it on **City of Melbourne 2019 in-ground parking sensor records**—42.7 million raw sensor rows across 5,013 parking bays, cleaned and aggregated into hourly zone occupancy."*
2. **Explain What the Website Is (30 sec):**
   > *"To demonstrate our trained models, we deployed this Streamlit web app. It replays our **unseen test period from May 16 to May 31, 2019**—none of these dates were ever seen by the models during training or tuning. Using the sidebar on the left, we can pick any forecast horizon, parking zone, date, and hour."*
3. **Explain the Top Banner & Default City Average (30 sec):**
   *(Point to the blue banner and the 4 scorecards)*
   > *"As shown in the banner, our best model is **Gradient Boosting**: across all 12,944 test hours, it achieves an **$R^2$ of 92.7%**, an average error (**MAE**) of **4.38 percentage points**, and an **RMSE of 6.14 percentage points**—which cuts the error by **37%** compared to guessing the same hour last week (**9.68**).*
   > *Right now, we are looking at the **City Average across all 34 zones** on Thursday, May 16 at 12:00 noon. Actual sensor occupancy was **74.2%**, and Gradient Boosting predicted **75.6%**—only **+1.4 percentage points** off. Jose will now demonstrate specific zones and forecast horizons."*

---

### Part 2: Live Interactive Walkthrough (Jose — 2.5 min)

#### Click 1 — A Busy Real Zone (Chinatown on Saturday Night)
- **What to click in the left sidebar:**
  - **Zone** → `Chinatown`
  - **Date** → `Sat 18 May 2019`
  - **Hour slider** → `20:00` (8:00 PM)
- **What to say:**
  > *"Let's test a specific busy district: **Chinatown on Saturday, May 18 at 8:00 PM**. Look at the 4 scorecards:*
  > *- If you simply guess the **Same hour last week** (our baseline on the right), it predicts **91.2%**, which is **+9.7 percentage points too high**.*
  > *- The **Actual occupancy** from the street sensors was **81.5%**.*
  > *- Our **Gradient Boosting** model predicted **84.8%** (only **+3.3 points** off), and **Linear Regression** predicted **81.8%** (+0.3 points).*
  > *Why did our models beat last week's number? Because they combine the calendar pattern with how full Chinatown was **one hour earlier** (at 7:00 PM). Below the cards, the 24-hour chart shows our blue prediction line closely tracking the black actual line across the entire day."*

#### Click 2 — Next-Day Forecast (24 Hours Ahead)
- **What to click in the left sidebar:**
  - Keep Chinatown selected, and switch **Forecast horizon** → `Next day (24 h ahead)`
- **What to say:**
  > *"What if a driver or city planner wants to predict occupancy a **full 24 hours ahead**, where we don't know what happened 1 hour ago? When I switch the horizon to **Next day (24 h ahead)**, the app loads our second set of models trained without the 1-hour lag.*
  > *As the banner shows, predicting 24 hours ahead is harder—the RMSE goes from **6.14** to **8.33 percentage points**—but it is still **14% more accurate** than the weekly baseline (**9.70**)."*

#### Click 3 — Model Limitation on a Tiny Zone (Degraves)
- **What to click in the left sidebar:**
  - Switch **Forecast horizon** back to `Next hour`
  - Change **Zone** → `Degraves`
  - Change **Hour** → `02:00` (or point to the 24-hour chart)
- **What to say:**
  > *"Finally, we also use this app to evaluate model limitations. **Degraves** is a very small zone with only **8 parking bays**, so a single car arriving or leaving jumps the occupancy rate by **12.5 percentage points**. On the 24-hour chart, you can see the black actual line is much more jagged than in large zones, and gaps appear where sensor coverage dropped below our 50% quality threshold."*

---

### Part 3: Wrap-Up & Questions for Prof. Lee (Ezekiel & Jose — 1 min)
*(Click the **"How this works"** expander at the bottom of the page so it opens on screen)*
> **Ezekiel:** *"All pipeline stages—from cleaning the 42.7 million raw records to training the models and generating our 10-page IEEE paper—are complete and verified with 82 unit tests. Feel free to pick any zone, date, or hour you'd like us to test, and we'd love your feedback on our progress and paper."*

---

## Standalone Website Demo Script — Taglish Version (Natural Consultation Flow)

### Part 1: Intro & Default Screen (Ezekiel — ~1.5 mins)
*(Leave the website on its default view when it loads: **Next hour · City average (34 zones) · Thu 16 May 2019 · 12:00**)*

1. **What our project does:**
   > *"So good morning/afternoon po, Sir. So for our Data Mining project po, gumawa po kami ng machine learning regression model na nagpe-predict kung gaano ka-puno yung mga on-street parking zones from **0% to 100%**.*
   > *So yung dataset po na ginamit namin is galing sa **City of Melbourne 2019 in-ground parking sensors**—meron po siyang **42.7 million raw sensor records** across **5,013 parking bays**, na ni-clean at in-aggregate po namin into hourly occupancy rates across 34 zones."*
2. **What this website is:**
   > *"So para ma-demonstrate po yung trained models namin, dineploy po namin itong Streamlit web app. So basically po, nire-replay po nitong website yung **unseen test set namin from May 16 to May 31, 2019**—so lahat po ng dates na nandito, hindi po nakita ng model during training or tuning. So dito po sa left sidebar, pwede po tayong pumili ng forecast horizon, parking zone, date, at tsaka hour."*
3. **The Top Blue Banner & Default View:**
   *(Point to the blue banner, then the 4 scorecards)*
   > *"So kung makikita niyo po dito sa blue banner sa taas, yung best model po namin is **Gradient Boosting**. So across all 12,944 unseen test hours, nakakuha po siya ng **$R^2$ na 92.7%**, tapos yung simple average error or **MAE** niya is **4.38 percentage points** lang, and yung **RMSE** niya is **6.14 percentage points**—so **37% more accurate** po siya (37% lower error) kumpara sa baseline na hulaan lang yung same hour last week (**9.68**).*
   > *So dito po sa default view, nakikita po natin yung **City Average across all 34 zones** nung Thursday, May 16 at 12:00 noon. So yung actual occupancy po galing sa sensors is **74.2%**, and yung prediction po ng Gradient Boosting is **75.6%**—so **+1.4 percentage points** lang po yung diperensya. So ngayon po, ipapakita naman po ni Jose kung paano siya gumagana sa specific zones at forecast horizons."*

---

### Part 2: Live Clicks & Comparisons (Jose — ~2.5 mins)

#### Click 1 — A Busy Real Zone (Chinatown on Saturday Night)
- **What to click in the left sidebar:**
  - **Zone:** `Chinatown`
  - **Date:** `Sat 18 May 2019`
  - **Hour slider:** `20:00` (8:00 PM)
- **What to say:**
  > *"So try naman po natin sa isang specific na busy zone—so piliin po natin yung **Chinatown**, tapos **Saturday, May 18 at 8:00 PM**. So tignan po natin itong 4 scorecards:*
  > *- So dito po sa pinaka-kanan, yung baseline natin na **Same hour last week**, ang hula niya is **91.2%**, so sobra po siya ng **+9.7 percentage points**.*
  > *- Samantalang yung **Actual occupancy** po sa kalsada is **81.5%** lang.*
  > *- So yung **Gradient Boosting** model po natin, ang na-predict niya is **84.8%** (**+3.3 points** lang yung layo), at yung **Linear Regression** naman po is **81.8%** (+0.3 points).*
  > *So bakit po mas dikit yung model natin kesa sa last week? Kasi po bukod sa oras at araw, tinitignan din po ng model kung gaano ka-puno yung Chinatown **1 hour ago** (nung 7:00 PM). Tapos dito po sa baba sa 24-hour chart, makikita niyo po na yung blue line ng Gradient Boosting ay dikit na dikit po sa black line na actual occupancy buong araw."*

#### Click 2 — Switching to Next-Day Forecast (24 Hours Ahead)
- **What to click in the left sidebar:**
  - Keep Chinatown selected, and click **Forecast horizon:** `Next day (24 h ahead)`
- **What to say:**
  > *"So paano naman po kung gusto nating mag-predict ng **next day o 24 hours ahead**, kung saan hindi pa natin alam yung occupancy 1 hour ago? So pag kinlick ko po itong **Next day (24 h ahead)** sa sidebar, nilo-load po niya yung pangalawang set ng models namin na tinrain nang walang 1-hour lag.*
  > *So makikita po natin sa blue banner na mas mahirap po mag-predict ng 24 hours ahead—yung RMSE po ay naging **8.33 percentage points** mula 6.14—pero **14% more accurate** pa rin po siya kesa sa weekly baseline (**9.70**)."*

#### Click 3 — Showing a Limitation (Small Zone: Degraves)
- **What to click in the left sidebar:**
  - Switch **Forecast horizon** back to `Next hour`
  - Change **Zone:** `Degraves`
  - Change **Hour:** `02:00` (and point to the 24-hour line chart)
- **What to say:**
  > *"So last po, ginagamit din po namin itong app para makita yung limitations ng model. So itong **Degraves** po ay sobrang liit na zone na may **8 parking bays** lang—so pag may isang kotse lang na pumarada o umalis, tumatalon agad ng **12.5 percentage points** yung occupancy rate. Kaya po dito sa 24-hour chart, makikita niyo po na mas lubak-lubak yung black actual line, at may mga putol o gaps po pag bumababa sa 50% yung sensor coverage."*

---

### Part 3: Wrap-Up (Ezekiel — ~30 secs)
*(Click **"How this works"** at the bottom of the page)*
> **Ezekiel:** *"So ayun po Sir, tapos na po lahat ng stages ng pipeline namin—mula sa pag-clean ng 42.7 million records hanggang sa training, testing, at yung 10-page IEEE paper po namin. So kung may gusto po kayong i-test na zone, date, or oras dito sa website, pwede po nating i-click ngayon, and open po kami sa feedback niyo. Thank you po!"*

---

## Possible Q&A Portion (Taglish Script — Ready to Read)

Here are the most likely questions Prof. Lee might ask during or right after the website demo, with natural Taglish answers starting with *"So..."*:

### Q1: "Ano yung accuracy rate ng model niyo?" (What is the accuracy of your model?)
> **Answer:** *"So Sir, since **regression** problem po ito—kasi nagpe-predict po tayo ng continuous percentage from 0% to 100% at hindi classification—tatlo po yung metrics na ginamit namin:*
> 1. *So una po, yung **$R^2$ score** ng best model namin (Gradient Boosting) is **0.927 or 92.7%**, ibig sabihin po na-e-explain niya yung 92.7% ng pagbabago sa parking occupancy.*
> 2. *So pangalawa po, yung **MAE (Mean Absolute Error)** niya is **4.38 percentage points**—so on average po, nagkakamali lang yung model ng around **4.4%** mula sa totoong occupancy (so parang ~95.6% po siyang dikit sa actual).*
> 3. *So pangatlo po, yung **RMSE (Root Mean Squared Error)** niya is **6.14 percentage points**."*

### Q2: "Ano yung 37% sa Next Hour at 14% sa Next Day na nasa blue banner?"
> **Answer:** *"So Sir, yung **37%** at **14%** po sa banner ay hindi po yung accuracy mismo, kundi kung ilang percent po **nabawasan yung error (error reduction)** ng model namin kumpara sa baseline na 'Same hour last week'.*
> - *So sa **Next Hour**, yung error ng baseline is **9.68**, tapos yung Gradient Boosting namin is **6.14**—so nabawasan po niya yung error ng **37%** ($\frac{9.68 - 6.14}{9.68} = 37\%$).*\
> - *So sa **Next Day (24 hours ahead)** naman po, yung baseline is **9.70** at yung model namin is **8.33**—so kahit isang buong araw ahead yung hula, **14% lower error** pa rin po siya."*

### Q3: "Ano yung pinagkaiba ng RMSE at MAE? Bakit RMSE (6.14) yung pinapakita niyo sa website kung mas mababa pala yung MAE (4.38)?"
> **Answer:** *"So Sir, yung **MAE (4.38)** po kasi ay simple average lang ng lahat ng errors—so pantay lang po yung tingin niya sa maliit at malaking pagkakamali.*
> *Samantalang yung **RMSE (6.14)** po, ini-square po muna niya yung bawat error bago i-average, kaya **mas pinaparusahan po ng RMSE yung malalaking sablay** (halimbawa pag rush hour).*
> *So sa parking po kasi, okay lang kung sabihin ng app na 50% full pero 54% pala (4 points error), makakaparada pa rin yung driver. Pero pag sinabi ng app na 60% full tapos 95% full pala (35 points error), mai-stuck po yung driver. Kaya **RMSE** po yung ginawa naming main metric para siguradong walang malalaking sablay yung model, at standard din po siya sa course book natin (Maheshwari)."*

### Q4: "Bakit wala yung Random Forest dito sa website? Di ba nasa title/paper niyo yun?"
> **Answer:** *"So Sir, kasama po yung **Random Forest** sa full training at evaluation namin sa paper (nakakuha po siya ng **6.46 RMSE**, pangalawa sa Gradient Boosting na **6.14**).*
> *So kaya lang po hindi namin sinama yung Random Forest file sa live website deployment ay dahil umaabot po ng **~21 MB bawat model file** yung Random Forest (100 deep trees), samantalang yung Gradient Boosting ay **0.9 MB** lang at mas mataas pa po yung accuracy. Pero nasa local code (`tools/demo_predict.py`) at GitHub Release po namin yung saved Random Forest model."*

### Q5: "Paano niyo nasigurado na walang daya (data leakage) yung pag-train at pag-test?"
> **Answer:** *"So dalawang bagay po Sir:*
> 1. *So una po, **time-based split** po yung ginamit namin at hindi random shuffle: nag-train po kami sa **March to April 2019**, nag-tune sa **May 1 to 15**, at nag-test dito sa **May 16 to 31**. Kaya hindi po kailanman nakasilip sa future yung model.*
> 2. *So pangalawa po, lahat ng input features—gaya ng `occ_lag_1h` (occupancy 1 hour ago), `occ_lag_24h`, at `occ_lag_168h`—ay alam na po bago pa magsimula yung oras na pine-predict."*

### Q6: "Hindi ba parang nandadaya yung `occ_lag_1h` (occupancy 1 hour ago) kaya mataas yung accuracy?"
> **Answer:** *"So hindi po Sir, kasi sa totoong buhay po, kung gusto ng driver malaman kung puno yung parking mamayang **8:00 PM**, by **7:59 PM** alam na po ng sensor system kung gaano ka-puno nung **7:00 PM** (`occ_lag_1h`).*
> *Pero para ma-prove po na hindi lang umaasa sa 1-hour lag yung model namin, gumawa rin po kami ng **Next-day (24 hours ahead)** model kung saan tinanggal po namin yung `occ_lag_1h`, at panalo pa rin po siya laban sa baseline (**8.33** vs **9.70** RMSE)."*

### Q7: "Ano yung mga input features na ginamit ng model para mag-predict?"
> **Answer:** *"So **8 features** lang po lahat Sir:*
> - *4 na calendar features: **hour of day** (0–23), **day of week** (Mon–Sun), **is_weekend**, at **is_holiday**.*
> - *1 location feature: **zone_id** (kung aling parking zone sa Melbourne).*
> - *At 3 lag features (past occupancy ng parehong zone): **1 hour ago**, **24 hours ago (yesterday)**, at **168 hours ago (same hour last week)**.*
> *Sa feature importance po namin, yung pinaka-malaking tulong ay yung **occupancy 1 hour ago**, pangalawa yung **hour of day**, at pangatlo yung **same hour last week**."*

### Q8: "Bakit Gradient Boosting yung nanalo over Random Forest at Linear Regression?"
> **Answer:** *"So yung **Linear Regression** po kasi (6.81 RMSE), nag-a-assume ng straight-line / additive relationship lang. Yung **Random Forest** naman po (6.46 RMSE), nag-a-average ng 100 independent decision trees.*
> *Samantalang yung **Gradient Boosting** po (**6.14 RMSE**), sunod-sunod (sequential) po niyang tine-train yung trees kung saan bawat bagong tree ay kino-correct yung pagkakamali (residuals) ng naunang tree—kaya mas nahuli po niya yung eksaktong interaction ng zone, oras, at previous occupancy."*

### Q9: "Paano niyo kinompute yung Occupancy Rate (0–100%) mula sa raw sensor data?"
> **Answer:** *"So sa raw CSV po kasi ng Melbourne, walang column na `occupancy_rate`. Ang meron lang po ay `ArrivalTime`, `DepartureTime`, at `VehiclePresent` (True pag may kotse, False pag bakante).*
> *So ang ginawa po namin, hinati (clipped) po namin bawat record sa 60-minute windows, tapos kinompute po namin:*
> $$\text{Occupancy Rate} = \frac{\text{Occupied Bay-Minutes (VehiclePresent = True)}}{\text{Total Monitored Bay-Minutes (True + False)}} \times 100$$
> *So pag patay o walang report yung sensor sa isang oras (coverage < 50%), ginagawa po naming **blank / NaN** at hindi 0%, kasi ang patay na sensor ay hindi ibig sabihin bakante yung parking."*

### Q10: "Bakit may mga putol (gaps) o `n/a` sa ibang oras pag nag-click sa website?"
> **Answer:** *"So yun po yung tinatawag naming **low sensor coverage (< 50%)**. Pag wala pang kalahati ng parking bays sa isang zone yung nag-report sa oras na yun (halimbawa nag-reset yung sensor), hindi po namin siya hinuhulaan as 0% para hindi ma-loko yung model at hindi maging biased yung evaluation."*

### Q11: "Bakit March to May 2019 (3 months) lang yung ginamit niyo at hindi buong 2019?"
> **Answer:** *"So yung buong 2019 dataset po kasi ay **42.7 million rows (7.45 GB CSV)**, at in-inspect at ni-profile po namin yung buong file na yun sa FR-1 at FR-2. Pero para po sa modeling scope (FR-3) at dahil **5.8 GB RAM** lang po yung isang laptop namin, kinuha po namin yung full 3 months ng **March to May 2019** (10.1 million raw rows na naging **67,471 hourly zone windows**), na sapat na sapat po para sa train, validation, at test."*

### Q12: "Paano ito magagamit sa Pilipinas (halimbawa sa Manila o Makati)?"
> **Answer:** *"So yung pipeline po na ginawa namin ay pwedeng i-reuse sa Pilipinas kahit walang in-ground street sensors—halimbawa po sa mga parking areas na may **RFID / ticket barriers, CCTV camera counters, o smart parking apps** sa BGC, Makati, o malls. Basta may arrival at departure timestamps per zone, gagana po agad itong model namin."*

### Q13: "Ano yung Confidence Level ng model niyo?" (Asked by classmates / Prof)
> **Why they ask this:** Classmates doing **Classification** (like image detection or spam detection) have a *"Confidence Score"* (e.g., `"Occupied: 92% confidence"`). Because our project is **Regression** (predicting an exact number from 0% to 100%), regression does not output a class probability—instead, we measure **Empirical Confidence Intervals (margin of error)** across our 12,944 test predictions!
>
> **Taglish Answer (Ready to Read):**
> *"So since **Regression** model po yung sa amin at hindi Classification, hindi po siya naglalabas ng class probability score—kundi **Confidence Interval o Margin of Error** po sa 12,944 test predictions namin:*
> - *So sa **68% Confidence Level**: yung prediction po ng Gradient Boosting ay nasa loob ng **$\pm 5$ percentage points** mula sa actual occupancy.*
> - *So sa **90% Confidence Level**: yung prediction po namin ay nasa loob ng **$\pm 9.85$ (or ~10) percentage points** mula sa actual (**90.4%** ng lahat ng test hours ay pasok sa $\pm 10$ points).*
> - *So sa **95% Confidence Level**: yung prediction po namin ay nasa loob ng **$\pm 12.7$ percentage points**.*
> *At kung overall goodness-of-fit naman po, yung **$R^2$ score** po namin is **92.7%**, at yung average error (**MAE**) ay **4.38 percentage points** lang."*

---

## Part 1 (Alternative): 5–10 Minute Progress Consultation (With Terminal + Website)

### Flow & Roles

| # | Part | Speaker | Time |
|---|---|---|---|
| 1 | Project overview (1 paragraph) | Ezekiel | 1 min |
| 2 | Progress report (CRISP-DM stages done) | Ezekiel | 1.5 min |
| 3 | Live Demo A: Terminal model run | Ezekiel | 1.5 min |
| 4 | Live Demo B: Streamlit website walkthrough | Jose | 2 min |
| 5 | Headline results summary | Jose | 0.5 min |
| 6 | Consultation questions for Prof. Lee | Both | 1–3 min |

---

### 1. Project Overview (Ezekiel — 1 min)
> *"Good morning/afternoon Prof. Lee. For our Data Mining project, we predict how full on-street parking zones will be in the **next hour** as a regression problem (0 to 100% occupancy). We use real in-ground sensor records from the City of Melbourne (2019, 42.7 million rows across 5,013 parking bays). Following CRISP-DM, we compare Random Forest, Gradient Boosting, and Linear Regression against time-series baselines."*

### 2. Progress So Far (Ezekiel — 1.5 min)
You can show `TASKS.md` or the repository structure while summarizing:
- **Data Understanding & Cleaning (FR-1 to FR-3):** Streamed the 42.7M-row dataset, profiled data quality issues (comma-formatted durations $\ge 1,000$ mins, reversed timestamps, duplicates, unmonitored midnight-to-midnight sensor resets), and applied 9 automated cleaning rules (`src/clean.py`).
- **Occupancy Aggregation & Features (FR-4 to FR-5):** Clipped bay status intervals to 60-minute windows across 36 zones for March–May 2019 (`data/shared/occupancy.parquet`), then engineered calendar features and 1h / 24h / 168h (1-week) lags (`src/features.py`).
- **Time-Based Split & Modeling (FR-6 to FR-8):** Chronological split (Train: Mar–Apr, Validation: May 1–15, Test: May 16–31) with zero data leakage. Trained and tuned Random Forest, Gradient Boosting, and One-Hot Linear Regression (`src/train.py`).
- **Evaluation & Verification (FR-9 to FR-12):** Evaluated on the unseen test set (`reports/evaluation.md`), built a live Streamlit deployment app (`app/app.py`), drafted the 10-page IEEE paper (`paper/paper_ieee.pdf`), and wrote **82 automated unit tests** (`pytest`).

---

### 3. Live Demo A: Terminal Model Prediction (Ezekiel — 1.5 min)

Open a terminal in the repository root and run:
```powershell
.\.venv\Scripts\python.exe -m tools.demo_predict
```
*(Note: If `data/processed/features.parquet` or `models/*.joblib` are not on the presentation laptop yet, download `models.zip` and `features.parquet` from GitHub Release `v1.0`, or run `python -m src.features` and `python -m src.train` tonight).*

**What it prints:**
```text
Zone: Chinatown   Hour: 2019-05-18 20:00   (28 bays)
Inputs the model sees (all known before this hour):
  hour           20
  day_of_week    5
  is_weekend     1
  is_holiday     0
  zone_id        2
  occ_lag_1h     75.8
  occ_lag_24h    91.7
  occ_lag_168h   91.2

  Actual                 81.5 %
  Same hour last week    91.2 %
  Gradient Boosting      84.8 %
  Random Forest          86.9 %
  Linear regression      81.8 %

Whole test period (16-31 May, 12,944 zone-hours never seen in training):
  Same hour last week  RMSE  9.68 pp
  Gradient Boosting    RMSE  6.14 pp
  Random Forest        RMSE  6.46 pp
  Linear regression    RMSE  6.81 pp
```

**What to say while it runs:**
> *"This script loads our saved `.joblib` models directly from disk and feeds them a test-set window—Chinatown on Saturday, May 18 at 8:00 PM. Every input shown here is known before 8:00 PM, so there is no future leakage. Guessing the same hour last week gave 91.2%, while actual occupancy was 81.5% and Gradient Boosting predicted 84.8%. Across all 12,944 unseen test windows, Gradient Boosting achieves an RMSE of 6.14 percentage points."*

If Prof. Lee asks to test another zone/time on the spot:
```powershell
.\.venv\Scripts\python.exe -m tools.demo_predict --zone "Queensberry" --when "2019-05-21 12:00"
```

---

### 4. Live Demo B: How to Present the Website (Jose — 2 min)

- **Live URL:** https://parking-occupancy-tup.streamlit.app *(Open 5 minutes early so it wakes up from sleep!)*
- **Offline Backup:** Run `.\.venv\Scripts\python.exe -m src.demo_data` once tonight, then run `.\.venv\Scripts\streamlit run app/app.py` to open `http://localhost:8501` without internet.

#### What is on the Website Screen
- **Think of the site as a "Time Machine for the Unseen Test Set (16–31 May 2019)".**
- **Left Sidebar:** Controls for **Forecast horizon** (`Next hour` vs `Next day (24 h ahead)`), **Zone** (`City average (34 zones)` or any of the 34 individual zones), **Date** (16–31 May 2019), and **Hour** (`0:00` to `23:00`).
- **Top Blue Banner:** Shows overall test accuracy gain (`37% more accurate` than the weekly baseline for next-hour, or `14% more accurate` for next-day).
- **4 Scorecards:**
  1. **Actual occupancy:** Real sensor rate + color gauge (`Plenty of space` <50%, `Getting busy` 50–85%, `Nearly full` 85%+).
  2. **Gradient Boosting (best):** Highlighted in blue, with error badge (`pp vs actual`).
  3. **Linear regression:** Second model + error badge.
  4. **Same hour last week:** Baseline + error badge.
- **Bottom Line Chart ("The whole day"):** All 24 hours of the selected day (thick black line = Actual, blue line with dot = Gradient Boosting, orange = Linear regression, dashed grey = Last week).

#### Step-by-Step Clicks & Script for Jose

1. **Step 1 — Default View (Don't click anything yet):**
   - Defaults to: `Next hour` · `City average (34 zones)` · `Thu 16 May 2019` · `12:00`.
   - **Say:** *"This web app replays our unseen test period from May 16 to May 31, 2019. At the default city average at 12 noon, actual occupancy was **74.2%**, and Gradient Boosting predicted **75.6%**—only **+1.4 percentage points** off. Below the cards, the 24-hour chart shows how the blue model line tracks the black actual curve from midnight to midnight."*
2. **Step 2 — Pick a Busy Real Zone (Chinatown, Saturday Night):**
   - In the left sidebar, select:
     - **Zone:** `Chinatown`
     - **Date:** `Sat 18 May 2019`
     - **Hour:** `20:00`
   - **Say:** *"If a driver checks a busy nightlife zone like Chinatown on Saturday at 8 PM, the 'same hour last week' baseline guessed **91.2%** (+9.7 pp off). Because our model sees that occupancy an hour earlier was lower (75.8%), Gradient Boosting adjusts down to **84.8%** vs the actual **81.5%** (+3.3 pp)."*
3. **Step 3 — Switch to Next-Day Forecast (24 Hours Ahead):**
   - Keep Chinatown selected, and in the left sidebar click:
     - **Forecast horizon:** `Next day (24 h ahead)`
   - **Say:** *"If we need to forecast a full 24 hours ahead without using the previous hour's sensor reading, we switch to 'Next day'. Across the whole test set, RMSE moves from **6.14** to **8.33** percentage points—still beating the weekly baseline (**9.70**)."*
4. **Step 4 — Show a Small Zone / Limitation (Degraves):**
   - Switch **Forecast horizon** back to `Next hour`, and select **Zone:** `Degraves`.
   - **Say:** *"We also use the app to inspect model limitations. Degraves only has 8 parking bays, so 1 car leaving changes occupancy by 12.5 percentage points. You can see the black actual line is much more jagged, and gaps appear in hours where sensor coverage dropped below 50%."*

---

### 5. Questions to Ask Prof. Lee During Consultation (Both — 1–3 min)
1. **Paper Title:** Should we keep our approved title (*"Parking Space Occupancy Prediction Using Machine Learning"*), or use a system-oriented title?
2. **Granularity & Scope:** Are our 34 Melbourne zones and 3-month scope (Mar–May 2019, ~10.1M raw records → 67k zone-hours) sufficient for the final paper, or would you like any adjustments?
3. **IEEE Template:** We formatted `paper/paper_ieee.pdf` in standard two-column IEEE conference format (10 pages body + references on page 11). Do you have a specific `.docx` template you prefer us to use?
4. **Final Presentation:** For the final defense, how many minutes will each group have, and should we include both the slide deck (`presentation/slides.pptx`) and the live demo?

---

## Part 2: Full Slide Deck Guide (For Final Presentation Later)

When you present the full 25-slide deck (`presentation/slides.pptx`), use this run of show and Q&A table:

| Section | Slides | Speaker | Time |
|---|---|---|---|
| Intro, Problem, Objectives, CRISP-DM | 1–4 | Ezekiel | 3 min |
| The Data (42.7M rows, comma bug story) | 5–6 | Ezekiel | 2 min |
| Data Preparation (R1–R9, coverage) + EDA | 7–9 | **Jose** | 4 min |
| Features, Time-based Split, Models & Tuning | 10–13 | Ezekiel | 5 min |
| Test Results, Error by Hour/Zone, Importance | 14–20 | **Jose** | 6 min |
| Next-Day Forecast Comparison | 21 | Ezekiel | 1 min |
| Live Streamlit Demo | 22 | **Jose** | 3 min |
| Conclusion, Recommendations, Q&A | 23–25 | Ezekiel → Both | 1 min + Q&A |

### Quick Q&A Cheat Sheet

| Likely Question | Concise Answer |
|---|---|
| **Why not deep learning / LSTM?** | Literature on tabular parking sensor data (Section III) shows tree ensembles match or beat deep models while training much faster, requiring less memory (6 GB RAM constraint), and offering clear feature importances. |
| **Isn't the 1-hour lag (`occ_lag_1h`) cheating / leakage?** | No—for a 1-hour-ahead forecast made at time $t-1$, occupancy at $t-1$ is already observed. We also trained a 24-hour-ahead model without `occ_lag_1h` (T11), and it still beats every baseline (RMSE 8.33 vs 9.70). |
| **Why not k-fold cross-validation?** | Random k-fold shuffles time, letting the model peek at future hours to predict the past (data leakage). We used a strict chronological train / validation / test split (Bergmeir & Benítez). |
| **How do you distinguish an empty bay from a dead sensor?** | Each record has `VehiclePresent` (true/false) from arrival to departure. Both true and false count as *monitored bay-minutes*; unrecorded gaps count as unmonitored. Windows with $<50\%$ monitored coverage are set to `NaN`, never `0%`. |
| **Why did Gradient Boosting beat Random Forest?** | Boosting trains trees sequentially on the residuals of prior trees, capturing sharp interactions between `occ_lag_1h`, `hour`, and `zone_id`. RF averages independent trees (RMSE 6.14 vs 6.46). |
| **Why exclude Kensington and East Melbourne?** | Kensington has only 1 bay (jumping between 0% and 100%), and 86 of 133 bays in East Melbourne only came online in May (the validation/test month), which would skew train-test comparability. |
