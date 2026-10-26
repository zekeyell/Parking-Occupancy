# FR-2 cleaning summary (scope)

Options: drop_midnight_days=True, all_area=keep

| Step | Rows |
|---|---|
| input | 10,117,066 |
| R1 reversed | 122 |
| R2 zero-length | 7,263 |
| R3 exact duplicate | 68 |
| R4 conflicting VehiclePresent | 24 |
| R5 longer than 1 day | 13 |
| R6 midnight-to-midnight day | 1,481 |
| R7 overlap contained (dropped) | 17,463 |
| R7 overlap trimmed | 7,876 |
| R8 AreaName filled from bay | 0 |
| R8 AreaName missing | 2,824 |
| R9 AreaName "All" | 0 |
| output | 10,087,808 |

- Bays: 4,370; areas: 36
- Period: 2019-02-28 09:30:00 to 2019-06-01 00:00:00
- Covered minutes: 504,134,426; VehiclePresent minutes: 241,124,811 (47.8%)
