"""FR-7: baselines (T7) and the RMSE / MAE metrics used throughout.

(a) training mean: predict the mean training occupancy for every row.
(b) same hour last week: predict the zone's occupancy 168 hours earlier.
Extra (not in the PRD): training mean per zone and hour of day, which shows how
much is gained just by knowing the zone and the time of day.

Run: ``python -m src.baselines`` (reads the FR-5 feature table, prints the split
log and writes reports/baselines.md).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.features import TARGET, lag_name
from src.load import load_config
from src.split import Split, time_split

LAST_WEEK = lag_name(168)


def rmse(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def mae(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    return float(np.mean(np.abs(y_true - y_pred)))


def predict_training_mean(train: pd.DataFrame, rows: pd.DataFrame) -> np.ndarray:
    return np.full(len(rows), train[TARGET].mean())


def predict_zone_hour_mean(train: pd.DataFrame, rows: pd.DataFrame) -> np.ndarray:
    """Mean training occupancy of the same zone and hour of day (falls back to the
    overall training mean for a zone-hour that never occurs in training)."""
    means = train.groupby(["AreaName", "hour"])[TARGET].mean()
    keys = pd.MultiIndex.from_arrays([rows["AreaName"], rows["hour"]])
    return means.reindex(keys).fillna(train[TARGET].mean()).to_numpy(float)


def predict_last_week(rows: pd.DataFrame) -> np.ndarray:
    if LAST_WEEK not in rows:
        raise KeyError(f"{LAST_WEEK} missing; build features with src.features first")
    return rows[LAST_WEEK].to_numpy(float)


def evaluate_baselines(sp: Split) -> pd.DataFrame:
    """RMSE and MAE of both baselines on validation and test.

    Rows where last week's value is missing cannot be scored by baseline (b); they
    are counted in ``n`` so the comparison with the models stays transparent.
    """
    out = []
    for part, rows in (("validation", sp.val), ("test", sp.test)):
        if rows.empty:
            continue
        y = rows[TARGET]
        out.append({"baseline": "training mean", "set": part, "n": len(rows),
                    "rmse": rmse(y, predict_training_mean(sp.train, rows)),
                    "mae": mae(y, predict_training_mean(sp.train, rows))})
        zh = predict_zone_hour_mean(sp.train, rows)
        out.append({"baseline": "training mean per zone and hour", "set": part, "n": len(rows),
                    "rmse": rmse(y, zh), "mae": mae(y, zh)})
        known = rows[LAST_WEEK].notna()
        lw = rows[known]
        out.append({"baseline": "same hour last week", "set": part, "n": int(known.sum()),
                    "rmse": rmse(lw[TARGET], predict_last_week(lw)) if len(lw) else float("nan"),
                    "mae": mae(lw[TARGET], predict_last_week(lw)) if len(lw) else float("nan")})
    return pd.DataFrame(out)


def report_markdown(sp: Split, res: pd.DataFrame) -> str:
    lines = ["# FR-7 baselines", "", "```", sp.log(), "```", "",
             "Errors in occupancy percentage points.", "",
             "| Baseline | Set | Rows | RMSE | MAE |", "|---|---|---:|---:|---:|"]
    lines += [f"| {r.baseline} | {r.set} | {r.n:,} | {r.rmse:.2f} | {r.mae:.2f} |" for r in res.itertuples()]
    return "\n".join(lines) + "\n"


def run(cfg: dict) -> pd.DataFrame:
    df = pd.read_parquet(cfg.get("features", {}).get("output", "data/processed/features.parquet"))
    sp = time_split(df, cfg)
    print(sp.log())
    res = evaluate_baselines(sp)
    out = Path("reports/baselines.md")
    out.write_text(report_markdown(sp, res), encoding="utf-8")
    print(res.to_string(index=False))
    print(f"Saved {out}")
    return res


if __name__ == "__main__":
    run(load_config())
