# Parking Space Occupancy Prediction Using Machine Learning

<!-- Living draft. Format follows the TUP BSCS DA reference papers (IEEE conference style).
     Sections marked [TODO] are filled in as the pipeline is built. Export to IEEE .docx/PDF near submission. -->

Ezekiel Jairus Solitario
College of Science – BSCS 3A
Technological University of the Philippines – Manila
Manila, Philippines
[email]@tup.edu.ph

Jose Salvador Rentoria
College of Science – BSCS 3A
Technological University of the Philippines – Manila
Manila, Philippines
[email]@tup.edu.ph

---

**Abstract**—[TODO: write last. ~150–200 words: problem, dataset, event-to-occupancy transformation, models (Random Forest, Gradient Boosting), time-based evaluation, headline RMSE/MAE vs. baseline, key features.]

**Keywords**—parking occupancy, regression, random forest, gradient boosting, smart parking, data mining

## I. Introduction

Drivers searching for on-street parking spend time cruising, which adds to traffic congestion and emissions. Parking authorities, in turn, have limited means of anticipating demand by area and hour. Cities that have installed in-ground bay sensors now hold years of records describing when each bay was occupied, which makes it possible to learn recurring demand patterns from history.

This study uses the City of Melbourne On-street Car Parking Sensor Data for 2019 to predict the occupancy rate of on-street parking per zone and time window. The raw data does not contain an occupancy figure; it records status periods for individual bays. The core of the work is therefore a reproducible pipeline that transforms these records into an hourly occupancy rate, engineers time and location features, and trains Random Forest and Gradient Boosting regressors that are evaluated on later, unseen periods against simple baselines.

The objectives of the study are:
1. To transform event-level parking sensor records into a continuous occupancy-rate dataset per zone and time window.
2. To train and compare Random Forest and Gradient Boosting regressors against a training-mean baseline and a same-hour-last-week baseline.
3. To evaluate the models with a time-based split using RMSE and MAE in occupancy percentage points.
4. To identify which features drive occupancy and where predictions fail.

[TODO: brief statement of local relevance to Philippine cities, discussion only.]

## II. Background

### A. Parking Occupancy
[TODO: definition of occupancy rate; sensors; why demand repeats daily/weekly.]

The occupancy rate of zone *i* in time window *t* is defined as:

Occupancy(i, t) = (minutes occupied in window t for zone i) / (total available bay-minutes in window t for zone i) × 100%

### B. Random Forest Regressor
A Random Forest is an ensemble of decision trees, each trained on a bootstrap sample of the data with a random subset of features considered at each split. Each regression tree chooses splits that minimize the variance of the target in the child nodes. The forest's prediction is the average of its *T* trees:

ŷ = (1/T) Σ_t f_t(x)

### C. Gradient Boosting Regressor
Gradient Boosting builds trees sequentially, with each new tree fitted to the residual errors of the current ensemble:

F_m(x) = F_(m−1)(x) + η · h_m(x)

where η is the learning rate and h_m is the m-th tree.

### D. Evaluation Metrics

RMSE = √( (1/n) Σ (y_i − ŷ_i)² )
MAE = (1/n) Σ |y_i − ŷ_i|

Both are expressed in occupancy percentage points.

### E. Technology Used
Python, pandas, NumPy, scikit-learn, Matplotlib, Seaborn, and pytest for unit testing.

## III. Review of Related Literature

[TODO: 5–8 studies, preferably journal/conference papers. Candidate topics: parking occupancy prediction with Melbourne sensor data; tree ensembles vs. neural models for parking; smart parking systems; time-series cross-validation and leakage.]

## IV. Experiments

This study adapts the Cross-Industry Standard Process for Data Mining (CRISP-DM).

### A. Domain Understanding
[TODO]

### B. Data Understanding
The dataset is the City of Melbourne On-street Car Parking Sensor Data – 2019, obtained from the City of Melbourne Open Data portal. It was distributed as a single CSV file of approximately 7.45 GB (717 MB compressed). Because of its size, the file was read directly from the compressed archive in chunks of one million rows rather than being loaded into memory at once.

Each record describes one status period of one parking bay. It has 20 fields, including the sensor device ID (DeviceId), the bay ID (BayId), the start and end of the period (ArrivalTime, DepartureTime), its length in minutes (DurationMinutes), the precinct (AreaName), the street and cross streets, the parking restriction sign, and two flags, InViolation and VehiclePresent.

The file contains 42,672,743 records covering 1 January 2019 to 31 December 2019, from 5,013 bays (6,665 sensor devices, as some devices were replaced during the year) in 37 named areas on 123 streets. Table I summarizes the data quality findings.

TABLE I. DATA UNDERSTANDING SUMMARY (FR-1)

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
| Negative DurationMinutes | 31 (min −894) [to be re-verified, T10] |
| Maximum DurationMinutes | ≥ 1,440 [to be finalized, T10] |
| Exact duplicate records | ≥ 333 |

Two findings shape the data preparation. First, nearly half of the records have VehiclePresent = false, which shows that each record is a status period of a bay, occupied or vacant, rather than a vehicle stay. Only occupied periods contribute to occupied minutes, while both kinds show that a bay was being monitored. Second, a small number of reversed or negative durations, status periods lasting up to a full day (1,440 minutes), and an area named "All" require handling in the cleaning stage. Durations of 1,000 minutes or more are written with a thousands separator (e.g. "1,440") and must be parsed accordingly.

### C. Data Preparation
[TODO: FR-2 cleaning (timestamps, invalid durations, duplicates, clipping), FR-3 scope selection, FR-4 occupancy computation with boundary splitting, FR-5 features.]

### D. Modeling
[TODO: FR-6 time-based split, FR-7 baselines, FR-8 training and tuning.]

### E. Evaluation
[TODO: FR-9.]

## V. Results and Discussion

[TODO: Table of RMSE/MAE for all models and baselines; error by hour and zone; feature importance; heatmap; predicted vs. actual; residuals.]

## VI. Conclusion

[TODO]

## VII. Recommendations

[TODO]

## References

[1] City of Melbourne, "On-street Car Parking Sensor Data – 2019," City of Melbourne Open Data. [Online]. Available: https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/information
[2] L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.
[3] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," *Annals of Statistics*, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.
[4] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
[5] R. Wirth and J. Hipp, "CRISP-DM: Towards a standard process model for data mining," in *Proc. 4th Int. Conf. Practical Applications of Knowledge Discovery and Data Mining*, 2000, pp. 29–39.
