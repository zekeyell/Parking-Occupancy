"""Tests for FR-2/FR-3 helpers in src/clean.py (synthetic data only)."""
import pandas as pd

from src.clean import Profile, scope_mask, typed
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
