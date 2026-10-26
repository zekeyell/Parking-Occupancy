"""Tests for T5 EDA (src/eda.py), synthetic data only."""
import numpy as np
import pandas as pd
import pytest

from src import eda
from tests.synthetic import occupancy_grid


def tiny():
    """Two zones, one Monday and one Saturday; known rates."""
    ws = list(pd.date_range("2019-03-04", periods=24, freq="h")) + list(pd.date_range("2019-03-09", periods=24, freq="h"))
    rows = []
    for area, bays, rate_wd, rate_we in (("Banks", 10, 40.0, 70.0), ("Tiny", 1, 100.0, 0.0)):
        for w in ws:
            r = rate_wd if w.dayofweek < 5 else rate_we
            rows.append({"AreaName": area, "window_start": w, "occupancy_rate": r,
                         "bays_in_area": bays, "coverage": 1.0 if area == "Banks" else 0.2})
    return pd.DataFrame(rows)


def test_hour_weekday_table_shape_and_values():
    t = eda.hour_weekday_table(eda.modelled(tiny(), ["Tiny"]))
    assert t.shape == (24, 7) and list(t.columns) == eda.DAYS
    assert (t["Mon"] == 40).all() and (t["Sat"] == 70).all()
    assert t["Tue"].isna().all()  # no Tuesday in the data


def test_excluded_zones_do_not_enter_pattern_figures():
    occ = tiny()
    with_tiny = eda.hourly_by_day_type(occ)
    without = eda.hourly_by_day_type(eda.modelled(occ, ["Tiny"]))
    assert (without["Weekday"] == 40).all() and (without["Saturday"] == 70).all()
    assert without["Sunday"].isna().all()
    assert (with_tiny["Weekday"] == 70).all()  # (40 + 100) / 2


def test_nan_rates_are_ignored():
    occ = tiny()
    occ.loc[(occ["AreaName"] == "Banks") & (occ["window_start"].dt.hour == 3), "occupancy_rate"] = np.nan
    t = eda.hourly_by_day_type(eda.modelled(occ, ["Tiny"]))
    assert t.loc[3].isna().all() and t.loc[4, "Weekday"] == 40


def test_zone_table_sorted_and_marks_excluded():
    z = eda.zone_table(tiny(), ["Tiny"])
    assert list(z.index) == ["Banks", "Tiny"]  # 55 vs 50
    assert z.loc["Banks", "mean_rate"] == pytest.approx(55)
    assert bool(z.loc["Tiny", "excluded"]) and not bool(z.loc["Banks", "excluded"])
    assert z.loc["Tiny", "median_coverage"] == pytest.approx(0.2)


def test_coverage_by_day_orders_zones_by_bays():
    c = eda.coverage_by_day(tiny())
    assert list(c.index) == ["Tiny", "Banks"] and c.shape[1] == 2
    assert c.loc["Tiny"].tolist() == pytest.approx([0.2, 0.2])


def test_run_writes_four_figures_and_summary(tmp_path):
    occ = occupancy_grid(days=14, areas=("Banks", "Mint", "Kensington"))
    src = tmp_path / "occ.parquet"
    occ.to_parquet(src)
    cfg = {"features": {"input": str(src), "exclude_areas": ["Kensington"]}}
    paths = eda.run(cfg, out_dir=tmp_path / "fig", report=tmp_path / "eda.md")
    assert len(paths) == 4 and all(p.exists() and p.stat().st_size > 10_000 for p in paths)
    text = (tmp_path / "eda.md").read_text(encoding="utf-8")
    assert "Excluded Kensington" in text and "2 modelled zones" in text
