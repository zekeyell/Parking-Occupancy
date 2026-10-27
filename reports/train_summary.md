# FR-8 model training and tuning

```
Split dates: train_end=2019-05-01, val_end=2019-05-16
- train: 2019-03-08 00:00:00 to 2019-04-30 23:00:00 (42,357 rows)
- validation: 2019-05-01 00:00:00 to 2019-05-15 23:00:00 (12,170 rows)
- test: 2019-05-16 00:00:00 to 2019-05-31 23:00:00 (12,944 rows)
- rows dropped (missing target or feature): 7,601
```

Features: `hour`, `day_of_week`, `is_weekend`, `is_holiday`, `zone_id`, `occ_lag_1h`, `occ_lag_24h`, `occ_lag_168h`

Every candidate is fit on the training set and scored on the validation set (occupancy percentage points). The best candidate per model (first row) is saved.

## random_forest

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 1.0}` | 6.879 | 4.918 | 4 |
| 2 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 1.0}` | 6.880 | 4.919 | 4 |
| 3 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 10, 'max_features': 1.0}` | 6.915 | 4.943 | 5 |
| 4 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 10, 'max_features': 1.0}` | 6.915 | 4.943 | 4 |
| 5 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 0.5}` | 6.927 | 4.959 | 2 |
| 6 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 0.5}` | 6.930 | 4.962 | 3 |
| 7 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 10, 'max_features': 0.5}` | 6.971 | 4.991 | 3 |
| 8 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 10, 'max_features': 0.5}` | 6.977 | 4.994 | 2 |
| 9 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 20, 'max_features': 1.0}` | 6.994 | 5.003 | 4 |
| 10 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 20, 'max_features': 1.0}` | 6.994 | 5.003 | 3 |
| 11 | `{'n_estimators': 100, 'max_depth': 20, 'min_samples_leaf': 20, 'max_features': 0.5}` | 7.079 | 5.079 | 2 |
| 12 | `{'n_estimators': 100, 'max_depth': None, 'min_samples_leaf': 20, 'max_features': 0.5}` | 7.079 | 5.079 | 2 |

## gradient_boosting

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 6.437 | 4.632 | 53 |
| 2 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 6.457 | 4.646 | 59 |
| 3 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 6.492 | 4.677 | 25 |
| 4 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 6.581 | 4.734 | 27 |
| 5 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 6.662 | 4.809 | 38 |
| 6 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 6.730 | 4.850 | 35 |
| 7 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 6.763 | 4.876 | 16 |
| 8 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 6.880 | 4.965 | 31 |

## linear_regression

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'one_hot': True}` | 7.042 | 5.182 | 0 |
| 2 | `{'one_hot': False}` | 8.108 | 5.982 | 0 |
