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
| 1 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 2, 'max_features': 0.5}` | 9.009 | 6.613 | 3 |
| 2 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 0.5}` | 9.016 | 6.633 | 3 |
| 3 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 2, 'max_features': 0.5}` | 9.016 | 6.620 | 4 |
| 4 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 1, 'max_features': 0.5}` | 9.023 | 6.622 | 4 |
| 5 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 0.5}` | 9.025 | 6.636 | 3 |
| 6 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 1, 'max_features': 0.5}` | 9.038 | 6.639 | 5 |
| 7 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 5, 'max_features': 1.0}` | 9.263 | 6.812 | 6 |
| 8 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 5, 'max_features': 1.0}` | 9.264 | 6.813 | 6 |
| 9 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 2, 'max_features': 1.0}` | 9.284 | 6.818 | 8 |
| 10 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 2, 'max_features': 1.0}` | 9.296 | 6.828 | 7 |
| 11 | `{'n_estimators': 300, 'max_depth': 20, 'min_samples_leaf': 1, 'max_features': 1.0}` | 9.306 | 6.835 | 8 |
| 12 | `{'n_estimators': 300, 'max_depth': None, 'min_samples_leaf': 1, 'max_features': 1.0}` | 9.325 | 6.854 | 13 |

## gradient_boosting

| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |
|---:|---|---:|---:|---:|
| 1 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 8.763 | 6.434 | 70 |
| 2 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 8.858 | 6.507 | 70 |
| 3 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 5, 'subsample': 0.8}` | 8.868 | 6.520 | 18 |
| 4 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 5, 'subsample': 0.8}` | 8.994 | 6.627 | 18 |
| 5 | `{'n_estimators': 600, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 9.065 | 6.705 | 44 |
| 6 | `{'n_estimators': 600, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 9.182 | 6.805 | 29 |
| 7 | `{'n_estimators': 300, 'learning_rate': 0.1, 'max_depth': 3, 'subsample': 0.8}` | 9.202 | 6.825 | 11 |
| 8 | `{'n_estimators': 300, 'learning_rate': 0.05, 'max_depth': 3, 'subsample': 0.8}` | 9.304 | 6.906 | 11 |
