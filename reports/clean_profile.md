# FR-2 profile (whole file)

- Rows: 42,672,743; in scope: 10,117,066
- Zero-length periods (departure == arrival): 21,046

## DurationMinutes

- Max: 468,273; values >= 1000 (thousands separator in source): 11,711; unparseable: 0
- Rows with DurationMinutes == 999: 21
- Rows whose timestamp difference is >= 999 min: 11,729
- Timestamp difference for 999 rows (sample n=21): min 998.6, median 999.3, max 999.8 min
- Rows where |DurationMinutes - timestamp diff| > 1 min: 0

## AreaName = "All"

- Rows: 2,042,347; VehiclePresent true: 1,028,995
- Distinct bays: 416; of these also recorded under another area: 0
- Top streets: ALBERT STREET (521,147), JOLIMONT STREET (269,902), WELLINGTON PARADE SOUTH (233,061), JOLIMONT TERRACE (208,981), JOLIMONT ROAD (155,644), BERRY STREET (107,132), VICTORIA PARADE (105,879), COLLINS STREET (87,894), AGNES STREET (80,824), SIMPSON STREET (63,948)

## Bays recorded under more than one AreaName

- Count: 0
