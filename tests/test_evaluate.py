"""Tests for T9 evaluation (src/evaluate.py), synthetic data only."""
import numpy as np
import pandas as pd
import pytest

from src import evaluate, train
from src.features import TARGET, build_features
from tests.synthetic import cfg, occupancy_grid

TINY = {"random_forest": {"n_estimators": [20]}, "gradient_boosting": {"n_estimators": [30], "max_depth": [2]}}


@pytest.fixture(scope="module")
def trained(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("eval")
    c = cfg()
    feat = tmp / "features.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat)
    c["features"]["output"] = str(feat)
    c["train"] = {"grids": TINY}
    train.run(c, model_dir=tmp / "models", report=tmp / "train.md")
    return c, tmp


def test_r2():
    assert evaluate.r2([1, 2, 3], [1, 2, 3]) == 1.0
    assert evaluate.r2([1, 2, 3], [2, 2, 2]) == pytest.approx(0.0)


def test_breakdown_matches_overall_for_one_group():
    p = pd.DataFrame({TARGET: [10.0, 20.0, 30.0], "last_week": [12.0, 18.0, 33.0], "hour": [5, 5, 5]})
    by = evaluate.breakdown(p, "hour")
    assert by.loc[5, "last_week"] == pytest.approx(evaluate.metrics(p).loc[0, "rmse"])


def test_run_writes_report_figures_predictions(trained):
    c, tmp = trained
    res = evaluate.run(c, model_dir=tmp / "models", out_dir=tmp / "fig", report=tmp / "eval.md",
                       predictions=tmp / "pred.parquet", repeats=2)
    assert {"random_forest", "gradient_boosting", "last_week", "training_mean"} <= set(res["method"])
    assert res["rmse"].is_monotonic_increasing
    pred = pd.read_parquet(tmp / "pred.parquet")
    assert pred["window_start"].min() >= pd.Timestamp(c["split"]["val_end"])  # test rows only
    assert pred[["random_forest", "gradient_boosting"]].stack().between(0, 100).all()
    assert len(list((tmp / "fig").glob("fig_eval_*.png"))) == 6
    md = (tmp / "eval.md").read_text(encoding="utf-8")
    assert "Reload check" in md and "| True |" in md and "False" not in md


def test_models_beat_training_mean_on_test(trained):
    c, tmp = trained
    sp = evaluate.time_split(evaluate.load_features(c), c)
    res = evaluate.metrics(evaluate.predict_all(sp, sp.test, evaluate.load_bundles(tmp / "models"))).set_index("method")
    assert res.loc["gradient_boosting", "rmse"] < res.loc["training_mean", "rmse"] / 2
    assert np.isfinite(res["r2"]).all()


def test_missing_models_raise(tmp_path):
    c, _ = cfg(), None
    feat = tmp_path / "f.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat)
    c["features"]["output"] = str(feat)
    with pytest.raises(FileNotFoundError):
        evaluate.run(c, model_dir=tmp_path / "none")
