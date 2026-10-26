"""Tests for FR-4 (src/occupancy.py), synthetic data only."""
import numpy as np
import pandas as pd
import pytest

from src.occupancy import COLUMNS, compute_occupancy, split_into_windows

START = pd.Timestamp("2019-03-04 00:00")
END = pd.Timestamp("2019-03-05 00:00")  # one day = 24 hourly windows


def periods(rows):
    """rows: (BayId, arrival, departure, VehiclePresent[, AreaName])."""
    df = pd.DataFrame([{
        "BayId": r[0], "ArrivalTime": pd.Timestamp(r[1]), "DepartureTime": pd.Timestamp(r[2]),
        "VehiclePresent": r[3], "AreaName": r[4] if len(r) > 4 else "Banks",
    } for r in rows])
    df["VehiclePresent"] = df["VehiclePresent"].astype("boolean")
    df["BayId"] = df["BayId"].astype("Int32")
    return df


def occ(rows, **kw):
    out = compute_occupancy(periods(rows), START, END, **kw)
    return out.set_index(["AreaName", "window_start"])


def at(table, hour, area="Banks"):
    return table.loc[(area, START + pd.Timedelta(hours=hour))]


def test_fifteen_of_sixty_minutes_is_25_percent():
    # PRD FR-4 acceptance: a bay occupied 15 of 60 monitored minutes -> 25%.
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 10:15", True),
             (1, "2019-03-04 10:15", "2019-03-04 11:00", False)])
    r = at(t, 10)
    assert r["occupied_minutes"] == 15 and r["monitored_bay_minutes"] == 60
    assert r["occupancy_rate"] == pytest.approx(25.0)
    assert r["coverage"] == pytest.approx(1.0) and r["bays_observed"] == 1


def test_stay_crossing_window_boundary_is_split():
    # PRD FR-4 acceptance: 10:40-11:20 -> 20 min in the 10:00 window, 20 in the 11:00 window.
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 10:40", False),
             (1, "2019-03-04 10:40", "2019-03-04 11:20", True),
             (1, "2019-03-04 11:20", "2019-03-04 12:00", False)])
    assert at(t, 10)["occupied_minutes"] == 20 and at(t, 11)["occupied_minutes"] == 20
    assert at(t, 10)["occupancy_rate"] == pytest.approx(100 * 20 / 60)
    assert at(t, 11)["monitored_bay_minutes"] == 60


def test_long_period_spans_many_windows():
    pieces = split_into_windows(periods([(1, "2019-03-04 09:30", "2019-03-04 13:15", True)]),
                                START, END, 60)
    assert pieces["window"].tolist() == [9, 10, 11, 12, 13]
    assert pieces["minutes"].tolist() == [30, 60, 60, 60, 15]


def test_period_ending_on_boundary_does_not_touch_next_window():
    pieces = split_into_windows(periods([(1, "2019-03-04 10:00", "2019-03-04 11:00", True)]), START, END, 60)
    assert pieces["window"].tolist() == [10] and pieces["minutes"].tolist() == [60]


def test_open_ended_periods_are_clipped_to_scope():
    # Periods starting before the scope or running past its end are clipped.
    t = occ([(1, "2019-03-03 23:30", "2019-03-04 00:30", True),
             (1, "2019-03-04 23:45", "2019-03-05 02:00", True),
             (1, "2019-03-02 10:00", "2019-03-02 11:00", True)])   # entirely outside: ignored
    assert at(t, 0)["occupied_minutes"] == 30
    assert at(t, 23)["occupied_minutes"] == 15
    assert t["occupied_minutes"].sum() == 45
    assert t.index.get_level_values("window_start").max() == START + pd.Timedelta(hours=23)


def test_rates_bounded_and_gaps_count_as_unmonitored():
    # Bay 1 monitored 30 of 60 min (gap 10:30-11:00), bay 2 fully monitored.
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 10:30", True),
             (2, "2019-03-04 10:00", "2019-03-04 11:00", False)])
    r = at(t, 10)
    assert r["monitored_bay_minutes"] == 90 and r["coverage"] == pytest.approx(0.75)
    assert r["occupancy_rate"] == pytest.approx(100 * 30 / 90)  # gap is not counted as vacant
    rates = t["occupancy_rate"].dropna()
    assert rates.between(0, 100).all()
    assert (t["coverage"] <= 1 + 1e-9).all()


def test_complete_grid_and_low_coverage_is_nan():
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 10:20", True),          # coverage 1/3 at 10:00
             (2, "2019-03-04 12:00", "2019-03-04 13:00", True, "Mint")])
    assert len(t) == 2 * 24                                               # every zone x every hour
    assert set(t.index.get_level_values("AreaName")) == {"Banks", "Mint"}
    assert np.isnan(at(t, 10)["occupancy_rate"])                          # below 0.5 coverage
    assert at(t, 10)["occupied_minutes"] == 20                            # raw minutes still kept
    assert np.isnan(at(t, 3)["occupancy_rate"]) and at(t, 3)["monitored_bay_minutes"] == 0
    assert at(t, 12, "Mint")["occupancy_rate"] == pytest.approx(100)
    t2 = occ([(1, "2019-03-04 10:00", "2019-03-04 10:20", True)], min_coverage=0.3)
    assert at(t2, 10)["occupancy_rate"] == pytest.approx(100)


def test_bays_in_area_and_observed():
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 11:00", True),
             (2, "2019-03-04 14:00", "2019-03-04 15:00", False)])
    assert (t["bays_in_area"] == 2).all()
    assert at(t, 10)["bays_observed"] == 1 and at(t, 10)["coverage"] == pytest.approx(0.5)
    assert at(t, 10)["occupancy_rate"] == pytest.approx(100)


def test_thirty_minute_windows():
    t = occ([(1, "2019-03-04 10:00", "2019-03-04 10:45", True),
             (1, "2019-03-04 10:45", "2019-03-04 11:00", False)], window_minutes=30)
    assert len(t) == 48
    assert at(t, 10)["occupancy_rate"] == pytest.approx(100)
    assert t.loc[("Banks", START + pd.Timedelta(minutes=630)), "occupancy_rate"] == pytest.approx(50)


def test_chunking_gives_same_result():
    rows = [(b, f"2019-03-04 {h:02d}:10", f"2019-03-04 {h + 1:02d}:40", b % 2 == 0)
            for b in range(1, 6) for h in range(0, 22, 3)]
    df = periods(rows)
    a = compute_occupancy(df, START, END, chunk_rows=3)
    b = compute_occupancy(df, START, END, chunk_rows=10_000)
    pd.testing.assert_frame_equal(a, b)


def test_output_columns_match_interface():
    t = compute_occupancy(periods([(1, "2019-03-04 10:00", "2019-03-04 11:00", True)]), START, END)
    assert list(t.columns) == COLUMNS == [
        "AreaName", "window_start", "occupied_minutes", "monitored_bay_minutes",
        "occupancy_rate", "bays_observed", "bays_in_area", "coverage"]
