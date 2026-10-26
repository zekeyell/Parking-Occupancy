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

Drivers searching for on-street parking spend time cruising, which adds to traffic congestion and emissions [6]. Parking authorities, in turn, have limited means of anticipating demand by area and hour. Cities that have installed in-ground bay sensors now hold years of records describing when each bay was occupied, which makes it possible to learn recurring demand patterns from history.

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
TABLE II. SUMMARY OF RELATED STUDIES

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

This study adapts the Cross-Industry Standard Process for Data Mining (CRISP-DM).

### A. Domain Understanding
[TODO]

### B. Data Understanding
The dataset is the City of Melbourne On-street Car Parking Sensor Data – 2019, obtained from the City of Melbourne Open Data portal. It was distributed as a single CSV file of approximately 7.45 GB (717 MB compressed). Because of its size, the file was read directly from the compressed archive in chunks of one million rows rather than being loaded into memory at once.

Each record describes one status period of one parking bay. It has 20 fields, including the sensor device ID (DeviceId), the bay ID (BayId), the start and end of the period (ArrivalTime, DepartureTime), its length in minutes (DurationMinutes), the precinct (AreaName), the street and cross streets, the parking restriction sign, and two flags, InViolation and VehiclePresent.

The file contains 42,672,743 records covering 1 January 2019 to 31 December 2019, from 5,013 bays (6,665 sensor devices, as some devices were replaced during the year) in 37 named areas on 123 streets. Table I summarizes the data quality findings.

TABLE I. DATA UNDERSTANDING SUMMARY (FR-1, FR-2 PROFILE)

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

### C. Data Preparation
[TODO: FR-2 cleaning (timestamps, invalid durations, duplicates, clipping), FR-3 scope selection, FR-4 occupancy computation with boundary splitting, FR-5 features.]

*Feature engineering (FR-5).* Two of the 36 zones were excluded from modeling: Kensington, which has a single sensor bay, and East Melbourne, where 86 of its 133 bays only began reporting in May 2019, so that its occupancy in the validation and test periods would describe a different set of bays than in training. Both remain in the occupancy table and the exploratory analysis. Each remaining row, one zone in one 60-minute window, was given the features in Table III. Calendar features describe when the window occurs and are known in advance. The month was not used as a feature: all training windows fall in March and April while validation and test fall in May, so a tree could never learn what May means and would treat it as April. The public holiday flag marks the 2019 Victorian public holidays; within the study period these are Labour Day (11 March), Easter (19–22 April), and ANZAC Day (25 April). The zone is encoded as an integer in alphabetical order of the area name, which tree-based models can split on directly. Lag features are past values of the target for the same zone. To prevent leakage, the model predicting window *t* may only use information available at *t* − *h*, where *h* is the forecast horizon. With the default horizon of one hour, the lags at 1, 24, and 168 hours are all allowed; a next-day horizon (*h* = 24) automatically removes the one-hour lag. A lag is left empty when the earlier window had no reliable occupancy rate, and no value is ever filled in from another zone.

TABLE III. MODEL FEATURES (FR-5)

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
*Time-based split (FR-6).* Because parking demand repeats weekly, a random split would let the model learn from windows that follow the ones it is tested on [16]. The data were therefore split by time only. The training set covers 1 March to 30 April 2019, the validation set 1 to 15 May, and the test set 16 to 31 May; the split dates are stored in the configuration file. The first week of March has no value from one week earlier and is therefore not used for training. Rows whose occupancy rate or any lag feature is missing are excluded from all three sets, so that models and baselines are scored on exactly the same windows. All public holidays in the study period fall in the training set, so the holiday flag can be learned but not separately evaluated.

*Baselines (FR-7).* Two baselines are reported next to the models. The training-mean baseline predicts the mean occupancy rate of the training set for every window. The same-hour-last-week baseline predicts the occupancy rate of the same zone 168 hours earlier, which captures the weekly pattern of parking demand without any learning. A model is only useful if it improves on this second baseline. A third reference, the training mean of the same zone and hour of day, shows how much accuracy comes from knowing only where and at what time of day a window falls.

[TODO: FR-8 training and tuning.]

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
