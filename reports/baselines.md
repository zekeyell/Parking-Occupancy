# FR-7 baselines

```
Split dates: train_end=2019-05-01, val_end=2019-05-16
- train: 2019-03-08 00:00:00 to 2019-04-30 23:00:00 (42,357 rows)
- validation: 2019-05-01 00:00:00 to 2019-05-15 23:00:00 (12,170 rows)
- test: 2019-05-16 00:00:00 to 2019-05-31 23:00:00 (12,944 rows)
- rows dropped (missing target or feature): 7,601
```

Errors in occupancy percentage points.

| Baseline | Set | Rows | RMSE | MAE |
|---|---|---:|---:|---:|
| training mean | validation | 12,170 | 22.88 | 19.73 |
| training mean per zone and hour | validation | 12,170 | 11.97 | 8.95 |
| same hour last week | validation | 12,170 | 10.86 | 7.83 |
| training mean | test | 12,944 | 22.69 | 19.46 |
| training mean per zone and hour | test | 12,944 | 12.01 | 8.99 |
| same hour last week | test | 12,944 | 9.68 | 6.85 |
