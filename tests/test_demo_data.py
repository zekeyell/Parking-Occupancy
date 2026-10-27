"""Tests for T12 demo packaging (src/demo_data.py) and the app (app/app.py), synthetic data only."""
import joblib
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src import demo_data, train
from src.features import build_features
from tests.synthetic import cfg, occupancy_grid

TINY = {"random_forest": {"n_estimators": [5]}, "gradient_boosting": {"n_estimators": [5]},
        "linear_regression": {"one_hot": [True]}}


@pytest.fixture(scope="module")
def models(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("demo")
    c = cfg()
    feat = tmp / "features.parquet"
    build_features(occupancy_grid(), c["features"]).to_parquet(feat)
    c["features"]["output"] = str(feat)
    c["train"] = {"grids": TINY}
    train.run(c, model_dir=tmp / "models", report=tmp / "t.md")
    return c, tmp


def test_demo_rows_are_test_period_only():
    c = cfg()
    rows = demo_data.demo_rows(build_features(occupancy_grid(), c["features"]), c)
    assert rows["window_start"].min() == pd.Timestamp(c["split"]["val_end"])
    assert rows.equals(rows.sort_values(["AreaName", "window_start"]).reset_index(drop=True))


def test_pinned_requirements_match_main_file():
    req = demo_data.pinned_requirements().splitlines()
    assert {ln.split("==")[0] for ln in req} == set(demo_data.DEMO_PACKAGES)
    assert all("==" in ln for ln in req)


def test_demo_repo_package_has_no_random_forest(models):
    c, tmp = models
    out = demo_data.run(c, model_dir=tmp / "models", out=tmp / "demo-repo")
    assert {p.name for p in out["models"]} == {f"{n}.joblib" for n in demo_data.DEMO_MODELS}
    assert "model" in joblib.load(out["models"][0])
    for f in ("app.py", "requirements.txt", "README.md", "data/demo.parquet"):
        assert (tmp / "demo-repo" / f).exists()


def test_app_renders_and_predicts(models):
    c, tmp = models
    demo_data.run(c, model_dir=tmp / "models", out=tmp / "demo-repo")
    at = AppTest.from_file(str(tmp / "demo-repo" / "app.py"), default_timeout=60).run()
    assert not at.exception
    page = " ".join(m.value for m in at.markdown)
    assert "Actual occupancy" in page and "Gradient Boosting (best)" in page and "more accurate" in page
    at.selectbox[0].select(at.selectbox[0].options[-1]).run()  # one zone instead of the city average
    at.slider[0].set_value(3).run()
    at.radio[0].set_value("Next day (24 h ahead)").run()
    assert not at.exception
