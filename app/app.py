"""T12: Streamlit demo of the parking occupancy models (CRISP-DM deployment step).

Replays the test period of the study (16-31 May 2019): the user picks a zone, a date
and an hour and sees the forecasts of the saved models next to the actual occupancy
and the same-hour-last-week baseline, plus the whole day as a chart.

Files (written by ``python -m src.demo_data``), next to this script:
``models/<name>[_h24].joblib`` and ``data/demo.parquet``.

Run: ``streamlit run app/app.py`` (main repo) or ``streamlit run app.py`` (demo repo).
"""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
TARGET = "occupancy_rate"
BASELINE = "occ_lag_168h"
MODEL_LABELS = {"gradient_boosting": "Gradient Boosting", "linear_regression": "Linear regression"}
HORIZONS = {"Next hour": "", "Next day (24 h ahead)": "_h24"}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@st.cache_resource
def load_models(suffix: str) -> dict[str, dict]:
    out = {}
    for name in MODEL_LABELS:
        p = HERE / "models" / f"{name}{suffix}.joblib"
        if p.exists():
            out[name] = joblib.load(p)
    return out


@st.cache_data
def load_rows() -> pd.DataFrame:
    return pd.read_parquet(HERE / "data" / "demo.parquet")


def predict(rows: pd.DataFrame, bundles: dict[str, dict]) -> pd.DataFrame:
    """Rows plus one prediction column per model (NaN where a needed input is missing)."""
    out = rows.copy()
    for name, b in bundles.items():
        x = rows[b["features"]]
        ok = x.notna().all(axis=1)
        out[name] = np.nan
        if ok.any():
            out.loc[ok, name] = np.clip(b["model"].predict(x[ok]), 0, 100)
    return out


def fmt(v) -> str:
    return "n/a" if pd.isna(v) else f"{v:.1f}%"


def main() -> None:
    st.set_page_config(page_title="Parking occupancy forecast", page_icon="🅿️", layout="wide")
    st.title("On-street parking occupancy forecast")
    st.caption("City of Melbourne, 2019. Replay of the study's test period (16–31 May 2019), "
               "which the models never saw during training or tuning.")

    rows = load_rows()
    with st.sidebar:
        st.header("Choose a window")
        horizon = st.radio("Forecast horizon", list(HORIZONS), help=(
            "Next hour uses the occupancy of the previous hour. "
            "Next day uses only values from 24 hours or more before."))
        zone = st.selectbox("Zone", sorted(rows["AreaName"].unique()))
        dates = sorted(rows["window_start"].dt.date.unique())
        date = st.selectbox("Date", dates, format_func=lambda d: f"{DAYS[d.weekday()][:3]} {d:%d %b %Y}")
        hour = st.slider("Hour", 0, 23, 12, format="%d:00")

    bundles = load_models(HORIZONS[horizon])
    if not bundles:
        st.error("No models found. Run `python -m src.demo_data` first.")
        st.stop()
    day = rows[(rows["AreaName"] == zone) & (rows["window_start"].dt.date == date)]
    day = predict(day, bundles).set_index("window_start")
    sel = day[day.index.hour == hour]

    st.subheader(f"{zone}, {DAYS[date.weekday()]} {date:%d %B %Y}, {hour:02d}:00–{hour + 1:02d}:00")
    if sel.empty:
        st.warning("No data for this window (sensor coverage too low). Pick another hour.")
    else:
        r = sel.iloc[0]
        cols = st.columns(2 + len(bundles))
        cols[0].metric("Actual occupancy", fmt(r[TARGET]))
        for c, name in zip(cols[1:], bundles):
            err = None if pd.isna(r[name]) or pd.isna(r[TARGET]) else f"{r[name] - r[TARGET]:+.1f} pp vs actual"
            c.metric(f"{MODEL_LABELS[name]} forecast", fmt(r[name]), err, delta_color="off")
        cols[-1].metric("Same hour last week", fmt(r[BASELINE]), help="The simple baseline the models must beat.")
        if pd.isna(r[TARGET]):
            st.info("The actual rate is missing for this window (low sensor coverage).")

    st.markdown("#### The whole day")
    chart = day[[TARGET, *bundles, BASELINE]].rename(
        columns={TARGET: "Actual", BASELINE: "Same hour last week", **MODEL_LABELS})
    chart.index = chart.index.hour
    st.line_chart(chart, x_label="Hour of day", y_label="Occupancy (%)")

    with st.expander("How this works"):
        st.markdown(
            "- **Occupancy rate** = share of monitored bay-time in the zone that a vehicle was present, "
            "per hour, computed from in-ground sensor records.\n"
            "- The models were trained on March–April 2019, tuned on 1–15 May, and are shown here on 16–31 May.\n"
            "- On this period, Gradient Boosting had a next-hour error (RMSE) of 6.14 percentage points, "
            "versus 9.68 for the same-hour-last-week baseline.\n"
            "- Gaps in the chart are hours with too little sensor coverage.\n"
            "- Data: City of Melbourne Open Data, *On-street Car Parking Sensor Data – 2019*. "
            "Study by Ezekiel Jairus Solitario and Jose Salvador Rentoria, TUP Manila.")


if __name__ == "__main__":
    main()
