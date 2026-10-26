"""FR-4: occupancy rate per zone (AreaName) and time window.

Reads the cleaned status periods (``data/processed/clean.parquet``, from
``python -m src.clean clean``), clips them to the scope, splits every period
across the windows it touches, and aggregates per (AreaName, window_start):

- ``monitored_bay_minutes``: minutes covered by any period (occupied or vacant);
- ``occupied_minutes``: minutes covered by periods with VehiclePresent = true;
- ``bays_observed``: distinct bays with any coverage in the window;
- ``bays_in_area``: distinct bays of the zone seen anywhere in the scope;
- ``coverage = monitored_bay_minutes / (bays_in_area * window_minutes)``;
- ``occupancy_rate = 100 * occupied / monitored`` (0-100), NaN when
  ``coverage < occupancy.min_coverage`` or nothing was monitored.

Gaps between a bay's periods count as not monitored (they lower coverage, not
the rate). The output is a complete grid: one row for every zone and window in
the scope, so lag features can index it regularly. Contract: TASKS.md.

Run: ``python -m src.occupancy``
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.load import load_config

COLUMNS = ["AreaName", "window_start", "occupied_minutes", "monitored_bay_minutes",
           "occupancy_rate", "bays_observed", "bays_in_area", "coverage"]
NEEDED = ["AreaName", "BayId", "ArrivalTime", "DepartureTime", "VehiclePresent"]


def split_into_windows(df: pd.DataFrame, start: pd.Timestamp, end_exclusive: pd.Timestamp,
                       window_minutes: int) -> pd.DataFrame:
    """Clip periods to [start, end_exclusive) and split them at window boundaries.

    Returns one row per (period, window) piece with columns AreaName, BayId,
    window (integer index from ``start``), minutes, occupied_minutes.
    """
    total = (end_exclusive - start).total_seconds() / 60
    a = ((df["ArrivalTime"] - start).dt.total_seconds() / 60).to_numpy(dtype="float64")
    d = ((df["DepartureTime"] - start).dt.total_seconds() / 60).to_numpy(dtype="float64")
    a, d = np.clip(a, 0, total), np.clip(d, 0, total)
    keep = d > a                                    # drops periods entirely outside the scope
    a, d = a[keep], d[keep]
    vp = df["VehiclePresent"].fillna(False).to_numpy(dtype=bool)[keep]
    area = df["AreaName"].to_numpy()[keep]
    bay = df["BayId"].to_numpy(dtype="int64")[keep]

    w = float(window_minutes)
    first = np.floor(a / w).astype("int64")
    last = np.ceil(d / w).astype("int64") - 1      # a period ending exactly on a boundary stops before it
    n = last - first + 1
    idx = np.repeat(np.arange(len(a)), n)
    offset = np.arange(len(idx)) - np.repeat(np.cumsum(n) - n, n)
    win = first[idx] + offset
    minutes = np.minimum(d[idx], (win + 1) * w) - np.maximum(a[idx], win * w)
    return pd.DataFrame({
        "AreaName": area[idx], "BayId": bay[idx], "window": win,
        "minutes": minutes, "occupied_minutes": np.where(vp[idx], minutes, 0.0),
    })


def compute_occupancy(df: pd.DataFrame, start: pd.Timestamp, end_exclusive: pd.Timestamp,
                      window_minutes: int = 60, min_coverage: float = 0.5,
                      chunk_rows: int = 2_000_000) -> pd.DataFrame:
    """Occupancy table (complete grid) from cleaned, non-overlapping status periods."""
    parts = []
    for lo in range(0, len(df), chunk_rows):        # chunked so it also runs on 6 GB RAM
        pieces = split_into_windows(df.iloc[lo:lo + chunk_rows], start, end_exclusive, window_minutes)
        parts.append(pieces.groupby(["AreaName", "window", "BayId"], sort=False)
                     [["minutes", "occupied_minutes"]].sum())
        del pieces
    per_bay = pd.concat(parts).groupby(level=[0, 1, 2]).sum().reset_index()
    del parts

    bays_in_area = per_bay.groupby("AreaName")["BayId"].nunique()
    agg = per_bay.groupby(["AreaName", "window"]).agg(
        monitored_bay_minutes=("minutes", "sum"),
        occupied_minutes=("occupied_minutes", "sum"),
        bays_observed=("BayId", "nunique"),
    )

    n_windows = int(np.ceil((end_exclusive - start).total_seconds() / 60 / window_minutes))
    grid = pd.MultiIndex.from_product([sorted(bays_in_area.index), range(n_windows)],
                                      names=["AreaName", "window"])
    out = agg.reindex(grid).reset_index()
    out[["monitored_bay_minutes", "occupied_minutes"]] = (
        out[["monitored_bay_minutes", "occupied_minutes"]].fillna(0.0))
    out["bays_observed"] = out["bays_observed"].fillna(0).astype("int32")
    out["bays_in_area"] = out["AreaName"].map(bays_in_area).astype("int32")
    out["window_start"] = start + pd.to_timedelta(out["window"] * window_minutes, unit="min")
    # Window length can be shorter than window_minutes only for a final partial window.
    win_len = np.minimum(window_minutes,
                         (end_exclusive - out["window_start"]).dt.total_seconds() / 60)
    out["coverage"] = out["monitored_bay_minutes"] / (out["bays_in_area"] * win_len)
    mon = out["monitored_bay_minutes"]
    rate = 100 * out["occupied_minutes"] / mon.where(mon > 0)
    out["occupancy_rate"] = rate.where(out["coverage"] >= min_coverage)
    return out[COLUMNS]


def summary_markdown(occ: pd.DataFrame, cfg: dict) -> str:
    oc = cfg["occupancy"]
    hour = occ["window_start"].dt.hour
    valid = occ["occupancy_rate"].notna()
    by_hour = pd.DataFrame({
        "median coverage": occ.groupby(hour)["coverage"].median(),
        "share of rows with rate": valid.groupby(hour).mean(),
        "mean rate (%)": occ.groupby(hour)["occupancy_rate"].mean(),
    })
    wd = occ["window_start"].dt.day_name()
    by_wd = occ.groupby(wd)["occupancy_rate"].mean().reindex(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    by_area = occ.groupby("AreaName").agg(
        bays=("bays_in_area", "first"), median_coverage=("coverage", "median"),
        rows_with_rate=("occupancy_rate", lambda s: s.notna().mean()),
        mean_rate=("occupancy_rate", "mean"),
    ).sort_values("bays")

    def table(df: pd.DataFrame, index_name: str, fmt: dict) -> list[str]:
        cols = list(df.columns)
        lines = [f"| {index_name} | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
        for i, r in df.iterrows():
            lines.append(f"| {i} | " + " | ".join(fmt.get(c, "{}").format(r[c]) for c in cols) + " |")
        return lines

    lines = [
        "# FR-4 occupancy summary", "",
        f"- Scope: {cfg['scope']['start']} to {cfg['scope']['end']}; window {oc['window_minutes']} min; "
        f"min_coverage {oc['min_coverage']}",
        f"- Rows (zones x windows): {len(occ):,}; zones: {occ['AreaName'].nunique()}; "
        f"windows per zone: {occ.groupby('AreaName').size().iloc[0]:,}",
        f"- Rows with occupancy_rate: {valid.sum():,} ({valid.mean():.1%}); NaN (coverage below threshold "
        f"or nothing monitored): {(~valid).sum():,}",
        f"- occupancy_rate: mean {occ['occupancy_rate'].mean():.1f}, median {occ['occupancy_rate'].median():.1f}, "
        f"min {occ['occupancy_rate'].min():.1f}, max {occ['occupancy_rate'].max():.1f}",
        f"- coverage: median {occ['coverage'].median():.2f}, max {occ['coverage'].max():.3f}",
        f"- Total monitored bay-minutes {occ['monitored_bay_minutes'].sum():,.0f}; occupied "
        f"{occ['occupied_minutes'].sum():,.0f}",
        "", "## By hour of day", "",
        *table(by_hour, "hour", {"median coverage": "{:.2f}", "share of rows with rate": "{:.1%}",
                                 "mean rate (%)": "{:.1f}"}),
        "", "## By weekday (mean rate, %)", "",
        *[f"- {k}: {v:.1f}" for k, v in by_wd.items()],
        "", "## By zone", "",
        *table(by_area, "AreaName", {"bays": "{:.0f}", "median_coverage": "{:.2f}",
                                     "rows_with_rate": "{:.1%}", "mean_rate": "{:.1f}"}),
    ]
    return "\n".join(lines) + "\n"


def run(cfg: dict) -> Path:
    t0 = time.perf_counter()
    sc, oc = cfg["scope"], cfg["occupancy"]
    start = pd.Timestamp(sc["start"])
    end_exclusive = pd.Timestamp(sc["end"]) + pd.Timedelta(days=1)
    src = Path(cfg["data"]["processed_dir"]) / "clean.parquet"
    df = pd.read_parquet(src, columns=NEEDED)
    occ = compute_occupancy(df, start, end_exclusive, oc["window_minutes"], oc.get("min_coverage", 0.5))
    del df
    out = Path(oc.get("output", "data/shared/occupancy.parquet"))
    out.parent.mkdir(parents=True, exist_ok=True)
    occ.to_parquet(out, index=False, compression="zstd")
    report = Path("reports/occupancy_summary.md")
    report.write_text(summary_markdown(occ, cfg), encoding="utf-8")
    print(report.read_text(encoding="utf-8"))
    print(f"Saved {out} ({out.stat().st_size / 1e6:.1f} MB) and {report} in {time.perf_counter() - t0:.0f} s")
    return out


if __name__ == "__main__":
    run(load_config())
