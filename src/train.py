"""FR-8: train and tune Random Forest, Gradient Boosting and linear regression (T8, T16).

Tuning uses the FR-6 validation set (not time-series CV): every grid candidate is
fit on the training rows and scored by validation RMSE; the best candidate per
model is kept. The test set is never touched here (T9 evaluates on it).
Models are fit on training rows only, so they are compared with the FR-7
baselines on equal terms (both use only data before ``split.train_end``).

Outputs:
- ``models/<name>.joblib``: best fitted model + its feature list (git-ignored);
- ``reports/train_summary.md``: every grid candidate with validation RMSE / MAE.

Run: ``python -m src.train`` (config horizon) or ``python -m src.train --horizon 24``
(T11 next-day comparison: features rebuilt in memory without lags shorter than 24 h,
outputs ``models/<name>_h24.joblib`` and ``reports/train_summary_h24.md``).
"""
from __future__ import annotations

import argparse
import itertools
import time
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from src.baselines import mae, rmse
from src.features import TARGET, build_features, feature_columns
from src.load import load_config
from src.split import Split, time_split

MODELS = {"random_forest": RandomForestRegressor, "gradient_boosting": GradientBoostingRegressor,
          "linear_regression": LinearRegression}

# Categorical features: a linear model needs them one-hot encoded (dummy variables);
# trees can split on the integer codes directly.
CATEGORICAL = ["hour", "day_of_week", "zone_id"]

DEFAULT_GRIDS = {
    # min_samples_leaf >= 5 keeps the saved forest small (T15): leaf 1 gave validation RMSE
    # 6.86 but a 244 MB compressed file; leaf 5 costs ~0.06 RMSE at a quarter of the size, and
    # 100 trees score within 0.01 of 300 at a third of the size.
    "random_forest": {"n_estimators": [100], "max_depth": [None, 20], "min_samples_leaf": [5, 10, 20],
                      "max_features": [1.0, 0.5]},
    "gradient_boosting": {"n_estimators": [300, 600], "learning_rate": [0.05, 0.1], "max_depth": [3, 5],
                          "subsample": [0.8]},
    # T16: ordinary least squares, with the categorical features as plain integers or one-hot.
    "linear_regression": {"one_hot": [False, True]},
}
COMPRESS = 3  # joblib compression level for saved models (T15)


def candidates(grid: dict) -> list[dict]:
    """All combinations of a parameter grid, in a stable order."""
    keys = list(grid)
    return [dict(zip(keys, vals)) for vals in itertools.product(*(grid[k] for k in keys))]


def make_model(name: str, params: dict, seed: int, features: list[str] | None = None):
    if name == "linear_regression":
        cats = [c for c in CATEGORICAL if c in (features or [])] if params.get("one_hot") else []
        if not cats:
            return LinearRegression()
        enc = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), cats)], remainder="passthrough")
        return make_pipeline(enc, LinearRegression())
    extra = {"n_jobs": -1} if name == "random_forest" else {}
    return MODELS[name](random_state=seed, **extra, **params)


def tune(name: str, grid: dict, sp: Split, features: list[str], seed: int) -> tuple[object, pd.DataFrame]:
    """Fit every candidate on train, score on validation; return best model and the results table."""
    rows, best, best_rmse = [], None, float("inf")
    Xtr, ytr = sp.train[features], sp.train[TARGET]
    Xva, yva = sp.val[features], sp.val[TARGET]
    for params in candidates(grid):
        t0 = time.perf_counter()
        model = make_model(name, params, seed, features).fit(Xtr, ytr)
        pred = model.predict(Xva)
        r = {"model": name, "params": params, "val_rmse": rmse(yva, pred), "val_mae": mae(yva, pred),
             "fit_seconds": time.perf_counter() - t0}
        rows.append(r)
        print(f"{name} {params}: RMSE {r['val_rmse']:.3f}, MAE {r['val_mae']:.3f} ({r['fit_seconds']:.0f} s)")
        if r["val_rmse"] < best_rmse:
            best, best_rmse = model, r["val_rmse"]
    res = pd.DataFrame(rows).sort_values("val_rmse", kind="stable").reset_index(drop=True)
    return best, res


def report_markdown(sp: Split, features: list[str], results: dict[str, pd.DataFrame]) -> str:
    lines = ["# FR-8 model training and tuning", "", "```", sp.log(), "```", "",
             f"Features: {', '.join(f'`{f}`' for f in features)}", "",
             "Every candidate is fit on the training set and scored on the validation set "
             "(occupancy percentage points). The best candidate per model (first row) is saved.", ""]
    for name, res in results.items():
        lines += [f"## {name}", "", "| Rank | Parameters | Val RMSE | Val MAE | Fit (s) |", "|---:|---|---:|---:|---:|"]
        lines += [f"| {i + 1} | `{r.params}` | {r.val_rmse:.3f} | {r.val_mae:.3f} | {r.fit_seconds:.0f} |"
                  for i, r in enumerate(res.itertuples())]
        lines.append("")
    return "\n".join(lines)


def with_horizon(cfg: dict, horizon_hours: int) -> dict:
    """Copy of cfg with another forecast horizon (T11). Features must then be rebuilt."""
    return {**cfg, "features": {**cfg.get("features", {}), "horizon_hours": int(horizon_hours)}}


def load_features(cfg: dict, rebuild: bool = False) -> pd.DataFrame:
    """Saved FR-5 table, or rebuilt in memory from the occupancy table (for a non-default horizon)."""
    f = cfg.get("features", {})
    if not rebuild:
        return pd.read_parquet(f.get("output", "data/processed/features.parquet"))
    occ = pd.read_parquet(f.get("input", "data/shared/occupancy.parquet"))
    return build_features(occ, f, cfg.get("occupancy", {}).get("window_minutes", 60))


def run(cfg: dict, model_dir: str | Path = "models", report: str | Path = "reports/train_summary.md",
        suffix: str = "", rebuild: bool = False) -> dict:
    df = load_features(cfg, rebuild)
    sp = time_split(df, cfg)
    print(sp.log())
    if sp.val.empty:
        raise ValueError("Validation set is empty; tuning needs it")
    features = feature_columns(cfg.get("features", {}))
    seed = int(cfg.get("seed", 42))
    grids = {**DEFAULT_GRIDS, **(cfg.get("train", {}).get("grids") or {})}
    out = Path(model_dir)
    out.mkdir(parents=True, exist_ok=True)
    results, saved = {}, {}
    for name in MODELS:
        model, res = tune(name, grids[name], sp, features, seed)
        results[name] = res
        path = out / f"{name}{suffix}.joblib"
        joblib.dump({"model": model, "features": features, "params": res.loc[0, "params"],
                     "val_rmse": res.loc[0, "val_rmse"], "val_mae": res.loc[0, "val_mae"]}, path, compress=COMPRESS)
        saved[name] = path
    Path(report).parent.mkdir(parents=True, exist_ok=True)
    Path(report).write_text(report_markdown(sp, features, results), encoding="utf-8")
    print(f"Saved {', '.join(map(str, saved.values()))} and {report}")
    return saved


def main(argv: list[str] | None = None) -> dict:
    p = argparse.ArgumentParser(description="FR-8: tune RF, GB and linear regression on the validation set.")
    p.add_argument("--horizon", type=int, default=None,
                   help="forecast horizon in hours (T11). Default: config features.horizon_hours. "
                        "A different value rebuilds the features in memory and saves *_h<N> outputs.")
    a = p.parse_args(argv)
    cfg = load_config()
    default = int(cfg.get("features", {}).get("horizon_hours", 1))
    if a.horizon is None or a.horizon == default:
        return run(cfg)
    return run(with_horizon(cfg, a.horizon), suffix=f"_h{a.horizon}",
               report=f"reports/train_summary_h{a.horizon}.md", rebuild=True)


if __name__ == "__main__":
    main()
