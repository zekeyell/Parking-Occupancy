"""Tests for FR-7 baselines and metrics (src/baselines.py)."""
import numpy as np
import pandas as pd
import pytest

from src.baselines import (
    evaluate_baselines, mae, predict_last_week, predict_training_mean, predict_zone_hour_mean, report_markdown, rmse,
)
from src.features import build_features
from src.split import time_split
from tests.synthetic import cfg, occupancy_grid


def test_metrics_known_values():
    assert rmse([0, 0], [3, 4]) == pytest.approx(np.sqrt(12.5))
    assert mae([0, 0], [3, -4]) == pytest.approx(3.5)
    assert rmse([1, 2], [1, 2]) == 0 and mae([1, 2], [1, 2]) == 0


def test_training_mean_uses_train_only():
    train = pd.DataFrame({"occupancy_rate": [10.0, 30.0]})
    test = pd.DataFrame({"occupancy_rate": [90.0, 90.0, 90.0]})
    assert predict_training_mean(train, test).tolist() == [20.0, 20.0, 20.0]


def test_last_week_is_exact_on_a_purely_weekly_pattern():
    occ = occupancy_grid()
    # Make the series repeat every week exactly: the last-week baseline must be perfect.
    occ["occupancy_rate"] = (occ.window_start.dt.dayofweek * 24 + occ.window_start.dt.hour) % 100.0
    c = cfg()
    sp = time_split(build_features(occ, c["features"]), c)
    res = evaluate_baselines(sp).set_index(["baseline", "set"])
    assert res.loc[("same hour last week", "test"), "rmse"] == pytest.approx(0)
    assert res.loc[("training mean", "test"), "rmse"] > 0


def test_last_week_matches_value_168h_earlier():
    c = cfg()
    df = build_features(occupancy_grid(), c["features"])
    rows = df[df.window_start == pd.Timestamp("2019-03-19 08:00")]
    prev = df[df.window_start == pd.Timestamp("2019-03-12 08:00")].set_index("AreaName").occupancy_rate
    assert np.allclose(predict_last_week(rows), prev.loc[rows.AreaName].to_numpy())


def test_report_has_both_baselines_for_val_and_test():
    c = cfg()
    sp = time_split(build_features(occupancy_grid(), c["features"]), c)
    res = evaluate_baselines(sp)
    assert set(zip(res.baseline, res.set)) == {
        ("training mean", "validation"), ("training mean", "test"),
        ("training mean per zone and hour", "validation"), ("training mean per zone and hour", "test"),
        ("same hour last week", "validation"), ("same hour last week", "test"),
    }
    md = report_markdown(sp, res)
    assert "same hour last week" in md and "Split dates" in md


def test_zone_hour_mean_uses_training_rows_of_same_zone_and_hour():
    train = pd.DataFrame({"AreaName": ["A", "A", "A", "B"], "hour": [8, 8, 9, 8],
                          "occupancy_rate": [10.0, 30.0, 50.0, 70.0]})
    rows = pd.DataFrame({"AreaName": ["A", "A", "B", "B"], "hour": [8, 9, 8, 9]})
    # B at 9 never occurs in training -> overall training mean (40).
    assert predict_zone_hour_mean(train, rows).tolist() == [20.0, 50.0, 70.0, 40.0]
