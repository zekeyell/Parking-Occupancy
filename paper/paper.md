# Parking Space Occupancy Prediction Using Machine Learning

<!-- Living draft. Format follows the TUP BSCS DA reference papers (IEEE conference style).
     All sections drafted (2026-10-27). Export to Prof. Lee's IEEE template near submission (T17). -->
Ezekiel Jairus Solitario
College of Science – BSCS 3A
Technological University of the Philippines – Manila
Manila, Philippines
ezekieljairus.solitario@tup.edu.ph

Jose Salvador Rentoria
College of Science – BSCS 3A
Technological University of the Philippines – Manila
Manila, Philippines
josesalvador.rentoria@tup.edu.ph

---

**Abstract**—Drivers searching for on-street parking add to congestion, and cities have few ways to anticipate where spaces will be scarce. This study predicts the hourly occupancy rate of on-street parking zones from the City of Melbourne's 2019 in-ground sensor data. The raw data contain no occupancy figure, only 42.7 million status periods of individual bays, so a tested pipeline was built to clean the periods for March to May 2019 and convert them into the share of monitored bay-time that was occupied, per zone and hour. Calendar, zone, and past-occupancy features were then used to train Random Forest, Gradient Boosting, and linear regression models, following CRISP-DM. The models were tuned on early May and tested on the last two weeks of May, which were not used for any earlier decision. On the test set, Gradient Boosting predicted next-hour occupancy for 34 zones with an RMSE of 6.14 and an MAE of 4.38 percentage points (R² = 0.927), 37% lower in RMSE than predicting the value of the same hour one week earlier (9.68). The Random Forest (6.46) and linear regression (6.81) also beat every baseline. The occupancy of the previous hour was the most important feature, and errors were largest in zones with few bays. Forecasting a full day ahead raised the error to 8.33, still below the weekly baseline. A Streamlit interface deploys the saved models as a test-period replay, allowing a user to inspect a zone, date, hour, and forecast beside the actual value and weekly baseline.

**Keywords**—parking occupancy, regression, random forest, gradient boosting, linear regression, smart parking, data mining

## I. Introduction

Drivers searching for on-street parking spend time cruising, which adds to traffic congestion and emissions [6]. Parking authorities, in turn, have limited means of anticipating demand by area and hour. Cities that have installed in-ground bay sensors now hold years of records describing when each bay was occupied, which makes it possible to learn recurring demand patterns from history.

This study uses the City of Melbourne On-street Car Parking Sensor Data for 2019 to predict the occupancy rate of on-street parking per zone and time window. The raw data does not contain an occupancy figure; it records status periods for individual bays. The core of the work is therefore a reproducible pipeline that transforms these records into an hourly occupancy rate, engineers time and location features, and trains Random Forest and Gradient Boosting regressors, with linear regression as a statistical reference, that are evaluated on later, unseen periods against simple baselines.

The objectives of the study are:
1. To transform event-level parking sensor records into a continuous occupancy-rate dataset per zone and time window.
2. To train and compare Random Forest and Gradient Boosting regressors against linear regression, a training-mean baseline, and a same-hour-last-week baseline.
3. To evaluate the models with a time-based split using RMSE and MAE in occupancy percentage points.
4. To identify which features drive occupancy and where predictions fail.
5. To deploy the saved models in a simple interface that demonstrates model predictions for a real-world parking-use scenario.

Although the data come from Melbourne, the problem is shared by dense Philippine city centers such as Manila and Makati, where on-street parking is scarce and drivers searching for a space add to already heavy traffic. The study does not use Philippine data; it shows what a city could learn once such sensor records exist.

## II. Background

### A. Parking Occupancy
The occupancy of on-street parking is the share of the available spaces that are in use. In Melbourne, many on-street bays have an in-ground sensor that detects whether a vehicle is present. Each sensor reports a series of status periods, each saying that the bay was occupied or vacant from one time to another, and restarts its recording at midnight [14]. A single bay is either full or empty at any moment, so its state is too noisy to predict usefully; grouping bays into zones and predicting the occupied share of the zone is the common approach [7], [14].

Parking demand follows people's routines. Commuters, shoppers, and evening visitors arrive at similar times on similar days, so occupancy tends to rise and fall in a daily cycle that differs between weekdays and weekends and repeats from week to week. This regularity is what makes the rate predictable from the hour, the day of the week, and recent and past values, and it is why the occupancy one week earlier is a strong baseline.

The occupancy rate of zone *i* in time window *t* is defined as:

Occupancy(i, t) = (minutes occupied in window t for zone i) / (bay-minutes monitored in window t for zone i) × 100%

Monitored bay-minutes are the minutes in which a sensor reported a bay as either occupied or vacant. Minutes in which a sensor reported nothing are left out of both the numerator and the denominator (Section IV-C3).

### B. Random Forest Regressor
A Random Forest is an ensemble of decision trees, each trained on a bootstrap sample of the data with a random subset of features considered at each split. Each regression tree chooses splits that minimize the variance of the target in the child nodes. The forest's prediction is the average of its *T* trees:

ŷ = (1/T) Σ_t f_t(x)

### C. Gradient Boosting Regressor
Gradient Boosting builds trees sequentially, with each new tree fitted to the residual errors of the current ensemble:

F_m(x) = F_(m−1)(x) + η · h_m(x)

where η is the learning rate and h_m is the m-th tree.

### D. Linear Regression
Linear regression, used here as a statistical reference model, predicts the target as a weighted sum of the inputs, y = β_0 + Σ_j β_j x_j, with the weights chosen to minimize the squared error on the training data (ordinary least squares). Categorical inputs enter as dummy variables [17].

### E. Evaluation Metrics

RMSE = √( (1/n) Σ (y_i − ŷ_i)² )
MAE = (1/n) Σ |y_i − ŷ_i|

Both are expressed in occupancy percentage points. Predictive accuracy and the confusion matrix, the usual measures for data mining models [17], apply to classification. This study predicts a continuous rate, so it uses error measures instead: MAE gives the typical size of an error, and RMSE penalizes large errors more heavily.

### F. Technology Used
Python, pandas, NumPy, PyArrow (Parquet files), scikit-learn (models and tuning), joblib (saved models), Matplotlib and Seaborn (figures), PyYAML (configuration), pytest (unit testing), and Streamlit with Altair (the deployed interface).

## III. Review of Related Literature

### A. The Cost of Searching for Parking
Shoup [6] reviewed studies of downtown traffic conducted between 1927 and 2001 and found that the share of traffic made up of drivers cruising for curb parking ranged from 8 to 74 percent, with average search times of 3.5 to 14 minutes per driver. Cruising adds to congestion, fuel use, and emissions without moving anyone closer to a destination. Information about where parking is likely to be free is therefore valuable to both drivers and parking authorities, and it motivates the prediction task addressed in this study.

### B. Machine Learning for Parking Occupancy Prediction
Early sensor-based work by Vlahogianni et al. [7] built a real-time prediction system from a network of on-street parking sensors divided into four regions. They used survival models to estimate how long a free space would stay free and genetically optimized multilayer perceptrons to forecast regional occupancy rates up to 30 minutes ahead from 1-minute data. Their work established region-level occupancy rate, rather than the state of a single bay, as a practical prediction target.

Several comparative studies found that tree-based models perform as well as or better than neural networks on this problem. Zheng et al. [8] compared regression trees, neural networks, and support vector regression on parking data from San Francisco and Melbourne and found the regression tree to be the most accurate, a result also summarized by [12]. Awan et al. [10] compared multilayer perceptrons, k-nearest neighbors, decision trees, random forests, and a voting ensemble on the Santander smart-city parking dataset and found that the simpler models, including Random Forest, outperformed the multilayer perceptron regardless of data set size. Inam et al. [12] combined parking occupancy with pedestrian, weather, and traffic data and compared seven models, including Random Forest, gradient boosting, and AdaBoost; Random Forest gave the best results, and every external data source improved prediction. Provoost et al. [11] predicted parking occupancy with random forests and neural networks using traffic cameras and weather forecasts as inputs and reported a mean squared error of 7.18 at a 60-minute horizon; because that error is expressed on their study's own occupancy scale, it is not directly comparable with the errors reported here.

Gradient boosting has also been applied directly to Melbourne's on-street data. Alajali et al. [9] combined Melbourne parking sensor records with pedestrian and traffic counts to predict available parking in 15-minute intervals, including on holidays and during special events, and found Gradient Boosting Regression Trees more accurate than a single regression tree and support vector regression.

More recent work has moved toward deep spatio-temporal models. Yang et al. [13] combined graph convolutional networks with LSTM to predict block-level occupancy in downtown Pittsburgh from parking meter transactions, traffic speed, and weather, reaching a mean absolute percentage error of 10.6% 30 minutes ahead and outperforming LSTM and Lasso baselines. Cao et al. [15] surveyed machine learning techniques for parking forecasting and noted the shift from classical models to deep learning, along with persistent issues of data availability and model transferability.

### C. Studies Using the City of Melbourne Sensor Data
Shao et al. [14] used 35.9 million records of the 2017 edition of the same City of Melbourne on-street sensor dataset to train a transfer learning model (FADACS) that predicts occupancy in a town without historical sensor data. Two of their observations are directly relevant to this study. First, they report that each sensor records both occupied and unoccupied periods and restarts its recording at midnight, which matches the status-period structure of the 2019 data described in Section IV-B and means that a period may be split at midnight by the sensor rather than by the vehicle. Second, because the state of a single bay is noisy, they grouped nearby bays with the same restrictions and predicted the occupancy rate of the group, the same reasoning behind predicting occupancy per zone in this study.

### D. Evaluating Predictions on Time-Ordered Data
Parking occupancy is a time series, so random train–test splits let a model learn from observations that follow the ones it is tested on. Bergmeir and Benítez [16] examined cross-validation for time series predictor evaluation and recommended blocked schemes that keep contiguous segments of time together. This study follows that principle by training on earlier weeks and testing on later, unseen weeks (FR-6), and by tuning hyperparameters without using the test period.

### E. Synthesis
TABLE I. SUMMARY OF RELATED STUDIES

| Study | Data | Target | Methods | Main finding |
|---|---|---|---|---|
| Vlahogianni et al. [7] | On-street sensors, 1-min data | Regional occupancy rate, ≤ 30 min ahead | Survival models, MLP | Regional occupancy is predictable from short history |
| Zheng et al. [8] | San Francisco, Melbourne | Occupancy rate | Regression tree, NN, SVR | Regression tree most accurate |
| Alajali et al. [9] | Melbourne sensors, pedestrian and traffic counts | Availability, 15-min intervals | GBRT, regression tree, SVR | GBRT most accurate; pedestrian data helps |
| Awan et al. [10] | Santander | Availability | MLP, KNN, DT, RF, voting | Simpler models, including RF, beat MLP |
| Provoost et al. [11] | Traffic cameras, weather | Occupancy, 60 min ahead | RF, NN | MSE 7.18 at 60 min |
| Inam et al. [12] | Parking, pedestrian, weather, traffic | Availability | MLP, RF, DT, KNN, GB, AdaBoost, SVC | RF best; all external sources help |
| Yang et al. [13] | Pittsburgh meters, traffic speed, weather | Block occupancy, 30 min ahead | GCNN-LSTM | MAPE 10.6%, beats LSTM and Lasso |
| Shao et al. [14] | Melbourne 2017 sensors, POI, weather | Group occupancy rate | GAN-based transfer learning | Grouping bays reduces sensor noise |

Three points emerge from the literature. First, tree ensembles, Random Forest in particular, are consistently competitive with or better than neural networks on tabular parking data, which supports the choice of Random Forest and Gradient Boosting for this study. Second, aggregating bays into groups and predicting an occupancy rate is a common and effective way to handle noisy sensor states. Third, few of the studies reviewed here describe in detail how raw sensor events are converted into occupancy, compare against simple seasonal baselines, or state how the evaluation respects time order. This study addresses those gaps with a documented, tested pipeline from the raw 2019 Melbourne status periods to hourly zone occupancy, a strictly time-based evaluation, and explicit comparison against training-mean and same-hour-last-week baselines.

## IV. Experiments

This study adapts the Cross-Industry Standard Process for Data Mining (CRISP-DM) [17], which has six phases: business (domain) understanding, data understanding, data preparation, modeling, evaluation, and deployment. Sections IV-A to IV-F follow all six phases.

### A. Domain Understanding
The users of an occupancy forecast are drivers, who could be guided to zones where spaces are likely to be free, and parking authorities, who plan enforcement, pricing, and capacity. Both need to know how full an area will be at a given hour rather than whether one particular bay will be free. The data mining task was therefore defined as regression: predicting the occupancy rate (0–100%) of a zone for a one-hour window. The zone is the precinct (AreaName) recorded with each sensor, and the main forecast horizon is the next hour, which suits real-time guidance; a next-day horizon, which suits planning, is reported as a comparison.

A model is useful only if it predicts better than simple rules that need no learning. The success criterion was set before modeling: the models must have a lower RMSE and MAE than the occupancy of the same zone and hour one week earlier, on a later period that was not used to build or tune them. The work also had a practical constraint: the full pipeline had to run on a laptop with about 6 GB of memory, so the raw data were processed in chunks and the study period was limited to three months.

### B. Data Understanding
The dataset is the City of Melbourne On-street Car Parking Sensor Data – 2019, obtained from the City of Melbourne Open Data portal. It was distributed as a single CSV file of approximately 7.45 GB (717 MB compressed). Because of its size, the file was read directly from the compressed archive in chunks of one million rows rather than being loaded into memory at once.

Each record describes one status period of one parking bay. It has 20 fields, including the sensor device ID (DeviceId), the bay ID (BayId), the start and end of the period (ArrivalTime, DepartureTime), its length in minutes (DurationMinutes), the precinct (AreaName), the street and cross streets, the parking restriction sign, and two flags, InViolation and VehiclePresent.

The file contains 42,672,743 records covering 1 January 2019 to 31 December 2019, from 5,013 bays (6,665 sensor devices, as some devices were replaced during the year) in 37 named areas on 123 streets. Table II summarizes the data quality findings.

TABLE II. DATA UNDERSTANDING SUMMARY (FR-1, FR-2 PROFILE)

| Item | Value |
|---|---|
| Records | 42,672,743 |
| Fields | 20 |
| Period | 2019-01-01 to 2019-12-31 |
| Bays / devices | 5,013 / 6,665 |
| Areas / streets | 37 / 123 |
| VehiclePresent = true | 22,591,812 (52.9%) |
| VehiclePresent = false | 20,080,931 (47.1%) |
| InViolation = true | 1,558,893 (3.7%) |
| Missing Sign / SignPlateID | 15,022,691 (35.2%) |
| Missing AreaName | 18,229 (0.04%) |
| DepartureTime earlier than ArrivalTime | 166 |
| Negative DurationMinutes | 165 (min −493,289) |
| Zero-length periods (DepartureTime = ArrivalTime) | 21,046 |
| Maximum DurationMinutes | 468,273 (≈ 325 days) |
| Periods of 999 minutes or longer | 11,729 |
| DurationMinutes differing from DepartureTime − ArrivalTime by > 1 min | 0 |
| Records with AreaName = "All" | 2,042,347 (4.8%), 416 bays |
| Exact duplicate records | ≥ 333 (lower bound: counted within 1-million-row chunks) |

Three findings shape the data preparation. First, nearly half of the records have VehiclePresent = false, which shows that each record is a status period of a bay, occupied or vacant, rather than a vehicle stay. Only occupied periods contribute to occupied minutes, while both kinds show that a bay was being monitored. Second, durations are consistent with the timestamps in every record, but the distribution has a long tail: 11,729 periods last at least 999 minutes and the longest lasts about 325 days. Such periods, together with the reversed, negative, and zero-length ones, require explicit rules in the cleaning stage. Durations of 1,000 minutes or more are written with a thousands separator (e.g. "1,440") and must be parsed accordingly. Third, 4.8% of the records carry the area name "All". Its 416 bays never appear under any other area and lie mainly on Albert Street, Jolimont Street, Terrace and Road, and Wellington Parade South. Because these bays never appear under another area, they cannot be reassigned, so "All" is kept as one additional zone.

The data describe parking bays, not people. They contain no license plates, payment details, or other information about drivers, so the study raises no personal data privacy concerns [17].

### C. Data Preparation
Data preparation turns the raw status periods into an hourly occupancy rate for each zone. It has three steps: scope selection (FR-3), cleaning (FR-2), and occupancy computation (FR-4). An exploratory analysis of the result (Section IV-C4) and feature engineering (FR-5, Section IV-C5) follow. Every step is a script that reads its settings from a shared configuration file and logs how many records it removed and why. The cleaning and occupancy steps are covered by 23 unit tests on small synthetic examples. As is typical of data mining projects, where preparation can take 60–80% of the effort [17], this phase took most of the work in this study.

#### 1) Scope Selection
Following the PRD's advice to develop on a subset before scaling up, the study period is 1 March to 31 May 2019, covering all zones. The archive was streamed once in chunks of 250,000 records. Each chunk was converted to compact data types, and every status period that overlaps the study period was kept. This gave 10,117,066 of the 42,672,743 records, from 4,371 bays in 36 areas. Periods that cross the start or end of the study period were kept whole at this step and are clipped in Section IV-C3. Because the period and areas are set in the configuration file, the scope can be widened without changing the code.

#### 2) Cleaning
Timestamps were parsed with an explicit format (month/day/year, 12-hour clock). They are naive Melbourne local time, which matches how demand follows the local clock. DurationMinutes was parsed with its thousands separator removed. Because it agrees with the timestamps in every record (Section IV-B), period lengths were computed from the timestamps. Nine rules, R1 to R9, were then applied in the order shown in Table III.

TABLE III. CLEANING RULES AND RECORDS AFFECTED (MARCH–MAY 2019)

| Rule | Description | Records |
|---|---|---|
| — | Records in scope | 10,117,066 |
| R1 | Drop reversed periods (DepartureTime earlier than ArrivalTime) | 122 |
| R2 | Drop zero-length periods | 7,263 |
| R3 | Drop exact duplicate records, keeping one | 68 |
| R4 | Drop records of one bay with identical start and end times but conflicting VehiclePresent | 24 |
| R5 | Drop periods longer than one day | 13 |
| R6 | Drop periods of exactly 1,440 minutes starting at midnight | 1,481 |
| R8 | Fill a missing AreaName from the same bay's other records; drop records still missing it | 2,824 |
| R9 | Keep the area "All" as its own zone | 0 |
| R7 | Remove overlaps between periods of the same bay: periods inside an earlier one are dropped / periods overlapping an earlier one are trimmed | 17,463 / 7,876 trimmed |
| — | Records after cleaning | 10,087,808 |

Most rules remove records that cannot describe real parking. Reversed and zero-length periods contain no time. None of the zero-length periods were occupied. Duplicates are partly split across the chunks of the raw file, so they were removed after extraction. Conflicting duplicates (R4) are 12 pairs of records that give the same bay and times both an occupied and a vacant state; since neither can be trusted, both were dropped. The 13 periods longer than a day last between 9 and 325 days, and most start before the study period, so they were treated as sensor faults.

Rule R6 needs more explanation. Sensors restart their recording at midnight [14], so a period that runs exactly from one midnight to the next means the sensor reported no change all day. The 1,481 such periods fall almost entirely on Sundays, with the most on Easter Sunday (21 April 2019, 127 periods). They come from 574 bays. Because these periods look like unmonitored days rather than real day-long stays, the team decided to drop them. Only 625 of them are occupied, which is 0.70% of all occupied minutes.

Rule R8 relies on the stable bay-to-area mapping noted in Section IV-B. In this period, however, all 2,824 records without an area belong to one bay on Little Collins Street that never has an area, so none could be filled and the bay was dropped. For R9, the 392 bays of "All" that fall in the study period were kept as a zone.

Rule R7 is needed for a correct denominator. In 25,339 records (0.25%), a period started before an earlier period of the same bay had ended. Without correction, a bay could count more than 60 monitored minutes in an hour. The overlaps have three causes:
- The end of daylight saving time on 7 April 2019, when 02:00–03:00 local time occurs twice. This accounts for about 7,000 of the records.
- Two sensor devices reporting for the same bay at once, as when a sensor is replaced.
- One-second jitter at period boundaries.

After sorting each bay's periods by start time, a period that begins before the latest end of the bay's earlier periods was moved to start at that end. If nothing was left, it was dropped. The overlaps removed amount to about 1% of all period minutes. After cleaning, no bay has overlapping periods. The 10,087,808 remaining records come from 4,370 bays in 36 zones and cover 504.1 million bay-minutes, 47.8% of them occupied.

Together with the steps that follow, these rules cover the data cleansing practices listed by Maheshwari [17]. Duplicates are removed (R3, R4). Missing values are not filled with averages: a window with too little sensor coverage gets no occupancy rate (Section IV-C3) and is left out of modeling, and the one bay without an area is dropped (R8). Outliers are removed only after review (R1, R2, R5, R6). Data are made comparable by expressing occupancy as a share of monitored bay-time, so that zones of 10 and 600 bays can be compared, and by bringing all periods to the same hourly granularity (Section IV-C3). Finally, the data are kept representative and informative by excluding the two zones whose data do not describe a stable set of bays (Section IV-C3).

#### 3) Occupancy Computation
Occupancy was computed per zone (AreaName) in 60-minute windows. The window length can also be set to 30 minutes. Each cleaned period was first clipped to the study period and then split at window boundaries, so a period from 10:40 to 11:20 contributes 20 minutes to the 10:00 window and 20 minutes to the 11:00 window. For zone *i* and window *t*:

M(i, t) = monitored bay-minutes = minutes of all periods, occupied or vacant, of the zone's bays within window t

O(i, t) = occupied minutes = minutes of periods with VehiclePresent = true within window t

Occupancy(i, t) = O(i, t) / M(i, t) × 100%

The "total available bay-minutes" named in the PRD are thus taken as the bay-minutes actually monitored. A gap between two periods of a bay means that the sensor reported nothing, so it is counted as unmonitored rather than vacant. Counting gaps as vacant would lower the rate wherever sensors were silent. Measurement quality is tracked by the coverage of each window:

Coverage(i, t) = M(i, t) / (N_i × 60)

where N_i is the number of bays of zone *i* seen in the study period. When coverage is below 0.5, the rate is treated as missing. The minute counts, the number of bays observed, and the coverage are always stored, so later steps can apply a different threshold.

The output has one row for every zone and window, including windows with no data. This gives a regular hourly series per zone for the lag features. It contains 36 zones × 2,208 windows = 79,488 rows, of which 75,556 (95.1%) have a rate. The mean rate is 53.4% and the median 54.1%. Coverage is similar by night and by day (median 0.89), so all 24 hours are kept. Two zones are much weaker than the rest:
- Kensington has a single bay and a rate in only 28% of its windows.
- In East Melbourne, 86 of 133 bays begin reporting only in May, so its coverage is about 0.33 until 6 May and about 0.9 afterwards.

Every other zone has a rate in 94–100% of its windows. Both weak zones were excluded from modeling, which leaves 34 zones and 4,236 bays. Kensington was excluded because a single bay's rate jumps between 0 and 100% and does not describe a zone. East Melbourne was excluded because its set of bays changes in May: the validation and test periods would measure a different set of bays from the one the model was trained on. Both zones remain in the occupancy table and in the exploratory charts.

#### 4) Exploratory Analysis
The occupancy table was explored before modeling (T5). Figs. 1 and 2 use the 34 modeled zones. Figs. 3 and 4 show all 36 zones and mark the two excluded ones. Means are averages of the zone-hour occupancy rates. Windows without a rate (coverage below 0.5) are ignored.

![Fig. 1](../reports/figures/fig_heatmap_hour_weekday.png)

Fig. 1. Mean occupancy rate by hour of day and day of week, 34 modeled zones, March–May 2019.

![Fig. 2](../reports/figures/fig_hourly_day_type.png)

Fig. 2. Mean occupancy rate by hour of day for weekdays, Saturdays, and Sundays.

Demand follows a strong daily cycle with two peaks (Figs. 1 and 2). On weekdays, occupancy is lowest at 04:00 (25.3%), rises steeply from 09:00, and reaches 73.9% at 12:00. It falls to about 50% at 17:00 and peaks again in the evening, at 70.6% at 20:00. The three day types differ in ways that a single weekend flag would not capture:
- Saturdays are quieter than weekdays in the daytime (7.9 points lower between 10:00 and 16:00) but much busier in the evening (11.5 points higher between 18:00 and 22:00), peaking at 81.1% at 20:00.
- Sundays are the busiest days in the daytime, peaking at 82.1% at 13:00, 10.1 points above weekdays between 10:00 and 16:00.
- The evening peak grows from Monday to Saturday (Fig. 1), so late Friday and Saturday nights are among the busiest windows of the week.

These patterns repeat from week to week, which is why the same-hour-last-week baseline is strong (Section IV-D) and why hour, day of week, and the 168-hour lag are expected to be important features.

![Fig. 3](../reports/figures/fig_zone_mean.png)

Fig. 3. Mean occupancy rate per zone, with the number of bays in brackets. Grey bars (*) are the zones excluded from modeling.

Zones also differ widely (Fig. 3). Among the modeled zones, mean occupancy ranges from 32.9% in Victoria Market to 67.5% in Markilles. The largest zones, such as Queensberry (636 bays) and Docklands (515), are among the least occupied. The zone is therefore a necessary feature.

![Fig. 4](../reports/figures/fig_coverage_zone_day.png)

Fig. 4. Mean daily coverage per zone, with zones sorted by number of bays. Asterisks mark the zones excluded from modeling.

Fig. 4 shows the reasons for the two exclusions. Kensington's single bay reports on only some days. East Melbourne stays at about one third coverage until early May, when its remaining bays begin reporting. Every other zone mostly stays between 0.7 and 1.0. One city-wide dip stands out: on Sunday 24 March 2019, mean coverage across the modeled zones fell to 0.61 (0.72 on the day before), which suggests a sensor or data-feed outage rather than a change in parking. Most of that day's windows still pass the 0.5 threshold.

#### 5) Feature Engineering
Each row of the occupancy table for the 34 modeled zones, one zone in one 60-minute window, was given the features in Table IV. Calendar features describe when the window occurs and are known in advance. The month was not used as a feature: all training windows fall in March and April while validation and test fall in May, so a tree could never learn what May means and would treat it as April. The public holiday flag marks the 2019 Victorian public holidays; within the study period these are Labour Day (11 March), Easter (19–22 April), and ANZAC Day (25 April). The zone is encoded as an integer in alphabetical order of the area name, which tree-based models can split on directly. Lag features are past values of the target for the same zone. To prevent leakage, the model predicting window *t* may only use information available at *t* − *h*, where *h* is the forecast horizon. With the default horizon of one hour, the lags at 1, 24, and 168 hours are all allowed; a next-day horizon (*h* = 24) automatically removes the one-hour lag. A lag is left empty when the earlier window had no reliable occupancy rate, and no value is ever filled in from another zone.

TABLE IV. MODEL FEATURES (FR-5)

| Feature | Description |
|---|---|
| hour | Hour of day, 0–23 |
| day_of_week | Day of week, 0 = Monday to 6 = Sunday |
| is_weekend | 1 for Saturday or Sunday |
| is_holiday | 1 for a Victorian public holiday |
| zone_id | Integer code of the zone (AreaName) |
| occ_lag_1h | Occupancy rate of the same zone one hour earlier |
| occ_lag_24h | Occupancy rate of the same zone at the same hour on the previous day |
| occ_lag_168h | Occupancy rate of the same zone at the same hour one week earlier |

### D. Modeling
*Time-based split (FR-6).* Because parking demand repeats weekly, a random split would let the model learn from windows that follow the ones it is tested on [16]. The data were therefore split by time only. The training set covers 1 March to 30 April 2019, the validation set 1 to 15 May, and the test set 16 to 31 May; the split dates are stored in the configuration file. The first week of March has no value from one week earlier and is therefore not used for training. Rows whose occupancy rate or any lag feature is missing are excluded from all three sets, so that models and baselines are scored on exactly the same windows. All public holidays in the study period fall in the training set, so the holiday flag can be learned but not separately evaluated. The modeling rows divide 63% / 18% / 19% into training, validation, and test, close to the 60% / 20% / 20% commonly recommended [17]. K-fold cross-validation was not used, because shuffling time-ordered data into folds would train on windows that follow the ones being scored [16].

*Baselines (FR-7).* Two baselines are reported next to the models. The training-mean baseline predicts the mean occupancy rate of the training set for every window. The same-hour-last-week baseline predicts the occupancy rate of the same zone 168 hours earlier, which captures the weekly pattern of parking demand without any learning. A model is only useful if it improves on this second baseline. A third reference, the training mean of the same zone and hour of day, shows how much accuracy comes from knowing only where and at what time of day a window falls.

*Training and tuning (FR-8).* A Random Forest [2] and a Gradient Boosting regressor [3] (scikit-learn 1.7.2) were trained on the features in Table IV with the occupancy rate as the target, together with an ordinary least-squares linear regression as a simpler statistical reference. Hyperparameters were tuned on the validation set rather than by time-series cross-validation: each candidate in a small grid was fit on the training set and scored by validation RMSE, and the candidate with the lowest RMSE was kept. Because the validation set comes after the training set in time, this choice respects the time order, and the test set is not used until the final evaluation. All models are fit on the training set only, like the baselines, and use a fixed random seed (42). The two ensembles are made of decision trees. A single deep tree tends to over-fit, capturing random noise in the training data; limiting its growth in advance is known as pre-pruning, and a validation set may be used to decide how much to prune [17]. The maximum depth and the minimum number of samples per leaf in the grids play this role, and the validation set chooses their values. The grids were: for the Random Forest, 100 trees, maximum depth unlimited or 20, minimum samples per leaf 5, 10, or 20, and 100% or 50% of the features per split (12 candidates); for Gradient Boosting, 300 or 600 trees, learning rate 0.05 or 0.1, depth 3 or 5, and a subsample of 0.8 (8 candidates).

The Random Forest grid was chosen with the size of the saved model in mind, since the model is a project deliverable. A first grid of 300 trees with as little as one sample per leaf reached a validation RMSE of 6.86 but produced a model file of 244 MB even when compressed. Requiring at least five samples per leaf cost about 0.06 points, and 100 trees scored within 0.01 points of 300; together they reduce the file to 20 MB.

The Random Forest was insensitive to its settings; the best used a maximum depth of 20, at least five samples per leaf, and all features at each split (RMSE 6.88, MAE 4.92). Gradient Boosting gained most from deeper trees; the best used 600 trees of depth 5 with a learning rate of 0.1 (RMSE 6.44, MAE 4.63). Both are well below the same-hour-last-week baseline on the validation set (RMSE 10.86, MAE 7.83).

*Linear regression.* A linear model fits one coefficient per input, so it cannot represent a daily cycle from the hour number alone: occupancy rises and falls during the day, while a coefficient on the hour can only make it rise or fall steadily. Regression also needs categorical inputs as dummy (yes/no) variables [17]. With hour, day of week, and zone entered as plain integers, linear regression reached a validation RMSE of 8.11 (MAE 5.98). With the same three inputs one-hot encoded, giving one coefficient per hour, day, and zone, it reached 7.04 (MAE 5.18). This is already well below the weekly baseline, because the lagged occupancy values carry much of the signal and enter the model linearly. The tree ensembles need no encoding, since they split on the integer codes directly, and also capture interactions such as the evening peak that occurs only on some days and in some zones. Gradient Boosting improves on the one-hot linear model by 0.61 points and the Random Forest by 0.16 points.

The day of the week is used as one integer feature (0 = Monday to 6 = Sunday) next to the weekend flag. The exploratory analysis showed that Saturdays and Sundays differ (Section IV-C4), so this was checked on the validation set with the other features fixed. Replacing the day of week with the weekend flag alone raised the validation RMSE by 0.08 points for a Random Forest (300 trees, two samples per leaf) and 0.09 for Gradient Boosting, while dropping the weekend flag changed nothing, as the flag is implied by the day of the week. The full day of the week was therefore kept.

*Next-day comparison.* The main models forecast one hour ahead, so the occupancy of the previous hour is a valid input. To see how much of their accuracy depends on it, both models were retuned with the same grids for a 24-hour horizon, which removes the one-hour lag and leaves the lags at 24 and 168 hours. On the validation set the best next-day models reached an RMSE of 8.76 (MAE 6.43) for Gradient Boosting, 9.01 (MAE 6.63) for the Random Forest, and 9.52 (MAE 7.24) for the one-hot linear regression, against 10.87 (MAE 7.84) for the same-hour-last-week baseline on the same windows. Losing the last hour costs about 2.1–2.3 RMSE points for the ensembles, but they still improve on the baseline by 1.9–2.1 points, so the calendar, zone, and day-old values carry useful information on their own. Without the most recent value, the gap between the ensembles and linear regression widens from 0.16–0.61 to 0.51–0.76 points.

### E. Evaluation
The tuned models and all baselines were scored once on the test set (16–31 May 2019), which was not used for any earlier decision. All methods are scored on the same 12,944 zone-hour windows. Model predictions are clipped to the valid range of 0–100%. Besides RMSE and MAE, the coefficient of determination R² is reported, the share of the variance in the occupancy rate that a method explains [17]. Errors are also broken down by hour of day and by zone (FR-9), because an average can hide where a model fails [17].

Feature importance (FR-10) is measured in two ways. Impurity importance comes from the fitted trees and sums to one, but it favours features with many distinct values, and it does not exist for linear regression. Permutation importance is therefore used as the main measure: each feature is shuffled in turn on the test set (five repeats, seed 42), and the resulting rise in RMSE is recorded. To check that the saved models can be reused (FR-12), they were reloaded from disk and rescored on the validation set; all three reproduced the scores stored at training time exactly. Training was also repeated on a second machine and gave the same validation scores to three decimals.

### F. System Overview and Deployment
The deployed system is a thin interface over the processed test data and saved model files; it does not replace or retrain the data mining pipeline. The pipeline is organized as separate modules for loading, cleaning, occupancy computation, feature engineering, splitting, baseline generation, training, and evaluation. These stages exchange Parquet data and joblib model files, while `config.yaml` supplies the study period, window length, split dates, and random seed. The shared configuration and unit tests make the pipeline reproducible from raw sensor periods through to test-set predictions.

The Streamlit application loads the feature rows for the test period, 16–31 May 2019, and the saved Gradient Boosting and linear regression joblib models. It is therefore a replay of the unseen test period rather than a live connection to current Melbourne parking sensors. The left sidebar provides the forecast horizon, zone or city average, date, and hour. Selecting the next-hour horizon uses the previous-hour lag, while selecting the next-day horizon uses the saved 24-hour models. A zone and window are shown with four results: actual occupancy, Gradient Boosting prediction, linear regression prediction, and the same-hour-last-week baseline. An Altair chart shows all 24 hours of the selected day. Hours whose coverage falls below the study threshold have no actual value, rather than a false zero, and the interface states this for the selected window instead of guessing.

The system architecture is:

- City of Melbourne raw status-period archive → chunked extraction and cleaning → hourly zone occupancy table.
- Occupancy table → calendar and lag features → time-based split → baselines and model training.
- Saved joblib models and test-period feature rows → Streamlit interface → prediction cards and 24-hour chart.

The interface demonstrates the intended real-world use of the result: a driver or parking planner can compare a likely occupancy level with the actual test-period value and a weekly baseline for a selected zone and time. It also exposes the two principal limitations in a usable form: next-day forecasts are less accurate, and zones with very few bays produce more volatile rates. The application runs locally or from the public deployment repository, and the demo package contains only the data and models needed to reproduce the replay.

## V. Results and Discussion

### A. Overall Accuracy
All three models beat every baseline on the test set (Table V, Fig. 5). Gradient Boosting has the lowest error, with an RMSE of 6.14 and an MAE of 4.38 percentage points, and explains 92.7% of the variance. This is 36.6% lower in RMSE and 36.1% lower in MAE than the same-hour-last-week baseline. The Random Forest is slightly worse, at 6.46 and 4.59 points, and the one-hot linear regression worse again, at 6.81 and 4.98. In plain terms, the next-hour forecast of a zone's occupancy is typically off by about 4.4 percentage points. It is within 5 points for 67.9% of the test windows and within 10 points for 90.4%. The test errors are slightly lower than the validation errors (Section IV-D), so the models did not over-fit the validation period.

The comparison between the tree ensembles and linear regression answers how much the trees add. Linear regression, with dummy variables for hour, day, and zone, already removes most of the baseline's error, because the past occupancy values enter it almost linearly. The ensembles improve on it by 0.35 (Random Forest) and 0.67 (Gradient Boosting) points, which comes from what a linear model cannot represent: interactions such as an evening peak that occurs only on some days and in some zones, and the way the previous hour matters differently at different times of day.

TABLE V. TEST RESULTS (16–31 MAY 2019, 12,944 WINDOWS, PERCENTAGE POINTS)

| Method | RMSE | MAE | R² |
|---|---:|---:|---:|
| Gradient Boosting | 6.14 | 4.38 | 0.927 |
| Random Forest | 6.46 | 4.59 | 0.919 |
| Linear regression (one-hot) | 6.81 | 4.98 | 0.910 |
| Same hour last week | 9.68 | 6.85 | 0.818 |
| Training mean per zone and hour | 12.01 | 8.99 | 0.719 |
| Training mean | 22.69 | 19.46 | −0.003 |

![Fig. 5](../reports/figures/fig_eval_comparison.png)

Fig. 5. Test RMSE and MAE of the models and baselines.

The next-day models (Section IV-D) were scored on the same test period. Without the previous hour, Gradient Boosting reaches an RMSE of 8.33 (MAE 6.05, R² 0.865), the Random Forest 8.55 (MAE 6.19), and linear regression 9.08 (MAE 6.74). All three still beat the same-hour-last-week baseline (9.70) on the same windows, but by much less than the next-hour models, and the gap between the ensembles and linear regression widens.

### B. Errors by Hour and Zone
The error changes with the time of day (Fig. 6). It is lowest at night, when few cars arrive or leave (4.4 points at 03:00 for Gradient Boosting), and highest when demand is changing fastest: in the morning rise around 10:00 (7.2) and in the late afternoon around 17:00 (7.7), when daytime parkers leave and evening visitors arrive. The models beat the weekly baseline in every hour. Saturdays are the hardest days (RMSE 6.88), matching their different evening pattern in Fig. 2.

![Fig. 6](../reports/figures/fig_eval_rmse_by_hour.png)

Fig. 6. Test RMSE by hour of day.

The error differs far more between zones than between hours, from 3.0 points in Queensberry to 14.4 in Degraves (Fig. 7). Gradient Boosting and the Random Forest beat the weekly baseline in all 34 zones, and linear regression in 33. Zone size explains almost all of this spread: the rank correlation between a zone's RMSE and its number of bays is −0.96. Queensberry, Docklands, and Southbank have 412 to 636 bays and errors below 4 points. The five worst zones have 8 to 39 bays. In a zone of 8 bays, one car arriving or leaving moves the rate by 12.5 points, so its hourly occupancy is noisy by nature and cannot be predicted closely from past values. Coverage is not the cause, since the worst zones have coverage of 0.82–0.96, similar to the best.

![Fig. 7](../reports/figures/fig_eval_rmse_by_zone.png)

Fig. 7. Test RMSE per zone for Gradient Boosting (bars) and the same-hour-last-week baseline (marks).

Fig. 8 compares the predictions with the actual rates in the first test week for the best, a median, and the worst zone. In Queensberry the models follow the daily cycle closely. In Degraves the rate jumps by 20–40 points from hour to hour, and the models follow the general level but not the jumps. The gaps are windows with too little coverage, which have no rate. The residuals (Fig. 9) are centred on zero (mean 0.0), roughly symmetric, and widest for mid-range predictions, where a zone can most easily move up or down.

![Fig. 8](../reports/figures/fig_eval_pred_vs_actual.png)

Fig. 8. Actual and predicted occupancy, 16–22 May 2019, for the zones with the lowest (Queensberry), median (Twin Towers), and highest (Degraves) test RMSE.

![Fig. 9](../reports/figures/fig_eval_residuals.png)

Fig. 9. Gradient Boosting test residuals against the prediction (left) and their distribution (right).

### C. Feature Importance
The occupancy of the previous hour is by far the most important input (Fig. 10). Shuffling it raises the test RMSE by 16.4 points for Gradient Boosting, 15.9 for the Random Forest, and 16.3 for linear regression. Next come the hour of day (3.2, 2.3, and 2.4) and the value one week earlier (2.4, 3.1, and 2.8). The value one day earlier, the zone, and the day of the week add less than one point each, because the lags already carry most of what they describe. The weekend flag adds almost nothing once the day of the week is known (0.03), and the holiday flag adds nothing, since there are no public holidays in the test period. These results agree with the next-day comparison: when the previous hour is not available, the error rises by about 2.2 points.

![Fig. 10](../reports/figures/fig_eval_importance.png)

Fig. 10. Permutation importance on the test set: rise in RMSE when a feature is shuffled (mean of five repeats; bars show one standard deviation).

## VI. Conclusion

This study predicted the hourly occupancy rate of on-street parking zones in Melbourne from bay-level sensor records. The five objectives were met. First, 10.1 million cleaned status periods from March to May 2019 were turned into an hourly occupancy rate for 36 zones by a documented pipeline with unit tests; this transformation, rather than the modeling, took most of the effort. Second, Random Forest, Gradient Boosting, and linear regression models were trained and compared with three baselines. Third, on two weeks that were not used for any earlier decision, all three models met the success criterion set in Section IV-A: Gradient Boosting reached an RMSE of 6.14 and an MAE of 4.38 percentage points, 37% lower in RMSE than the same-hour-last-week baseline, and it was better than the baseline in every hour and in all 34 modeled zones. Fourth, the occupancy of the previous hour was the most important input, followed by the hour of day and the value one week earlier, and the largest errors occurred in zones with few bays, where a single car changes the rate by many points. Fifth, the saved models were deployed in a Streamlit interface that replays the test period, so a zone, date, and hour can be inspected next to the actual value and the weekly baseline.

The quality of the results is good for the purpose. A typical next-hour error of about four percentage points is small compared with the average weekday swing from 25% occupancy at 04:00 to 74% at noon (Fig. 2), and it would be enough to tell a driver whether a zone is likely to be nearly full. The tree ensembles were more accurate than linear regression, but by less than one point, which shows that most of the predictability comes from the regular daily and weekly pattern and from recent values, and that careful data preparation mattered as much as the choice of algorithm. When the previous hour is not available, as in a next-day forecast, the error rises to 8.33, still below the weekly baseline but much closer to it.

The results have limits. The study covers three months of one city, with no public holiday in the test period, so the holiday effect and seasonal changes were not evaluated. Zones are the unit of prediction, so the models do not say which street or bay will be free. The recommendations below address these limits.

## VII. Recommendations

1. *Use the full year.* This study used March to May 2019. Training on all of 2019 would let the model learn the month and seasonal effects (such as the December holidays) and would put several public holidays in the test period, so the holiday flag could be evaluated.
2. *Add outside information.* Weather, public events (for example football matches and festivals), and school terms are likely to explain some of the remaining error, especially on unusual days.
3. *Predict at a finer level.* Zones average many bays. Street-segment or bay-level models would be more useful to drivers looking for a space, at the cost of noisier targets.
4. *Treat sensor outages explicitly.* Days with low coverage, such as 24 March 2019, could be flagged and left out of training or scored separately, so that data-feed problems are not learned as parking demand.
5. *Choose the horizon by use.* A next-hour forecast suits real-time guidance for drivers, while a next-day forecast suits planning and enforcement. Both should be offered, since the next-day models still improve on the weekly baseline.
6. *Collect occupancy data locally.* Philippine cities do not yet publish bay-level sensor data. Where sensors or parking-payment systems are introduced, the same pipeline could be reused once their records are turned into occupancy rates per area and hour.

## References

[1] City of Melbourne, "On-street Car Parking Sensor Data – 2019," City of Melbourne Open Data. [Online]. Available: https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/information
[2] L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.
[3] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," *Annals of Statistics*, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.
[4] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
[5] R. Wirth and J. Hipp, "CRISP-DM: Towards a standard process model for data mining," in *Proc. 4th Int. Conf. Practical Applications of Knowledge Discovery and Data Mining*, 2000, pp. 29–39.
[6] D. C. Shoup, "Cruising for parking," *Transport Policy*, vol. 13, no. 6, pp. 479–486, 2006, doi: 10.1016/j.tranpol.2006.05.005.
[7] E. I. Vlahogianni, K. Kepaptsoglou, V. Tsetsos, and M. G. Karlaftis, "A real-time parking prediction system for smart cities," *Journal of Intelligent Transportation Systems*, vol. 20, no. 2, pp. 192–204, 2016, doi: 10.1080/15472450.2015.1037955.
[8] Y. Zheng, S. Rajasegarar, and C. Leckie, "Parking availability prediction for sensor-enabled car parks in smart cities," in *Proc. IEEE 10th Int. Conf. Intelligent Sensors, Sensor Networks and Information Processing (ISSNIP)*, Singapore, 2015, pp. 1–6, doi: 10.1109/ISSNIP.2015.7106902.
[9] W. Alajali, S. Wen, and W. Zhou, "On-street car parking prediction in smart city: A multi-source data analysis in sensor-cloud environment," in *Security, Privacy, and Anonymity in Computation, Communication, and Storage (SpaCCS 2017)*, Lecture Notes in Computer Science, vol. 10658. Cham, Switzerland: Springer, 2017, pp. 641–652, doi: 10.1007/978-3-319-72395-2_58.
[10] F. M. Awan, Y. Saleem, R. Minerva, and N. Crespi, "A comparative analysis of machine/deep learning models for parking space availability prediction," *Sensors*, vol. 20, no. 1, Art. no. 322, 2020, doi: 10.3390/s20010322.
[11] J. C. Provoost, A. Kamilaris, L. J. J. Wismans, S. J. van der Drift, and M. van Keulen, "Predicting parking occupancy via machine learning in the web of things," *Internet of Things*, vol. 12, Art. no. 100301, 2020, doi: 10.1016/j.iot.2020.100301.
[12] S. Inam, A. Mahmood, S. Khatoon, M. Alshamari, and N. Nawaz, "Multisource data integration and comparative analysis of machine learning models for on-street parking prediction," *Sustainability*, vol. 14, no. 12, Art. no. 7317, 2022, doi: 10.3390/su14127317.
[13] S. Yang, W. Ma, X. Pi, and S. Qian, "A deep learning approach to real-time parking occupancy prediction in transportation networks incorporating multiple spatio-temporal data sources," *Transportation Research Part C: Emerging Technologies*, vol. 107, pp. 248–265, 2019, doi: 10.1016/j.trc.2019.08.010.
[14] W. Shao, S. Zhao, Z. Zhang, S. Wang, M. S. Rahaman, A. Song, and F. D. Salim, "FADACS: A few-shot adversarial domain adaptation architecture for context-aware parking availability sensing," in *Proc. IEEE Int. Conf. Pervasive Computing and Communications (PerCom)*, Kassel, Germany, 2021, pp. 1–10, doi: 10.1109/PERCOM50583.2021.9439123.
[15] R. Cao, F. Choudhury, S. Winter, and D. Z. W. Wang, "Artificial intelligence for parking forecasting: An extensive survey of machine learning techniques," *Transportmetrica A: Transport Science*, pp. 1–39, 2024, doi: 10.1080/23249935.2024.2409229.
[16] C. Bergmeir and J. M. Benítez, "On the use of cross-validation for time series predictor evaluation," *Information Sciences*, vol. 191, pp. 192–213, 2012, doi: 10.1016/j.ins.2011.12.028.
[17] A. K. Maheshwari, *Data Analytics Made Accessible*, 2020 ed. [E-book]. Self-published (Amazon Kindle), 2020. ASIN: B00K2I2JL8.
