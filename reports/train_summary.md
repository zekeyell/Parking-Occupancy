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
| 1 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 1, 'max_features': 0.5}` | 6.860 | 4.918 | 9 |
| 2 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 1, 'max_features': 0.5}` | 6.862 | 4.921 | 9 |
| 3 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 2, 'max_features': 1.0}` | 6.864 | 4.913 | 13 |
| 4 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 2, 'max_features': 1.0}` | 6.865 | 4.913 | 12 |
| 5 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 2, 'max_features': 0.5}` | 6.867 | 4.919 | 8 |
| 6 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 1.0}` | 6.868 | 4.910 | 11 |
| 7 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 1.0}` | 6.868 | 4.910 | 11 |
| 8 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 2, 'max_features': 0.5}` | 6.868 | 4.915 | 7 |
| 9 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 1, 'max_features': 1.0}` | 6.873 | 4.922 | 16 |
| 10 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 1, 'max_features': 1.0}` | 6.873 | 4.921 | 15 |
| 11 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 0.5}` | 6.917 | 4.948 | 6 |
| 12 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 0.5}` | 6.918 | 4.951 | 6 |

## gradient_boosting

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 6.437 | 4.632 | 52 |
| 2 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 6.457 | 4.646 | 50 |
| 3 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 6.492 | 4.677 | 48 |
| 4 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 6.581 | 4.734 | 47 |
| 5 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 6.662 | 4.809 | 31 |
| 6 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 6.730 | 4.850 | 48 |
| 7 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 6.763 | 4.876 | 30 |
| 8 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 6.880 | 4.965 | 30 |
