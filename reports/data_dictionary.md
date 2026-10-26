# Feature table data dictionary (FR-5)

- Rows: 75,072; zones: 34; windows: 2019-03-01 00:00:00 to 2019-05-31 23:00:00
- Forecast horizon: 1 h. Model features: `hour`, `day_of_week`, `is_weekend`, `is_holiday`, `zone_id`, `occ_lag_1h`, `occ_lag_24h`, `occ_lag_168h`
- Zones excluded from modelling (config `features.exclude_areas`): East Melbourne, Kensington
- Target: `occupancy_rate`

| Column | Feature? | Non-missing | Description |
|---|---|---:|---|
| `AreaName` | no | 75,072 | Zone (precinct) name from the sensor data; 'All' is kept as its own zone. |
| `window_start` | no | 75,072 | Start of the time window (naive Melbourne local time). |
| `occupied_minutes` | no | 75,072 | Bay-minutes with VehiclePresent = true in the window (T3). |
| `monitored_bay_minutes` | no | 75,072 | Bay-minutes covered by any cleaned status period in the window (T3). |
| `occupancy_rate` | no | 74,359 | Target. occupied_minutes / monitored_bay_minutes x 100 (0-100); empty when coverage is too low. |
| `bays_observed` | no | 75,072 | Distinct bays with any coverage in the window (T3). Not a feature: only known after the window. |
| `bays_in_area` | no | 75,072 | Distinct bays seen in the zone over the whole scope (T3). |
| `coverage` | no | 75,072 | monitored_bay_minutes / (bays_in_area x window_minutes) (T3). |
| `hour` | yes | 75,072 | Hour of day of window_start (0-23). |
| `day_of_week` | yes | 75,072 | Day of week of window_start (0 = Monday ... 6 = Sunday). |
| `is_weekend` | yes | 75,072 | 1 if Saturday or Sunday, else 0. |
| `is_holiday` | yes | 75,072 | 1 if the date is a Victorian public holiday (config features.holidays), else 0. |
| `month` | no | 75,072 | Month of window_start (1-12). Not a model input for the Mar-May scope: training has no May rows. |
| `zone_id` | yes | 75,072 | Integer code of AreaName (alphabetical order; mapping below). |
| `occ_lag_1h` | yes | 74,325 | occupancy_rate of the same zone 1 hour(s) earlier (past windows only). |
| `occ_lag_24h` | yes | 73,543 | occupancy_rate of the same zone 24 hour(s) earlier (past windows only). |
| `occ_lag_168h` | yes | 68,647 | occupancy_rate of the same zone 168 hour(s) earlier (past windows only). |

## zone_id mapping

| zone_id | AreaName |
|---:|---|
| 0 | All |
| 1 | Banks |
| 2 | Chinatown |
| 3 | City Square |
| 4 | County |
| 5 | Courtney |
| 6 | Degraves |
| 7 | Docklands |
| 8 | Drummond |
| 9 | Family |
| 10 | Hardware |
| 11 | Hyatt |
| 12 | Jolimont |
| 13 | Library |
| 14 | Magistrates |
| 15 | Markilles |
| 16 | McKillop |
| 17 | Mint |
| 18 | Princes Theatre |
| 19 | Queensberry |
| 20 | RACV |
| 21 | Regency |
| 22 | Rialto |
| 23 | Southbank |
| 24 | Spencer |
| 25 | Supreme |
| 26 | Tavistock |
| 27 | The Mac |
| 28 | Titles |
| 29 | Twin Towers |
| 30 | University |
| 31 | Victoria Market |
| 32 | West Melbourne |
| 33 | Windsor |
