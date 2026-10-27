# T5 exploratory data analysis

Source: `data/shared/occupancy.parquet` (79,488 zone-hours). Figures 1-2 use the 34 modelled zones; figures 3-4 show all 36 zones (excluded: Kensington, East Melbourne).

## Figures

1. `reports/figures/fig_heatmap_hour_weekday.png`: mean occupancy by hour x weekday
2. `reports/figures/fig_hourly_day_type.png`: mean occupancy by hour, weekdays vs Saturday vs Sunday
3. `reports/figures/fig_zone_mean.png`: mean occupancy per zone
4. `reports/figures/fig_coverage_zone_day.png`: daily coverage per zone

## Findings

- Highest cell: Sun 13:00 (82.1%); lowest: Tue 04:00 (23.7%).
- Weekdays: minimum 25.3% at 04:00, maximum 73.9% at 12:00. Saturday: maximum 81.1% at 20:00. Sunday: maximum 82.1% at 13:00.
- Saturday minus weekday: 10:00-16:00 average -7.9 points; 18:00-22:00 average +11.5 points.
- Sunday minus weekday: 10:00-16:00 average +10.1 points; 18:00-22:00 average +3.9 points.
- Modelled zones: mean rate from 32.9% (Victoria Market) to 67.5% (Markilles); median coverage 0.76-1.00.
- Excluded Kensington: 1 bays, median coverage 0.00, rate present in 28% of windows.
- Excluded East Melbourne: 133 bays, median coverage 0.35, rate present in 26% of windows.

## Mean occupancy by hour (%)

| Hour | Weekday | Saturday | Sunday |
|---:|---:|---:|---:|
| 00:00 | 38.1 | 58.5 | 63.7 |
| 01:00 | 33.0 | 50.9 | 56.8 |
| 02:00 | 29.5 | 42.4 | 49.9 |
| 03:00 | 27.1 | 35.2 | 42.0 |
| 04:00 | 25.3 | 30.4 | 36.6 |
| 05:00 | 27.7 | 27.7 | 33.2 |
| 06:00 | 36.0 | 29.6 | 33.5 |
| 07:00 | 41.6 | 31.9 | 37.6 |
| 08:00 | 43.3 | 35.3 | 45.0 |
| 09:00 | 53.2 | 43.7 | 57.9 |
| 10:00 | 67.9 | 53.0 | 69.3 |
| 11:00 | 73.3 | 59.0 | 78.0 |
| 12:00 | 73.9 | 62.0 | 81.0 |
| 13:00 | 73.4 | 64.0 | 82.1 |
| 14:00 | 70.1 | 64.7 | 81.9 |
| 15:00 | 62.6 | 60.8 | 78.9 |
| 16:00 | 53.7 | 56.0 | 74.1 |
| 17:00 | 50.0 | 53.7 | 71.8 |
| 18:00 | 58.3 | 64.0 | 73.9 |
| 19:00 | 68.4 | 75.9 | 75.1 |
| 20:00 | 70.6 | 81.1 | 72.1 |
| 21:00 | 65.6 | 80.5 | 63.8 |
| 22:00 | 56.1 | 75.0 | 53.6 |
| 23:00 | 48.3 | 69.8 | 46.3 |
