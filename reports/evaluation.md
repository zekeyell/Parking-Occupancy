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
| Random Forest | 12,944 | 6.38 | 4.53 | 0.921 |
| Same hour last week | 12,944 | 9.68 | 6.85 | 0.818 |
| Zone-hour training mean | 12,944 | 12.01 | 8.99 | 0.719 |
| Training mean | 12,944 | 22.69 | 19.46 | -0.003 |

## Test RMSE by hour of day

| Hour | Random Forest | Gradient Boosting | Same hour last week | Zone-hour training mean | Training mean |
|---|---:|---:|---:|---:|---:|
| 0 | 5.60 | 5.45 | 10.48 | 14.94 | 24.37 |
| 1 | 4.96 | 4.81 | 10.53 | 13.82 | 26.14 |
| 2 | 4.89 | 4.74 | 10.52 | 12.17 | 27.81 |
| 3 | 4.52 | 4.37 | 10.24 | 10.18 | 29.06 |
| 4 | 5.01 | 4.90 | 9.12 | 9.23 | 30.31 |
| 5 | 5.87 | 5.72 | 9.86 | 9.31 | 28.89 |
| 6 | 6.39 | 5.88 | 9.32 | 9.80 | 23.58 |
| 7 | 6.86 | 6.81 | 9.18 | 10.86 | 19.67 |
| 8 | 6.37 | 6.12 | 9.26 | 11.54 | 17.90 |
| 9 | 7.04 | 6.87 | 8.99 | 12.76 | 14.91 |
| 10 | 7.41 | 7.21 | 9.23 | 12.44 | 19.18 |
| 11 | 6.57 | 6.36 | 8.93 | 11.50 | 22.75 |
| 12 | 5.84 | 5.74 | 9.12 | 11.21 | 23.53 |
| 13 | 5.08 | 5.05 | 8.30 | 10.16 | 23.62 |
| 14 | 5.99 | 5.91 | 9.33 | 10.57 | 21.49 |
| 15 | 7.29 | 6.96 | 9.61 | 11.64 | 17.51 |
| 16 | 6.99 | 6.61 | 9.84 | 12.63 | 16.60 |
| 17 | 7.62 | 7.67 | 10.08 | 11.88 | 17.19 |
| 18 | 7.31 | 7.23 | 9.14 | 10.51 | 19.56 |
| 19 | 7.52 | 6.99 | 10.41 | 10.41 | 23.41 |
| 20 | 6.75 | 6.39 | 9.87 | 11.86 | 23.85 |
| 21 | 6.93 | 6.35 | 11.13 | 14.63 | 21.66 |
| 22 | 6.65 | 6.03 | 9.71 | 15.71 | 20.54 |
| 23 | 6.15 | 5.67 | 9.55 | 15.09 | 22.35 |

## Test RMSE by zone (sorted by Gradient Boosting)

| Zone | Random Forest | Gradient Boosting | Same hour last week | Zone-hour training mean | Training mean |
|---|---:|---:|---:|---:|---:|
| Queensberry | 2.95 | 3.02 | 4.18 | 7.11 | 25.76 |
| Docklands | 3.24 | 3.29 | 5.14 | 8.67 | 20.20 |
| Southbank | 3.66 | 3.73 | 6.33 | 9.42 | 20.32 |
| All | 4.09 | 4.00 | 8.28 | 7.45 | 13.29 |
| Titles | 4.40 | 4.19 | 6.60 | 8.69 | 19.24 |
| Courtney | 4.31 | 4.21 | 5.52 | 12.20 | 21.97 |
| Mint | 4.61 | 4.37 | 6.64 | 10.99 | 17.15 |
| Victoria Market | 4.50 | 4.41 | 5.68 | 13.86 | 29.00 |
| Jolimont | 4.56 | 4.43 | 6.08 | 11.08 | 27.12 |
| Magistrates | 4.86 | 4.46 | 6.68 | 13.08 | 21.39 |
| Supreme | 4.75 | 4.51 | 6.44 | 15.20 | 26.49 |
| Princes Theatre | 4.76 | 4.52 | 6.42 | 9.92 | 23.34 |
| University | 4.96 | 4.58 | 6.41 | 7.73 | 30.91 |
| Regency | 5.31 | 4.67 | 6.97 | 13.72 | 24.88 |
| Hardware | 5.23 | 4.92 | 7.07 | 12.17 | 25.57 |
| County | 5.39 | 5.22 | 7.72 | 12.82 | 19.68 |
| Hyatt | 5.64 | 5.40 | 8.50 | 11.20 | 25.13 |
| Twin Towers | 5.48 | 5.40 | 9.72 | 9.64 | 17.09 |
| Library | 5.67 | 5.48 | 7.78 | 8.78 | 22.83 |
| Spencer | 5.90 | 5.62 | 9.75 | 9.87 | 17.11 |
| McKillop | 5.95 | 5.72 | 9.08 | 12.80 | 25.24 |
| West Melbourne | 5.76 | 5.94 | 6.90 | 8.01 | 15.81 |
| Family | 6.18 | 5.96 | 9.10 | 17.34 | 25.50 |
| Banks | 6.11 | 6.05 | 8.54 | 9.30 | 14.66 |
| Windsor | 6.64 | 6.13 | 10.06 | 9.95 | 21.74 |
| The Mac | 6.44 | 6.24 | 11.33 | 9.65 | 15.58 |
| Markilles | 6.51 | 6.26 | 9.96 | 11.16 | 19.64 |
| Rialto | 7.33 | 7.02 | 8.24 | 15.67 | 23.01 |
| Chinatown | 7.81 | 7.42 | 11.35 | 11.29 | 24.73 |
| Drummond | 8.26 | 7.58 | 10.96 | 15.41 | 30.46 |
| City Square | 9.37 | 9.08 | 14.63 | 15.34 | 29.17 |
| RACV | 10.06 | 9.54 | 18.35 | 15.40 | 20.60 |
| Tavistock | 10.60 | 10.21 | 17.80 | 15.58 | 21.36 |
| Degraves | 14.55 | 14.35 | 22.06 | 17.41 | 19.82 |

## Feature importance: Random Forest (FR-10)

Permutation importance = rise in test RMSE when the feature is shuffled (mean of 5 repeats). Impurity importance comes from training and sums to 1.

| Feature | Permutation (pp) | Std | Impurity |
|---|---:|---:|---:|
| `occ_lag_1h` | 15.104 | 0.084 | 0.544 |
| `occ_lag_168h` | 3.562 | 0.060 | 0.254 |
| `hour` | 2.031 | 0.023 | 0.060 |
| `occ_lag_24h` | 0.719 | 0.021 | 0.111 |
| `day_of_week` | 0.234 | 0.006 | 0.011 |
| `zone_id` | 0.170 | 0.012 | 0.015 |
| `is_weekend` | 0.033 | 0.002 | 0.002 |
| `is_holiday` | -0.000 | 0.000 | 0.005 |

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

## Reload check (FR-12)

| Model | Stored val RMSE | Reloaded val RMSE | Match |
|---|---:|---:|---|
| Random Forest | 6.8604 | 6.8604 | True |
| Gradient Boosting | 6.4374 | 6.4374 | True |

## Next-day horizon (T11 `_h24` models) on the same test period

Rows differ slightly from the main table because the 1-hour lag is not required.

| Method | Rows | RMSE | MAE | R² |
|---|---:|---:|---:|---:|
| Gradient Boosting | 12,956 | 8.33 | 6.05 | 0.865 |
| Random Forest | 12,956 | 8.53 | 6.16 | 0.859 |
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
