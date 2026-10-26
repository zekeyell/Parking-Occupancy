# FR-1 Schema summary

> **Correction (2026-10-27):** this scan read `DurationMinutes` values of 1,000 or more (written with a comma, e.g. "1,440") as missing. The DurationMinutes min/max/negative figures below are therefore wrong. Corrected whole-file figures are in `reports/clean_profile.md`: max 468,273 min, 11,729 periods of 999+ min, 999 is not a cap.

- Source: `7pgd-bdf2.zip`
- Rows: 42,672,743
- Columns: 20
- Scan time: 710 s

## Columns

| Column | Nulls | Null % | Example |
|---|---:|---:|---|
| DeviceId | 0 | 0.00 | 23915 |
| ArrivalTime | 0 | 0.00 | 11/03/2019 03:00:56 AM |
| DepartureTime | 0 | 0.00 | 11/03/2019 03:07:26 AM |
| DurationMinutes | 0 | 0.00 | 7 |
| StreetMarker | 0 | 0.00 | 2374N |
| SignPlateID | 15,022,691 | 35.20 | 287 |
| Sign | 15,022,691 | 35.20 | 1P MTR M-SAT 7:30-18:30 |
| AreaName | 18,229 | 0.04 | Windsor |
| StreetId | 0 | 0.00 | 123 |
| StreetName | 0 | 0.00 | BOURKE STREET |
| BetweenStreet1ID | 0 | 0.00 | 1221 |
| BetweenStreet1 | 0 | 0.00 | RUSSELL STREET |
| BetweenStreet2ID | 32,251 | 0.08 | 647 |
| BetweenStreet2 | 32,251 | 0.08 | EXHIBITION STREET |
| SideOfStreet | 0 | 0.00 | 3 |
| SideOfStreetCode | 0 | 0.00 | N |
| SideName | 0 | 0.00 | North |
| BayId | 0 | 0.00 | 1753 |
| InViolation | 0 | 0.00 | false |
| VehiclePresent | 0 | 0.00 | false |

## Time range (naive local time)

- ArrivalTime: 2019-01-01 00:00:00 to 2019-12-31 23:59:22 (unparseable: 0)
- DepartureTime: 2019-01-01 00:00:00 to 2019-12-31 23:59:54 (unparseable: 0)
- Rows with DepartureTime < ArrivalTime: 166

## DurationMinutes

- Min: -894.0, max: 999.0
- Negative values: 31

## Boolean columns

- InViolation: false: 41,113,850, true: 1,558,893
- VehiclePresent: false: 20,080,931, true: 22,591,812

## Distinct values

- DeviceId: 6,665
- BayId: 5,013
- StreetMarker: 5,013
- AreaName: 37
- StreetName: 123
- AreaName values: All, Banks, Chinatown, City Square, County, Courtney, Degraves, Docklands, Domain, Drummond, East Melbourne, Family, Hardware, Hyatt, Jolimont, Kensington, Library, Magistrates, Markilles, McKillop, Mint, Princes Theatre, Queensberry, RACV, Regency, Rialto, Southbank, Spencer, Supreme, Tavistock, The Mac, Titles, Twin Towers, University, Victoria Market, West Melbourne, Windsor

- Exact duplicate rows (within chunks): 333
