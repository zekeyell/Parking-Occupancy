# T9 evaluation on the test set (FR-9 to FR-12)

```
Split dates: train_end=2019-05-01, val_end=2019-05-16
- train: 2019-03-08 00:00:00 to 2019-04-30 23:00:00 (42,357 rows)
- validation: 2019-05-01 00:00:00 to 2019-05-15 23:00:00 (12,170 rows)
- test: 2019-05-16 00:00:00 to 2019-05-31 23:00:00 (12,944 rows)
- rows dropped (missing target or feature): 7,601
```

Errors in occupancy percentage points (pp). All methods are scored on the same test rows. Models were fit on the training set only and tuned on validation (T8).

## Overall (FR-9)

| Method | Rows | RMSE | MAE | R² |
|---|---:|---:|---:|---:|
| Gradient Boosting | 12,944 | 6.14 | 4.38 | 0.927 |
| Random Forest | 12,944 | 6.46 | 4.59 | 0.919 |
| Linear regression (one-hot) | 12,944 | 6.81 | 4.98 | 0.910 |
| Same hour last week | 12,944 | 9.68 | 6.85 | 0.818 |
| Zone-hour training mean | 12,944 | 12.01 | 8.99 | 0.719 |
| Training mean | 12,944 | 22.69 | 19.46 | -0.003 |

## Test RMSE by hour of day

| Hour | Random Forest | Gradient Boosting | Linear regression (one-hot) | Same hour last week | Zone-hour training mean | Training mean |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 5.72 | 5.45 | 5.98 | 10.48 | 14.94 | 24.37 |
| 1 | 4.99 | 4.81 | 5.37 | 10.53 | 13.82 | 26.14 |
| 2 | 4.85 | 4.74 | 5.42 | 10.52 | 12.17 | 27.81 |
| 3 | 4.49 | 4.37 | 5.06 | 10.24 | 10.18 | 29.06 |
| 4 | 4.96 | 4.90 | 5.33 | 9.12 | 9.23 | 30.31 |
| 5 | 5.97 | 5.72 | 6.22 | 9.86 | 9.31 | 28.89 |
| 6 | 6.50 | 5.88 | 7.10 | 9.32 | 9.80 | 23.58 |
| 7 | 7.03 | 6.81 | 7.36 | 9.18 | 10.86 | 19.67 |
| 8 | 6.64 | 6.12 | 6.83 | 9.26 | 11.54 | 17.90 |
| 9 | 7.18 | 6.87 | 7.41 | 8.99 | 12.76 | 14.91 |
| 10 | 7.50 | 7.21 | 8.17 | 9.23 | 12.44 | 19.18 |
| 11 | 6.61 | 6.36 | 7.14 | 8.93 | 11.50 | 22.75 |
| 12 | 5.89 | 5.74 | 5.96 | 9.12 | 11.21 | 23.53 |
| 13 | 5.19 | 5.05 | 5.14 | 8.30 | 10.16 | 23.62 |
| 14 | 6.04 | 5.91 | 6.18 | 9.33 | 10.57 | 21.49 |
| 15 | 7.37 | 6.96 | 7.52 | 9.61 | 11.64 | 17.51 |
| 16 | 6.87 | 6.61 | 7.22 | 9.84 | 12.63 | 16.60 |
| 17 | 7.80 | 7.67 | 7.82 | 10.08 | 11.88 | 17.19 |
| 18 | 7.22 | 7.23 | 8.06 | 9.14 | 10.51 | 19.56 |
| 19 | 7.69 | 6.99 | 7.95 | 10.41 | 10.41 | 23.41 |
| 20 | 6.91 | 6.39 | 7.16 | 9.87 | 11.86 | 23.85 |
| 21 | 7.04 | 6.35 | 7.28 | 11.13 | 14.63 | 21.66 |
| 22 | 6.79 | 6.03 | 7.55 | 9.71 | 15.71 | 20.54 |
| 23 | 6.15 | 5.67 | 6.59 | 9.55 | 15.09 | 22.35 |

## Test RMSE by zone (sorted by Gradient Boosting)

| Zone | Random Forest | Gradient Boosting | Linear regression (one-hot) | Same hour last week | Zone-hour training mean | Training mean |
|---|---:|---:|---:|---:|---:|---:|
| Queensberry | 2.99 | 3.02 | 3.49 | 4.18 | 7.11 | 25.76 |
| Docklands | 3.34 | 3.29 | 3.79 | 5.14 | 8.67 | 20.20 |
| Southbank | 3.79 | 3.73 | 4.35 | 6.33 | 9.42 | 20.32 |
| All | 4.16 | 4.00 | 5.18 | 8.28 | 7.45 | 13.29 |
| Titles | 4.45 | 4.19 | 4.73 | 6.60 | 8.69 | 19.24 |
| Courtney | 4.44 | 4.21 | 4.64 | 5.52 | 12.20 | 21.97 |
| Mint | 4.64 | 4.37 | 4.73 | 6.64 | 10.99 | 17.15 |
| Victoria Market | 4.70 | 4.41 | 4.97 | 5.68 | 13.86 | 29.00 |
| Jolimont | 4.66 | 4.43 | 5.16 | 6.08 | 11.08 | 27.12 |
| Magistrates | 4.93 | 4.46 | 4.92 | 6.68 | 13.08 | 21.39 |
| Supreme | 4.78 | 4.51 | 5.64 | 6.44 | 15.20 | 26.49 |
| Princes Theatre | 4.84 | 4.52 | 5.47 | 6.42 | 9.92 | 23.34 |
| University | 5.11 | 4.58 | 6.14 | 6.41 | 7.73 | 30.91 |
| Regency | 5.37 | 4.67 | 5.63 | 6.97 | 13.72 | 24.88 |
| Hardware | 5.31 | 4.92 | 5.84 | 7.07 | 12.17 | 25.57 |
| County | 5.54 | 5.22 | 6.38 | 7.72 | 12.82 | 19.68 |
| Hyatt | 5.76 | 5.40 | 6.22 | 8.50 | 11.20 | 25.13 |
| Twin Towers | 5.55 | 5.40 | 5.93 | 9.72 | 9.64 | 17.09 |
| Library | 5.83 | 5.48 | 6.34 | 7.78 | 8.78 | 22.83 |
| Spencer | 5.82 | 5.62 | 6.00 | 9.75 | 9.87 | 17.11 |
| McKillop | 5.97 | 5.72 | 6.45 | 9.08 | 12.80 | 25.24 |
| West Melbourne | 5.90 | 5.94 | 6.36 | 6.90 | 8.01 | 15.81 |
| Family | 6.21 | 5.96 | 6.92 | 9.10 | 17.34 | 25.50 |
| Banks | 6.16 | 6.05 | 6.18 | 8.54 | 9.30 | 14.66 |
| Windsor | 6.71 | 6.13 | 7.06 | 10.06 | 9.95 | 21.74 |
| The Mac | 6.49 | 6.24 | 6.39 | 11.33 | 9.65 | 15.58 |
| Markilles | 6.54 | 6.26 | 6.73 | 9.96 | 11.16 | 19.64 |
| Rialto | 7.65 | 7.02 | 8.59 | 8.24 | 15.67 | 23.01 |
| Chinatown | 7.98 | 7.42 | 8.10 | 11.35 | 11.29 | 24.73 |
| Drummond | 8.25 | 7.58 | 8.42 | 10.96 | 15.41 | 30.46 |
| City Square | 9.35 | 9.08 | 9.78 | 14.63 | 15.34 | 29.17 |
| RACV | 10.19 | 9.54 | 9.95 | 18.35 | 15.40 | 20.60 |
| Tavistock | 10.55 | 10.21 | 10.75 | 17.80 | 15.58 | 21.36 |
| Degraves | 14.70 | 14.35 | 14.94 | 22.06 | 17.41 | 19.82 |

## Feature importance: Random Forest (FR-10)

Permutation importance = rise in test RMSE when the feature is shuffled (mean of 5 repeats). Impurity importance comes from training and sums to 1.

| Feature | Permutation (pp) | Std | Impurity |
|---|---:|---:|---:|
| `occ_lag_1h` | 15.862 | 0.090 | 0.828 |
| `occ_lag_168h` | 3.094 | 0.041 | 0.104 |
| `hour` | 2.270 | 0.023 | 0.030 |
| `occ_lag_24h` | 0.505 | 0.015 | 0.019 |
| `day_of_week` | 0.153 | 0.009 | 0.006 |
| `zone_id` | 0.143 | 0.012 | 0.009 |
| `is_weekend` | 0.014 | 0.001 | 0.001 |
| `is_holiday` | 0.000 | 0.000 | 0.003 |

## Feature importance: Gradient Boosting (FR-10)

Permutation importance = rise in test RMSE when the feature is shuffled (mean of 5 repeats). Impurity importance comes from training and sums to 1.

| Feature | Permutation (pp) | Std | Impurity |
|---|---:|---:|---:|
| `occ_lag_1h` | 16.444 | 0.082 | 0.802 |
| `hour` | 3.235 | 0.021 | 0.035 |
| `occ_lag_168h` | 2.444 | 0.048 | 0.127 |
| `occ_lag_24h` | 0.634 | 0.016 | 0.018 |
| `zone_id` | 0.498 | 0.014 | 0.008 |
| `day_of_week` | 0.392 | 0.006 | 0.006 |
| `is_weekend` | 0.033 | 0.002 | 0.001 |
| `is_holiday` | 0.000 | 0.000 | 0.004 |

## Feature importance: Linear regression (one-hot) (FR-10)

Permutation importance = rise in test RMSE when the feature is shuffled (mean of 5 repeats). Impurity importance comes from training and sums to 1.

| Feature | Permutation (pp) | Std | Impurity |
|---|---:|---:|---:|
| `occ_lag_1h` | 16.277 | 0.075 | nan |
| `occ_lag_168h` | 2.826 | 0.042 | nan |
| `hour` | 2.425 | 0.035 | nan |
| `occ_lag_24h` | 0.292 | 0.015 | nan |
| `day_of_week` | 0.039 | 0.006 | nan |
| `zone_id` | 0.003 | 0.001 | nan |
| `is_weekend` | 0.000 | 0.000 | nan |
| `is_holiday` | 0.000 | 0.000 | nan |

## Reload check (FR-12)

| Model | Stored val RMSE | Reloaded val RMSE | Match |
|---|---:|---:|---|
| Random Forest | 6.8793 | 6.8793 | True |
| Gradient Boosting | 6.4374 | 6.4374 | True |
| Linear regression (one-hot) | 7.0423 | 7.0423 | True |

## Next-day horizon (T11 `_h24` models) on the same test period

Rows differ slightly from the main table because the 1-hour lag is not required.

| Method | Rows | RMSE | MAE | R² |
|---|---:|---:|---:|---:|
| Gradient Boosting | 12,956 | 8.33 | 6.05 | 0.865 |
| Random Forest | 12,956 | 8.55 | 6.19 | 0.858 |
| Linear regression (one-hot) | 12,956 | 9.08 | 6.74 | 0.840 |
| Same hour last week | 12,956 | 9.70 | 6.86 | 0.817 |
| Zone-hour training mean | 12,956 | 12.03 | 9.01 | 0.718 |
| Training mean | 12,956 | 22.70 | 19.47 | -0.003 |

## Figures

- `reports/figures/fig_eval_comparison.png`
- `reports/figures/fig_eval_rmse_by_hour.png`
- `reports/figures/fig_eval_rmse_by_zone.png`
- `reports/figures/fig_eval_importance.png`
- `reports/figures/fig_eval_pred_vs_actual.png`
- `reports/figures/fig_eval_residuals.png`
