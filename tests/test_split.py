"""Tests for the FR-6 time-based split (src/split.py)."""
import numpy as np
import pandas as pd
import pytest

from src.features import build_features
from src.split import time_split
from tests.synthetic import cfg, occupancy_grid


def split(c=None, occ=None):
    c = c or cfg()
    return time_split(build_features(occ if occ is not None else occupancy_grid(), c["features"]), c)


def test_split_boundaries_and_order():
    sp = split()
    assert sp.train.window_start.max() < pd.Timestamp("2019-03-15")
    assert sp.val.window_start.min() >= pd.Timestamp("2019-03-15")
    assert sp.val.window_start.max() < pd.Timestamp("2019-03-18")
    assert sp.test.window_start.min() >= pd.Timestamp("2019-03-18")
    # FR-6 acceptance: no test row precedes any training row.
    assert sp.test.window_start.min() > sp.train.window_start.max()


def test_no_row_in_two_sets_and_sets_are_time_ordered_not_shuffled():
    sp = split()
    keys = [set(zip(d.AreaName, d.window_start)) for d in (sp.train, sp.val, sp.test)]
    assert not (keys[0] & keys[1] or keys[0] & keys[2] or keys[1] & keys[2])
    for d in (sp.train, sp.val, sp.test):
        assert d.groupby("AreaName").window_start.apply(lambda s: s.is_monotonic_increasing).all()


def test_rows_without_target_or_lag_are_excluded_and_counted():
    occ = occupancy_grid()
    occ.loc[occ.index[400], "occupancy_rate"] = np.nan
    sp = split(occ=occ)
    used = len(sp.train) + len(sp.val) + len(sp.test)
    assert used + sp.dropped == len(occ)
    # The first week has no same-hour-last-week value, so it cannot be used.
    assert sp.train.window_start.min() >= pd.Timestamp("2019-03-08")
    for d in (sp.train, sp.val, sp.test):
        assert d["occupancy_rate"].notna().all() and d["occ_lag_168h"].notna().all()


def test_split_dates_must_be_ordered_and_train_nonempty():
    with pytest.raises(ValueError):
        split(cfg(train_end="2019-03-18", val_end="2019-03-15"))
    with pytest.raises(ValueError, match="empty"):
        split(cfg(train_end="2019-03-02", val_end="2019-03-18"))


def test_log_mentions_dates_and_sizes():
    text = split().log()
    assert "train_end=2019-03-15" in text and "val_end=2019-03-18" in text and "rows" in text
