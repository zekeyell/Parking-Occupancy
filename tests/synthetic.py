"""Synthetic FR-4 occupancy table in the agreed T3->T6 format (for T6/T7 tests)."""
import numpy as np
import pandas as pd


def occupancy_grid(start="2019-03-01", days=21, areas=("Banks", "All", "Mint"), window_minutes=60, seed=0):
    """Complete grid with a daily and weekly pattern plus noise; rate in 0-100."""
    rng = np.random.default_rng(seed)
    ws = pd.date_range(start, periods=days * 24 * 60 // window_minutes, freq=f"{window_minutes}min")
    rows = []
    for i, area in enumerate(areas):
        bays = 20 + 10 * i
        hour = ws.hour.to_numpy()
        weekday = ws.dayofweek.to_numpy() < 5
        base = 20 + 50 * np.exp(-((hour - 13) ** 2) / 18) * np.where(weekday, 1.0, 0.6) + 5 * i
        rate = np.clip(base + rng.normal(0, 3, len(ws)), 0, 100)
        monitored = np.full(len(ws), bays * window_minutes, dtype=float)
        rows.append(pd.DataFrame({
            "AreaName": area,
            "window_start": ws,
            "occupied_minutes": rate / 100 * monitored,
            "monitored_bay_minutes": monitored,
            "occupancy_rate": rate,
            "bays_observed": bays,
            "bays_in_area": bays,
            "coverage": 1.0,
        }))
    return pd.concat(rows, ignore_index=True)


def cfg(horizon=1, train_end="2019-03-15", val_end="2019-03-18", holidays=("2019-03-11",)):
    return {
        "features": {"horizon_hours": horizon, "lags_hours": [1, 24, 168], "holidays": list(holidays)},
        "split": {"train_end": train_end, "val_end": val_end},
        "occupancy": {"window_minutes": 60},
    }
