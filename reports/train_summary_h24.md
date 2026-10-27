# FR-8 model training and tuning

```
Split dates: train_end=2019-05-01, val_end=2019-05-16
- train: 2019-03-08 00:00:00 to 2019-04-30 23:00:00 (42,405 rows)
- validation: 2019-05-01 00:00:00 to 2019-05-15 23:00:00 (12,175 rows)
- test: 2019-05-16 00:00:00 to 2019-05-31 23:00:00 (12,956 rows)
- rows dropped (missing target or feature): 7,536
```

Features: `hour`, `day_of_week`, `is_weekend`, `is_holiday`, `zone_id`, `occ_lag_24h`, `occ_lag_168h`

Every candidate is fit on the training set and scored on the validation set (occupancy percentage points). The best candidate per model (first row) is saved.

## random_forest

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 0.5}` | 9.011 | 6.632 | 2 |
| 2 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 0.5}` | 9.043 | 6.650 | 1 |
| 3 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 10, 'max_features': 0.5}` | 9.064 | 6.685 | 1 |
| 4 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 10, 'max_features': 0.5}` | 9.081 | 6.691 | 2 |
| 5 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 20, 'max_features': 0.5}` | 9.108 | 6.739 | 1 |
| 6 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 20, 'max_features': 0.5}` | 9.110 | 6.741 | 1 |
| 7 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 10, 'max_features': 1.0}` | 9.275 | 6.832 | 2 |
| 8 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 10, 'max_features': 1.0}` | 9.276 | 6.832 | 4 |
| 9 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 1.0}` | 9.283 | 6.828 | 2 |
| 10 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 1.0}` | 9.284 | 6.830 | 3 |
| 11 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 20, 'max_features': 1.0}` | 9.308 | 6.870 | 2 |
| 12 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 20, 'max_features': 1.0}` | 9.308 | 6.870 | 2 |

## gradient_boosting

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 8.763 | 6.434 | 60 |
| 2 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 8.858 | 6.507 | 70 |
| 3 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 8.868 | 6.520 | 19 |
| 4 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 8.994 | 6.627 | 19 |
| 5 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 9.065 | 6.705 | 23 |
| 6 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 9.182 | 6.805 | 30 |
| 7 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 9.202 | 6.825 | 12 |
| 8 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 9.304 | 6.906 | 13 |

## linear_regression

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'one_hot': True}` | 9.522 | 7.241 | 0 |
| 2 | `{'one_hot': False}` | 9.657 | 7.294 | 0 |
