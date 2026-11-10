"""Terminal demo for consultations: load the saved models and predict one zone-hour.

Usage:
    python -m tools.demo_predict
    python -m tools.demo_predict --zone "Chinatown" --when "2019-05-18 20:00"
"""
import argparse

import joblib
import numpy as np
import pandas as pd

MODELS = {
    "Gradient Boosting": "models/gradient_boosting.joblib",
    "Random Forest": "models/random_forest.joblib",
    "Linear regression": "models/linear_regression.joblib",
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="Chinatown")
    ap.add_argument("--when", default="2019-05-18 20:00")
    args = ap.parse_args()

    df = pd.read_parquet("data/processed/features.parquet")
    bundles = {name: joblib.load(path) for name, path in MODELS.items()}
    feats = bundles["Gradient Boosting"]["features"]

    row = df[(df["AreaName"] == args.zone) & (df["window_start"] == pd.Timestamp(args.when))]
    if row.empty:
        raise SystemExit(f"No row for {args.zone} at {args.when}")
    r = row.iloc[0]

    print(f"\nZone: {args.zone}   Hour: {args.when}   ({r['bays_in_area']} bays)")
    print("Inputs the model sees (all known before this hour):")
    for f in feats:
        v = r[f]
        print(f"  {f:<14} {v:.1f}" if f.startswith("occ_") else f"  {f:<14} {v}")
    print(f"\n  {'Actual':<20} {r['occupancy_rate']:6.1f} %")
    print(f"  {'Same hour last week':<20} {r['occ_lag_168h']:6.1f} %")
    for name, b in bundles.items():
        pred = float(b["model"].predict(row[b["features"]])[0])
        print(f"  {name:<20} {pred:6.1f} %")

    test = df[(df["window_start"] >= "2019-05-16")].dropna(subset=feats + ["occupancy_rate"])
    print(f"\nWhole test period (16-31 May, {len(test):,} zone-hours never seen in training):")
    y = test["occupancy_rate"].to_numpy()
    rmse = lambda p: float(np.sqrt(np.mean((y - p) ** 2)))
    print(f"  {'Same hour last week':<20} RMSE {rmse(test['occ_lag_168h'].to_numpy()):5.2f} pp")
    for name, b in bundles.items():
        print(f"  {name:<20} RMSE {rmse(b['model'].predict(test[b['features']])):5.2f} pp")


if __name__ == "__main__":
    main()
