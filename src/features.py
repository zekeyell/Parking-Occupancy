"""FR-5: engineer features from the FR-4 occupancy table (T6).

Input: one row per (AreaName, window_start) on a complete grid (see the T3->T6
interface in TASKS.md). Output: the same rows plus calendar, zone and lag
features, saved to Parquet with a generated data dictionary.

Leakage rule: a row predicts window t using only information available at
t - horizon. Calendar and zone features are known in advance; lag features are
shifted copies of past occupancy and are only created for lags >= horizon.

Run: ``python -m src.features``
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.load import load_config

TARGET = "occupancy_rate"
CALENDAR_FEATURES = ["hour", "day_of_week", "is_weekend", "is_holiday", "month"]
ZONE_FEATURE = "zone_id"
REQUIRED_COLUMNS = ["AreaName", "window_start", TARGET]


def lag_name(hours: int) -> str:
    return f"occ_lag_{hours}h"


def allowed_lags(lags_hours: list[int], horizon_hours: int) -> list[int]:
    """Lags usable for a given horizon: the value must already be known at t - horizon."""
    if horizon_hours < 1:
        raise ValueError("features.horizon_hours must be >= 1")
    return sorted({int(h) for h in lags_hours if int(h) >= horizon_hours})


def feature_columns(cfg_features: dict) -> list[str]:
    lags = allowed_lags(cfg_features.get("lags_hours", [1, 24, 168]), cfg_features.get("horizon_hours", 1))
    return calendar_features(cfg_features) + [ZONE_FEATURE] + [lag_name(h) for h in lags]


def calendar_features(cfg_features: dict) -> list[str]:
    """Calendar columns used by the models (config ``features.calendar``; all by default).

    All calendar columns are always built; this only selects which ones are model
    inputs. ``month`` is left out while the scope spans too few months for every
    test month to appear in training.
    """
    chosen = list(cfg_features.get("calendar", CALENDAR_FEATURES))
    unknown = set(chosen) - set(CALENDAR_FEATURES)
    if unknown:
        raise ValueError(f"features.calendar has unknown columns: {sorted(unknown)}")
    return chosen


def check_grid(df: pd.DataFrame, window_minutes: int) -> None:
    """Lags are computed by shifting rows, so every zone must have the same regular grid."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df]
    if missing:
        raise ValueError(f"Occupancy table is missing columns: {missing}")
    if df.duplicated(["AreaName", "window_start"]).any():
        raise ValueError("Duplicate (AreaName, window_start) rows in occupancy table")
    step = pd.Timedelta(minutes=window_minutes)
    for area, g in df.groupby("AreaName", sort=False):
        diffs = g["window_start"].sort_values().diff().dropna()
        if len(diffs) and not (diffs == step).all():
            raise ValueError(f"Zone {area!r} does not have a regular {window_minutes}-minute grid")
    sizes = df.groupby("AreaName").size()
    if sizes.nunique() > 1:
        raise ValueError("Zones have different numbers of windows; expected a complete grid")


def zone_codes(areas: pd.Series) -> dict[str, int]:
    """Stable integer code per zone (alphabetical), so codes don't depend on row order."""
    return {a: i for i, a in enumerate(sorted(areas.dropna().unique()))}


def build_features(occ: pd.DataFrame, cfg_features: dict, window_minutes: int = 60) -> pd.DataFrame:
    """Add FR-5 features to a complete occupancy grid. Rows are kept even if the
    target or a lag is missing; ``split.modeling_rows`` decides what is usable."""
    check_grid(occ, window_minutes)
    if 60 % window_minutes:
        raise ValueError("window_minutes must divide 60")
    exclude = set(cfg_features.get("exclude_areas") or [])
    unknown = exclude - set(occ["AreaName"].unique())
    if unknown:
        raise ValueError(f"features.exclude_areas not found in the occupancy table: {sorted(unknown)}")
    df = occ[~occ["AreaName"].isin(exclude)]
    df = df.sort_values(["AreaName", "window_start"]).reset_index(drop=True)
    ws = df["window_start"]
    holidays = pd.to_datetime(pd.Series(cfg_features.get("holidays", []), dtype="object")).dt.normalize()

    df["hour"] = ws.dt.hour
    df["day_of_week"] = ws.dt.dayofweek          # 0 = Monday
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["is_holiday"] = ws.dt.normalize().isin(set(holidays)).astype(int)
    df["month"] = ws.dt.month
    codes = zone_codes(df["AreaName"])
    df[ZONE_FEATURE] = df["AreaName"].map(codes).astype(int)

    steps_per_hour = 60 // window_minutes
    by_zone = df.groupby("AreaName", sort=False)[TARGET]
    lags = allowed_lags(cfg_features.get("lags_hours", [1, 24, 168]), cfg_features.get("horizon_hours", 1))
    for h in lags:
        df[lag_name(h)] = by_zone.shift(h * steps_per_hour)
    # Always provide last week's value for the FR-7 baseline, even if it is not a feature.
    if 168 not in lags:
        df[lag_name(168)] = by_zone.shift(168 * steps_per_hour)
    df.attrs["zone_codes"] = codes
    df.attrs["excluded_areas"] = sorted(exclude)
    return df


DESCRIPTIONS = {
    "AreaName": "Zone (precinct) name from the sensor data; 'All' is kept as its own zone.",
    "window_start": "Start of the time window (naive Melbourne local time).",
    "occupied_minutes": "Bay-minutes with VehiclePresent = true in the window (T3).",
    "monitored_bay_minutes": "Bay-minutes covered by any cleaned status period in the window (T3).",
    TARGET: "Target. occupied_minutes / monitored_bay_minutes x 100 (0-100); empty when coverage is too low.",
    "bays_observed": "Distinct bays with any coverage in the window (T3). Not a feature: only known after the window.",
    "bays_in_area": "Distinct bays seen in the zone over the whole scope (T3).",
    "coverage": "monitored_bay_minutes / (bays_in_area x window_minutes) (T3).",
    "hour": "Hour of day of window_start (0-23).",
    "day_of_week": "Day of week of window_start (0 = Monday ... 6 = Sunday).",
    "is_weekend": "1 if Saturday or Sunday, else 0.",
    "is_holiday": "1 if the date is a Victorian public holiday (config features.holidays), else 0.",
    "month": "Month of window_start (1-12). Not a model input for the Mar-May scope: training has no May rows.",
    ZONE_FEATURE: "Integer code of AreaName (alphabetical order; mapping below).",
}


def data_dictionary(df: pd.DataFrame, cfg_features: dict) -> str:
    feats = feature_columns(cfg_features)
    lines = [
        "# Feature table data dictionary (FR-5)", "",
        f"- Rows: {len(df):,}; zones: {df['AreaName'].nunique()}; "
        f"windows: {df['window_start'].min()} to {df['window_start'].max()}",
        f"- Forecast horizon: {cfg_features.get('horizon_hours', 1)} h. Model features: {', '.join(f'`{c}`' for c in feats)}",
        f"- Zones excluded from modelling (config `features.exclude_areas`): "
        f"{', '.join(df.attrs.get('excluded_areas') or cfg_features.get('exclude_areas') or []) or 'none'}",
        f"- Target: `{TARGET}`", "",
        "| Column | Feature? | Non-missing | Description |", "|---|---|---:|---|",
    ]
    for c in df.columns:
        if c.startswith("occ_lag_"):
            h = c.removeprefix("occ_lag_").removesuffix("h")
            desc = f"occupancy_rate of the same zone {h} hour(s) earlier (past windows only)."
            if c not in feats:
                desc += " Used only by the same-hour-last-week baseline."
        else:
            desc = DESCRIPTIONS.get(c, "")
        lines.append(f"| `{c}` | {'yes' if c in feats else 'no'} | {df[c].notna().sum():,} | {desc} |")
    codes = df.attrs.get("zone_codes") or zone_codes(df["AreaName"])
    lines += ["", "## zone_id mapping", "", "| zone_id | AreaName |", "|---:|---|"]
    lines += [f"| {i} | {a} |" for a, i in codes.items()]
    return "\n".join(lines) + "\n"


def run(cfg: dict) -> Path:
    f = cfg.get("features", {})
    occ = pd.read_parquet(f.get("input", "data/shared/occupancy.parquet"))
    df = build_features(occ, f, cfg.get("occupancy", {}).get("window_minutes", 60))
    out = Path(f.get("output", "data/processed/features.parquet"))
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    dd = Path(f.get("dictionary", "reports/data_dictionary.md"))
    dd.parent.mkdir(parents=True, exist_ok=True)
    dd.write_text(data_dictionary(df, f), encoding="utf-8")
    print(f"Saved {out} ({len(df):,} rows) and {dd}")
    return out


if __name__ == "__main__":
    run(load_config())
