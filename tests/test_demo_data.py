"""Tests for T12 demo packaging (src/demo_data.py), synthetic data only."""
import joblib
import pandas as pd

from src import demo_data, train
from src.features import build_features
from tests.synthetic import cfg, occupancy_grid

TINY = {"random_forest": {"n_estimators": [5]}, "gradient_boosting": {"n_estimators": [5]},
        "linear_regression": {"one_hot": [True]}}


def test_demo_rows_are_test_period_only():
    c = cfg()
    rows = demo_data.demo_rows(build_features(occupancy_grid(), c["features"]), c)
    assert rows["window_start"].min() == pd.Timestamp(c["split"]["val_end"])
    assert rows.equals(rows.sort_values(["AreaName", "window_start"]).reset_index(drop=True))


def test_run_copies_small_models_and_skips_large(tmp_path):
    c = cfg()
    feat = tmp_path / "features.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat)
    c["features"]["output"] = str(feat)
    c["train"] = {"grids": TINY}
    train.run(c, model_dir=tmp_path / "models", report=tmp_path / "t.md")
    out = demo_data.run(c, model_dir=tmp_path / "models", app_dir=tmp_path / "app")
    assert {p.name for p in out["models"]} == {f"{n}.joblib" for n in train.MODELS}
    assert "model" in joblib.load(out["models"][0])
    assert demo_data.copy_models(tmp_path / "models", tmp_path / "none", max_mb=0) == []
    assert len(pd.read_parquet(out["data"])) > 0
