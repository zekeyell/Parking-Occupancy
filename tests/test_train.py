"""Tests for FR-8 training (src/train.py), synthetic data only."""
import joblib
import pandas as pd
import pytest

from src import train
from src.baselines import rmse
from src.features import TARGET, build_features
from src.split import time_split
from tests.synthetic import cfg, occupancy_grid

TINY = {"random_forest": {"n_estimators": [20], "min_samples_leaf": [1, 5]},
        "gradient_boosting": {"n_estimators": [30], "max_depth": [2, 3]}}


def test_candidates_cover_the_grid():
    c = train.candidates({"a": [1, 2], "b": ["x", "y", "z"]})
    assert len(c) == 6 and {"a": 2, "b": "z"} in c


def test_tune_picks_lowest_validation_rmse_and_never_sees_test():
    c = cfg()
    sp = time_split(build_features(occupancy_grid(), c["features"]), c)
    sp.test.loc[:, TARGET] = float("nan")  # if tuning touched test, scores would be NaN
    feats = train.feature_columns(c["features"])
    model, res = train.tune("random_forest", TINY["random_forest"], sp, feats, seed=42)
    assert len(res) == 2 and res["val_rmse"].is_monotonic_increasing
    assert rmse(sp.val[TARGET], model.predict(sp.val[feats])) == pytest.approx(res.loc[0, "val_rmse"])


def test_seed_makes_training_reproducible():
    c = cfg()
    sp = time_split(build_features(occupancy_grid(), c["features"]), c)
    feats = train.feature_columns(c["features"])
    a = train.make_model("gradient_boosting", {"n_estimators": 20, "subsample": 0.8}, 42).fit(sp.train[feats], sp.train[TARGET])
    b = train.make_model("gradient_boosting", {"n_estimators": 20, "subsample": 0.8}, 42).fit(sp.train[feats], sp.train[TARGET])
    assert (a.predict(sp.val[feats]) == b.predict(sp.val[feats])).all()


def test_models_beat_training_mean_on_synthetic_pattern(tmp_path):
    c = cfg()
    feat_path = tmp_path / "features.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat_path)
    c["features"]["output"] = str(feat_path)
    c["train"] = {"grids": TINY}
    saved = train.run(c, model_dir=tmp_path / "models", report=tmp_path / "train.md")
    sp = time_split(pd.read_parquet(feat_path), c)
    mean_rmse = rmse(sp.val[TARGET], [sp.train[TARGET].mean()] * len(sp.val))
    for name, path in saved.items():
        bundle = joblib.load(path)
        assert bundle["features"] == train.feature_columns(c["features"])
        assert bundle["val_rmse"] < mean_rmse / 2
    md = (tmp_path / "train.md").read_text(encoding="utf-8")
    assert "## random_forest" in md and "## gradient_boosting" in md


def test_next_day_horizon_rebuilds_features_without_short_lags(tmp_path):
    c = cfg()
    occ_path = tmp_path / "occ.parquet"
    occupancy_grid().to_parquet(occ_path)
    c["features"]["input"] = str(occ_path)
    c["train"] = {"grids": TINY}
    c24 = train.with_horizon(c, 24)
    assert c["features"]["horizon_hours"] == 1  # original config untouched
    saved = train.run(c24, model_dir=tmp_path / "m", report=tmp_path / "t24.md", suffix="_h24", rebuild=True)
    assert saved["random_forest"].name == "random_forest_h24.joblib"
    feats = joblib.load(saved["gradient_boosting"])["features"]
    assert "occ_lag_1h" not in feats and {"occ_lag_24h", "occ_lag_168h"} <= set(feats)


def test_linear_regression_one_hot_uses_dummy_variables():
    feats = ["hour", "day_of_week", "is_weekend", "zone_id", "occ_lag_1h"]
    plain = train.make_model("linear_regression", {"one_hot": False}, 42, feats)
    dummies = train.make_model("linear_regression", {"one_hot": True}, 42, feats)
    assert type(plain).__name__ == "LinearRegression"
    assert dummies.steps[0][1].transformers[0][2] == ["hour", "day_of_week", "zone_id"]


def test_one_hot_beats_plain_linear_on_a_daily_peak():
    # The synthetic rate peaks at 13:00; a straight line in "hour" cannot follow that, dummies can.
    c = cfg()
    sp = time_split(build_features(occupancy_grid(), c["features"]), c)
    feats = train.feature_columns(c["features"])
    _, res = train.tune("linear_regression", {"one_hot": [False, True]}, sp, feats, seed=42)
    assert res.loc[0, "params"] == {"one_hot": True}
    assert res.loc[0, "val_rmse"] < res.loc[1, "val_rmse"]


def test_saved_models_are_compressed(tmp_path):
    c = cfg()
    feat_path = tmp_path / "features.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat_path)
    c["features"]["output"] = str(feat_path)
    c["train"] = {"grids": TINY}
    saved = train.run(c, model_dir=tmp_path / "m", report=tmp_path / "t.md")
    assert set(saved) == {"random_forest", "gradient_boosting", "linear_regression"}
    raw = tmp_path / "raw.joblib"
    joblib.dump(joblib.load(saved["random_forest"]), raw)  # same bundle, uncompressed
    assert saved["random_forest"].stat().st_size < raw.stat().st_size / 2
