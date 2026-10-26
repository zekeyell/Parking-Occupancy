"""FR-6: time-based train / validation / test split (T7).

No shuffling: train < split.train_end <= validation < split.val_end <= test.
Only rows with a known target and all model features are used for modeling, so
models and baselines are scored on exactly the same rows.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.features import TARGET, feature_columns


@dataclass
class Split:
    train: pd.DataFrame
    val: pd.DataFrame
    test: pd.DataFrame
    train_end: pd.Timestamp
    val_end: pd.Timestamp
    dropped: int  # rows removed because the target or a feature was missing

    def log(self) -> str:
        def rng(d: pd.DataFrame) -> str:
            if d.empty:
                return "empty"
            return f"{d['window_start'].min()} to {d['window_start'].max()} ({len(d):,} rows)"

        return "\n".join([
            f"Split dates: train_end={self.train_end.date()}, val_end={self.val_end.date()}",
            f"- train: {rng(self.train)}",
            f"- validation: {rng(self.val)}",
            f"- test: {rng(self.test)}",
            f"- rows dropped (missing target or feature): {self.dropped:,}",
        ])


def modeling_rows(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Rows with a known target and all features present."""
    return df.dropna(subset=[TARGET, *features])


def time_split(df: pd.DataFrame, cfg: dict) -> Split:
    """Split a feature table by window_start using the dates in config ``split``."""
    s = cfg["split"]
    train_end, val_end = pd.Timestamp(s["train_end"]), pd.Timestamp(s["val_end"])
    if not train_end < val_end:
        raise ValueError("split.train_end must be earlier than split.val_end")
    feats = feature_columns(cfg.get("features", {}))
    usable = modeling_rows(df, feats)
    ws = usable["window_start"]
    sp = Split(
        train=usable[ws < train_end],
        val=usable[(ws >= train_end) & (ws < val_end)],
        test=usable[ws >= val_end],
        train_end=train_end,
        val_end=val_end,
        dropped=len(df) - len(usable),
    )
    check_order(sp)
    return sp


def check_order(sp: Split) -> None:
    """FR-6 acceptance: no validation/test row precedes any training row, etc."""
    parts = [("train", sp.train), ("validation", sp.val), ("test", sp.test)]
    for (n1, a), (n2, b) in zip(parts, parts[1:]):
        if not a.empty and not b.empty and a["window_start"].max() >= b["window_start"].min():
            raise AssertionError(f"{n2} rows overlap or precede {n1} rows")
    if sp.train.empty:
        raise ValueError("Training set is empty; check split dates and scope")
