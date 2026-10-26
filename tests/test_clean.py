"""Tests for FR-2/FR-3 helpers in src/clean.py (synthetic data only)."""
import pandas as pd
import pytest

from src.clean import Profile, clean_periods, scope_mask, trim_overlaps, typed
from src.load import parse_duration


def raw(rows):
    cols = ["DeviceId", "ArrivalTime", "DepartureTime", "DurationMinutes", "StreetMarker",
            "AreaName", "StreetId", "StreetName", "BayId", "InViolation", "VehiclePresent"]
    return pd.DataFrame(rows, columns=cols, dtype=str)


def test_parse_duration_thousands_separator():
    # Source writes values >= 1000 as "1,440"; FR-1 originally read these as missing.
    s = parse_duration(pd.Series(["7", "1,440", "-894", "x", None]))
    assert s.tolist()[:3] == [7, 1440, -894]
    assert s.isna().tolist()[3:] == [True, True]


def test_typed_dtypes_and_booleans():
    df = typed(raw([["1", "03/01/2019 01:00:00 PM", "03/01/2019 01:30:00 PM", "30", "A1",
                     "Banks", "5", "X ST", "10", "FALSE", "true"]]))
    assert df["ArrivalTime"].iloc[0] == pd.Timestamp("2019-03-01 13:00")
    assert df["DurationMinutes"].iloc[0] == 30
    assert bool(df["VehiclePresent"].iloc[0])
    assert not bool(df["InViolation"].iloc[0])


def _periods(pairs, areas=None):
    areas = areas or ["Banks"] * len(pairs)
    return pd.DataFrame({
        "ArrivalTime": pd.to_datetime([a for a, _ in pairs]),
        "DepartureTime": pd.to_datetime([d for _, d in pairs]),
        "AreaName": areas,
    })


def test_scope_mask_overlap_rules():
    start, end = pd.Timestamp("2019-03-01"), pd.Timestamp("2019-06-01")
    df = _periods([
        ("2019-02-28 23:00", "2019-03-01 01:00"),  # straddles start -> keep
        ("2019-05-31 23:00", "2019-06-01 01:00"),  # straddles end -> keep
        ("2019-02-01 10:00", "2019-02-01 11:00"),  # before -> drop
        ("2019-06-01 00:00", "2019-06-01 01:00"),  # starts exactly at exclusive end -> drop
        ("2019-04-01 11:00", "2019-04-01 10:00"),  # reversed but in range -> keep (cleaning drops it)
    ])
    assert scope_mask(df, start, end).tolist() == [True, True, False, False, True]


def test_scope_mask_areas():
    df = _periods([("2019-04-01 10:00", "2019-04-01 11:00")] * 2, areas=["Banks", "Mint"])
    m = scope_mask(df, pd.Timestamp("2019-03-01"), pd.Timestamp("2019-06-01"), ["Mint"])
    assert m.tolist() == [False, True]


def test_profile_counts():
    df = typed(raw([
        ["1", "03/01/2019 12:00:00 AM", "03/02/2019 12:00:00 AM", "1,440", "A1", "All", "5", "X ST", "10", "false", "true"],
        ["2", "03/01/2019 01:00:00 PM", "03/01/2019 01:00:00 PM", "0", "A2", "Banks", "5", "X ST", "11", "false", "false"],
        ["3", "03/01/2019 01:00:00 PM", "03/01/2019 01:30:00 PM", "30", "A3", "Mint", "6", "Y ST", "10", "false", "true"],
    ]))
    p = Profile()
    p.update(df)
    assert p.dur_max == 1440 and p.dur_ge_1000 == 1
    assert p.zero_length == 1 and p.dur_mismatch_gt1 == 0
    assert p.all_rows == 1 and p.all_vp_true == 1
    assert p.bay_areas[10] == {"All", "Mint"}  # bay 10 seen under two areas
    assert "Bays recorded under more than one AreaName" in p.to_markdown()


# --- cleaning rules R1-R9 -------------------------------------------------------------

def periods(rows):
    """rows: (BayId, arrival, departure, VehiclePresent[, AreaName[, DeviceId]])."""
    out = []
    for r in rows:
        bay, a, d, vp = r[:4]
        area = r[4] if len(r) > 4 else "Banks"
        dev = r[5] if len(r) > 5 else bay
        out.append({"DeviceId": dev, "BayId": bay, "AreaName": area,
                    "ArrivalTime": pd.Timestamp(a), "DepartureTime": pd.Timestamp(d),
                    "VehiclePresent": vp})
    df = pd.DataFrame(out)
    df["VehiclePresent"] = df["VehiclePresent"].astype("boolean")
    df["AreaName"] = df["AreaName"].astype(object)
    return df


GOOD = (1, "2019-03-04 10:00", "2019-03-04 11:00", True)


def test_r1_drops_reversed():
    df, st = clean_periods(periods([GOOD, (2, "2019-03-04 11:00", "2019-03-04 10:00", True)]))
    assert st["R1 reversed"] == 1 and df["BayId"].tolist() == [1]


def test_r2_drops_zero_length():
    df, st = clean_periods(periods([GOOD, (2, "2019-03-04 10:00", "2019-03-04 10:00", False)]))
    assert st["R2 zero-length"] == 1 and len(df) == 1


def test_r3_drops_exact_duplicates_keeps_one():
    df, st = clean_periods(periods([GOOD, GOOD]))
    assert st["R3 exact duplicate"] == 1 and len(df) == 1


def test_r4_drops_conflicting_vehicle_present():
    other = (1, "2019-03-04 10:00", "2019-03-04 11:00", False)
    df, st = clean_periods(periods([GOOD, other, (2, "2019-03-04 10:00", "2019-03-04 11:00", True)]))
    assert st["R4 conflicting VehiclePresent"] == 2 and df["BayId"].tolist() == [2]


def test_r5_drops_periods_longer_than_a_day():
    df, st = clean_periods(periods([GOOD, (2, "2019-02-05 02:57", "2019-12-27 07:30", True),
                                    (3, "2019-03-04 06:00", "2019-03-05 06:00", True)]))
    assert st["R5 longer than 1 day"] == 1
    assert sorted(df["BayId"]) == [1, 3]  # exactly 1,440 min not at midnight is kept


def test_r6_midnight_days_optional():
    rows = [GOOD, (2, "2019-03-03 00:00", "2019-03-04 00:00", True)]
    df, st = clean_periods(periods(rows))
    assert st["R6 midnight-to-midnight day"] == 1 and df["BayId"].tolist() == [1]
    df, st = clean_periods(periods(rows), {"drop_midnight_days": False})
    assert st["R6 midnight-to-midnight day"] == 0 and len(df) == 2


def test_r7_trims_and_drops_contained_overlaps():
    df = periods([
        (1, "2019-03-04 10:00", "2019-03-04 11:00", False),
        (1, "2019-03-04 10:30", "2019-03-04 12:00", True),   # overlaps 30 min -> starts 11:00
        (1, "2019-03-04 10:45", "2019-03-04 11:30", False),  # inside earlier periods -> dropped
        (2, "2019-03-04 10:30", "2019-03-04 11:00", True),   # other bay: untouched
    ])
    out, trimmed, contained = trim_overlaps(df)
    assert (trimmed, contained) == (1, 1)
    b1 = out[out["BayId"] == 1].sort_values("ArrivalTime")
    assert b1["ArrivalTime"].tolist() == [pd.Timestamp("2019-03-04 10:00"), pd.Timestamp("2019-03-04 11:00")]
    assert out[out["BayId"] == 2]["ArrivalTime"].iloc[0] == pd.Timestamp("2019-03-04 10:30")
    cleaned, st = clean_periods(df)
    assert st["R7 overlap trimmed"] == 1 and st["R7 overlap contained (dropped)"] == 1
    # No bay counts more covered minutes than wall-clock time.
    assert cleaned[cleaned["BayId"] == 1]["Minutes"].sum() == 120


def test_r7_dst_repeated_hour_and_device_swap():
    # 2019-04-07: 02:00-03:00 local happens twice; a second device reports for the same bay.
    df = periods([
        (5, "2019-04-07 01:05", "2019-04-07 02:07", False, "Regency", 100),
        (5, "2019-04-07 02:00", "2019-04-07 03:01", True, "Regency", 200),
    ])
    out, st = clean_periods(df)
    assert st["R7 overlap trimmed"] == 1
    assert out["Minutes"].tolist() == [62, 54]


def test_r8_drops_missing_area():
    df, st = clean_periods(periods([GOOD, (2, "2019-03-04 10:00", "2019-03-04 11:00", True, None)]))
    assert st["R8 AreaName missing"] == 1 and df["BayId"].tolist() == [1]


def test_r8_fills_area_from_same_bay():
    df, st = clean_periods(periods([
        (1, "2019-03-04 10:00", "2019-03-04 11:00", True, "Mint"),
        (1, "2019-03-04 11:00", "2019-03-04 12:00", False, None),   # same bay -> filled with "Mint"
        (2, "2019-03-04 10:00", "2019-03-04 11:00", True, None),    # bay never has an area -> dropped
    ]))
    assert st["R8 AreaName filled from bay"] == 1 and st["R8 AreaName missing"] == 1
    assert df["AreaName"].tolist() == ["Mint", "Mint"] and df["BayId"].tolist() == [1, 1]


def test_r9_all_area_keep_or_drop():
    rows = [GOOD, (2, "2019-03-04 10:00", "2019-03-04 11:00", True, "All")]
    df, st = clean_periods(periods(rows))
    assert st['R9 AreaName "All"'] == 0 and len(df) == 2
    df, st = clean_periods(periods(rows), {"all_area": "drop"})
    assert st['R9 AreaName "All"'] == 1 and df["AreaName"].tolist() == ["Banks"]
    with pytest.raises(ValueError):
        clean_periods(periods(rows), {"all_area": "remap"})


def test_clean_counts_add_up():
    df = periods([GOOD, GOOD, (2, "2019-03-04 11:00", "2019-03-04 10:00", True)])
    out, st = clean_periods(df)
    not_removals = {"R7 overlap trimmed", "R8 AreaName filled from bay"}
    removed = sum(v for k, v in st.items() if k.startswith("R") and k not in not_removals)
    assert st["input"] - removed == st["output"] == len(out)
