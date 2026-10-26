"""Tests for FR-5 features (src/features.py) on synthetic occupancy data."""
import numpy as np
import pandas as pd
import pytest

from src.features import allowed_lags, build_features, data_dictionary, feature_columns
from tests.synthetic import cfg, occupancy_grid


def test_calendar_features():
    df = build_features(occupancy_grid(), cfg()["features"])
    row = df[(df.AreaName == "Banks") & (df.window_start == pd.Timestamp("2019-03-11 14:00"))].iloc[0]
    assert (row.hour, row.day_of_week, row.is_weekend, row.month) == (14, 0, 0, 3)  # Monday
    assert row.is_holiday == 1                                                     # Labour Day 2019
    sat = df[df.window_start == pd.Timestamp("2019-03-02 09:00")].iloc[0]
    assert sat.is_weekend == 1 and sat.is_holiday == 0


def test_lags_are_past_values_of_the_same_zone():
    occ = occupancy_grid()
    df = build_features(occ, cfg()["features"])
    t = pd.Timestamp("2019-03-12 10:00")
    for area in ("Banks", "Mint"):
        z = df[df.AreaName == area].set_index("window_start")
        assert z.loc[t, "occ_lag_1h"] == z.loc[t - pd.Timedelta(hours=1), "occupancy_rate"]
        assert z.loc[t, "occ_lag_24h"] == z.loc[t - pd.Timedelta(days=1), "occupancy_rate"]
        assert z.loc[t, "occ_lag_168h"] == z.loc[t - pd.Timedelta(days=7), "occupancy_rate"]
    first = df[df.AreaName == "Banks"].iloc[0]
    assert np.isnan(first.occ_lag_1h)  # nothing before the first window, never filled from another zone


def test_no_lag_uses_the_current_or_a_future_window():
    df = build_features(occupancy_grid(), cfg()["features"])
    z = df[df.AreaName == "Banks"].reset_index(drop=True)
    # Changing the target at row k must not change any lag at rows <= k.
    occ = occupancy_grid()
    k = 200
    idx = occ.index[occ.AreaName == "Banks"][k]
    occ.loc[idx, "occupancy_rate"] = 999.0
    z2 = build_features(occ, cfg()["features"]).query("AreaName == 'Banks'").reset_index(drop=True)
    lag_cols = [c for c in z.columns if c.startswith("occ_lag_")]
    pd.testing.assert_frame_equal(z.loc[:k, lag_cols], z2.loc[:k, lag_cols])


def test_calendar_selection_controls_model_inputs_not_columns():
    c = cfg()["features"] | {"calendar": ["hour", "day_of_week", "is_weekend", "is_holiday"]}
    assert "month" not in feature_columns(c) and "hour" in feature_columns(c)
    assert "month" in build_features(occupancy_grid(), c)  # still built, for EDA
    assert "month" in feature_columns(cfg()["features"])   # default: all calendar columns
    with pytest.raises(ValueError, match="unknown"):
        feature_columns(cfg()["features"] | {"calendar": ["season"]})


def test_horizon_removes_shorter_lags():
    assert allowed_lags([1, 24, 168], 1) == [1, 24, 168]
    assert allowed_lags([1, 24, 168], 24) == [24, 168]
    assert "occ_lag_1h" not in feature_columns(cfg(horizon=24)["features"])
    df = build_features(occupancy_grid(), cfg(horizon=24)["features"])
    assert "occ_lag_1h" not in df and "occ_lag_168h" in df
    with pytest.raises(ValueError):
        allowed_lags([1], 0)


def test_last_week_kept_for_baseline_even_if_not_a_feature():
    c = cfg()["features"] | {"lags_hours": [1]}
    df = build_features(occupancy_grid(), c)
    assert "occ_lag_168h" in df and "occ_lag_168h" not in feature_columns(c)


def test_zone_codes_are_stable_and_include_all():
    occ = occupancy_grid()
    a = build_features(occ, cfg()["features"])
    b = build_features(occ.sample(frac=1, random_state=1), cfg()["features"])
    assert dict(zip(a.AreaName, a.zone_id)) == dict(zip(b.AreaName, b.zone_id)) == {"All": 0, "Banks": 1, "Mint": 2}


def test_30_minute_windows_shift_by_two_steps_per_hour():
    occ = occupancy_grid(window_minutes=30, days=9)
    df = build_features(occ, cfg()["features"], window_minutes=30)
    z = df[df.AreaName == "Banks"].set_index("window_start")
    t = pd.Timestamp("2019-03-08 10:30")
    assert z.loc[t, "occ_lag_1h"] == z.loc[t - pd.Timedelta(hours=1), "occupancy_rate"]


def test_missing_target_propagates_as_missing_lag():
    occ = occupancy_grid()
    t = pd.Timestamp("2019-03-10 03:00")
    occ.loc[(occ.AreaName == "Banks") & (occ.window_start == t), "occupancy_rate"] = np.nan  # low coverage
    z = build_features(occ, cfg()["features"]).query("AreaName == 'Banks'").set_index("window_start")
    assert np.isnan(z.loc[t + pd.Timedelta(hours=1), "occ_lag_1h"])


def test_rejects_incomplete_grid():
    occ = occupancy_grid()
    with pytest.raises(ValueError, match="grid"):
        build_features(occ.drop(index=5), cfg()["features"])
    with pytest.raises(ValueError, match="Duplicate"):
        build_features(pd.concat([occ, occ.head(1)]), cfg()["features"])


def test_data_dictionary_lists_every_column():
    df = build_features(occupancy_grid(), cfg()["features"])
    md = data_dictionary(df, cfg()["features"])
    for c in df.columns:
        assert f"| `{c}` |" in md
    assert "| 0 | All |" in md


def test_exclude_areas_removes_zones_before_coding():
    c = cfg()["features"] | {"exclude_areas": ["Mint"]}
    df = build_features(occupancy_grid(), c)
    assert set(df.AreaName) == {"All", "Banks"}
    assert dict(zip(df.AreaName, df.zone_id)) == {"All": 0, "Banks": 1}
    assert "Zones excluded from modelling (config `features.exclude_areas`): Mint" in data_dictionary(df, c)
    with pytest.raises(ValueError, match="not found"):
        build_features(occupancy_grid(), cfg()["features"] | {"exclude_areas": ["Atlantis"]})
