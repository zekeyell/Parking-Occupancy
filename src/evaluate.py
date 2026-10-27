"""T9: FR-9 evaluate, FR-10 interpret, FR-11 visualize, FR-12 persist.

Scores the saved T8 models (``models/<name>.joblib``) and the FR-7 baselines on the
test set (16-31 May 2019), which is read here for the first time. All methods are
scored on the same rows (the FR-6 modelling rows, where every lag is known).

Outputs:
- ``reports/evaluation.md``: overall test RMSE / MAE / R2, errors by hour and by zone,
  feature importance, the FR-12 reload check and the optional next-day (``_h24``) models;
- ``reports/figures/fig_eval_*.png`` (300 dpi): comparison chart, error by hour and by
  zone, feature importance, predicted vs actual for sample zones, residuals;
- ``data/processed/test_predictions.parquet``: actual and predicted rate per test row.

The hour x weekday heatmap asked for in FR-11 is already T5's Fig. 1.

Run: ``python -m src.evaluate``
"""
from __future__ import annotations

from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.inspection import permutation_importance  # noqa: E402

from src.baselines import mae, predict_last_week, predict_training_mean, predict_zone_hour_mean, rmse  # noqa: E402
from src.features import TARGET  # noqa: E402
from src.load import load_config  # noqa: E402
from src.split import Split, time_split  # noqa: E402
from src.train import MODELS, load_features, with_horizon  # noqa: E402

DPI = 300
LABELS = {"random_forest": "Random Forest", "gradient_boosting": "Gradient Boosting",
          "linear_regression": "Linear regression (one-hot)",
          "last_week": "Same hour last week", "zone_hour_mean": "Zone-hour training mean",
          "training_mean": "Training mean"}
MAIN = ["gradient_boosting", "random_forest", "last_week"]  # shown in the breakdown charts


def r2(y_true, y_pred) -> float:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    ss_tot = np.sum((y_true - y_true.mean()) ** 2)
    return float(1 - np.sum((y_true - y_pred) ** 2) / ss_tot) if ss_tot > 0 else float("nan")


def load_bundles(model_dir: str | Path, suffix: str = "") -> dict[str, dict]:
    """Saved T8 bundles that exist (dict with model, features, params, val_rmse, val_mae)."""
    out = {}
    for name in MODELS:
        p = Path(model_dir) / f"{name}{suffix}.joblib"
        if p.exists():
            out[name] = joblib.load(p)
    return out


def predict_all(sp: Split, rows: pd.DataFrame, bundles: dict[str, dict]) -> pd.DataFrame:
    """Actual rate plus one prediction column per model and baseline, for ``rows``."""
    pred = rows[["AreaName", "window_start", "hour", "day_of_week", TARGET]].copy()
    for name, b in bundles.items():
        pred[name] = np.clip(b["model"].predict(rows[b["features"]]), 0, 100)
    pred["last_week"] = predict_last_week(rows)
    pred["zone_hour_mean"] = predict_zone_hour_mean(sp.train, rows)
    pred["training_mean"] = predict_training_mean(sp.train, rows)
    return pred


def methods(pred: pd.DataFrame) -> list[str]:
    return [m for m in LABELS if m in pred]


def metrics(pred: pd.DataFrame) -> pd.DataFrame:
    """RMSE / MAE / R2 of every method on all rows of ``pred``, best first."""
    y = pred[TARGET]
    res = pd.DataFrame([{"method": m, "n": len(pred), "rmse": rmse(y, pred[m]), "mae": mae(y, pred[m]),
                         "r2": r2(y, pred[m])} for m in methods(pred)])
    return res.sort_values("rmse", kind="stable").reset_index(drop=True)


def breakdown(pred: pd.DataFrame, by: str, metric=rmse) -> pd.DataFrame:
    """Error per group (rows) and method (columns)."""
    return pred.groupby(by).apply(
        lambda g: pd.Series({m: metric(g[TARGET], g[m]) for m in methods(pred)}), include_groups=False)


def importance(bundle: dict, rows: pd.DataFrame, seed: int, repeats: int = 5) -> pd.DataFrame:
    """Impurity importance (from training; NaN for models without it, e.g. linear regression)
    and permutation importance (RMSE increase on ``rows``)."""
    m, feats = bundle["model"], bundle["features"]
    perm = permutation_importance(m, rows[feats], rows[TARGET], scoring="neg_root_mean_squared_error",
                                  n_repeats=repeats, random_state=seed, n_jobs=1)
    impurity = getattr(m, "feature_importances_", np.full(len(feats), np.nan))
    return (pd.DataFrame({"feature": feats, "impurity": impurity,
                          "permutation_rmse": perm.importances_mean, "permutation_std": perm.importances_std})
            .sort_values("permutation_rmse", ascending=False).reset_index(drop=True))


def reload_check(bundles: dict[str, dict], sp: Split) -> pd.DataFrame:
    """FR-12: reloaded models reproduce the validation scores stored at training time."""
    rows = []
    for name, b in bundles.items():
        got = rmse(sp.val[TARGET], b["model"].predict(sp.val[b["features"]]))
        rows.append({"model": name, "stored_val_rmse": b["val_rmse"], "reloaded_val_rmse": got,
                     "match": bool(np.isclose(got, b["val_rmse"], atol=1e-9))})
    return pd.DataFrame(rows)


# ---------- figures ----------

def _save(fig, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def plot_comparison(res: pd.DataFrame, path: Path) -> Path:
    r = res.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    y = np.arange(len(r))
    ax.barh(y - 0.2, r["rmse"], 0.4, label="RMSE")
    ax.barh(y + 0.2, r["mae"], 0.4, label="MAE")
    ax.set_yticks(y, [LABELS[m] for m in r["method"]])
    ax.set_xlabel("Test error (occupancy percentage points)")
    ax.legend(loc="lower right")
    return _save(fig, path)


def plot_by_hour(t: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.2))
    for m, style in zip(MAIN, ("-o", "--s", ":^")):
        if m in t:
            ax.plot(t.index, t[m], style, markersize=3, label=LABELS[m])
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Test RMSE (pp)")
    ax.legend()
    ax.grid(alpha=0.3)
    return _save(fig, path)


def plot_by_zone(t: pd.DataFrame, path: Path) -> Path:
    best = next(m for m in MAIN if m in t)
    t = t.sort_values(best)
    fig, ax = plt.subplots(figsize=(7, 7))
    y = np.arange(len(t))
    ax.barh(y, t[best], label=LABELS[best])
    if "last_week" in t:
        ax.scatter(t["last_week"], y, marker="|", s=80, color="black", label=LABELS["last_week"], zorder=3)
    ax.set_yticks(y, t.index, fontsize=7)
    ax.set_xlabel("Test RMSE (pp)")
    ax.legend(loc="lower right")
    return _save(fig, path)


def plot_importance(imps: dict[str, pd.DataFrame], path: Path) -> Path:
    fig, axes = plt.subplots(1, len(imps), figsize=(3.6 * len(imps), 3.2), squeeze=False)
    for ax, (name, t) in zip(axes[0], imps.items()):
        t = t.iloc[::-1]
        ax.barh(t["feature"], t["permutation_rmse"], xerr=t["permutation_std"])
        ax.set_title(LABELS[name], fontsize=9)
        ax.set_xlabel("RMSE increase when shuffled (pp)")
        ax.tick_params(labelsize=7)
    return _save(fig, path)


def sample_zones(pred: pd.DataFrame, k: int = 3) -> list[str]:
    """Best, median and worst zone by RMSE of the first available model."""
    m = next(x for x in MAIN if x in pred)
    z = breakdown(pred, "AreaName")[m].sort_values()
    return list(dict.fromkeys([z.index[0], z.index[len(z) // 2], z.index[-1]]))[:k]


def plot_pred_vs_actual(pred: pd.DataFrame, zones: list[str], path: Path, days: int = 7) -> Path:
    start = pred["window_start"].min().normalize()
    p = pred[pred["window_start"] < start + pd.Timedelta(days=days)]
    fig, axes = plt.subplots(len(zones), 1, figsize=(7, 2.2 * len(zones)), sharex=True, squeeze=False)
    for ax, z in zip(axes[:, 0], zones):
        g = p[p["AreaName"] == z].set_index("window_start").asfreq("h")
        ax.plot(g.index, g[TARGET], color="black", lw=1.2, label="Actual")
        for m, style in zip(MAIN, ("-", "--", ":")):
            if m in g:
                ax.plot(g.index, g[m], style, lw=0.9, label=LABELS[m])
        ax.set_title(z, fontsize=9)
        ax.set_ylabel("Occupancy (%)")
    axes[0, 0].legend(fontsize=7, ncol=4, loc="upper left")
    fig.autofmt_xdate()
    return _save(fig, path)


def plot_residuals(pred: pd.DataFrame, path: Path) -> Path:
    m = next(x for x in MAIN if x in pred)
    res = pred[TARGET] - pred[m]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7, 3))
    a.scatter(pred[m], res, s=2, alpha=0.25)
    a.axhline(0, color="black", lw=0.8)
    a.set_xlabel(f"Predicted occupancy (%), {LABELS[m]}")
    a.set_ylabel("Actual - predicted (pp)")
    b.hist(res, bins=60)
    b.set_xlabel("Actual - predicted (pp)")
    b.set_ylabel("Test windows")
    return _save(fig, path)


# ---------- report ----------

def _table(df: pd.DataFrame, index_name: str, fmt: str = "{:.2f}") -> list[str]:
    cols = list(df.columns)
    lines = [f"| {index_name} | " + " | ".join(LABELS.get(c, c) for c in cols) + " |",
             "|---|" + "---:|" * len(cols)]
    lines += [f"| {i} | " + " | ".join(fmt.format(v) for v in row) + " |" for i, row in zip(df.index, df.to_numpy())]
    return lines


def report_markdown(sp: Split, res: pd.DataFrame, by_hour: pd.DataFrame, by_zone: pd.DataFrame,
                    imps: dict[str, pd.DataFrame], reload: pd.DataFrame, res24: pd.DataFrame | None,
                    figures: list[Path]) -> str:
    L = ["# T9 evaluation on the test set (FR-9 to FR-12)", "", "```", sp.log(), "```", "",
         "Errors in occupancy percentage points (pp). All methods are scored on the same test rows. "
         "Models were fit on the training set only and tuned on validation (T8).", "",
         "## Overall (FR-9)", "", "| Method | Rows | RMSE | MAE | R² |", "|---|---:|---:|---:|---:|"]
    L += [f"| {LABELS[r.method]} | {r.n:,} | {r.rmse:.2f} | {r.mae:.2f} | {r.r2:.3f} |" for r in res.itertuples()]
    L += ["", "## Test RMSE by hour of day", ""] + _table(by_hour, "Hour")
    L += ["", "## Test RMSE by zone (sorted by Gradient Boosting)", ""]
    L += _table(by_zone.sort_values(next(m for m in MAIN if m in by_zone)), "Zone")
    for name, t in imps.items():
        L += ["", f"## Feature importance: {LABELS[name]} (FR-10)", "",
              "Permutation importance = rise in test RMSE when the feature is shuffled (mean of 5 repeats). "
              "Impurity importance comes from training and sums to 1.", "",
              "| Feature | Permutation (pp) | Std | Impurity |", "|---|---:|---:|---:|"]
        L += [f"| `{r.feature}` | {r.permutation_rmse:.3f} | {r.permutation_std:.3f} | {r.impurity:.3f} |"
              for r in t.itertuples()]
    L += ["", "## Reload check (FR-12)", "", "| Model | Stored val RMSE | Reloaded val RMSE | Match |",
          "|---|---:|---:|---|"]
    L += [f"| {LABELS[r.model]} | {r.stored_val_rmse:.4f} | {r.reloaded_val_rmse:.4f} | {r.match} |"
          for r in reload.itertuples()]
    if res24 is not None:
        L += ["", "## Next-day horizon (T11 `_h24` models) on the same test period", "",
              "Rows differ slightly from the main table because the 1-hour lag is not required.", "",
              "| Method | Rows | RMSE | MAE | R² |", "|---|---:|---:|---:|---:|"]
        L += [f"| {LABELS[r.method]} | {r.n:,} | {r.rmse:.2f} | {r.mae:.2f} | {r.r2:.3f} |"
              for r in res24.itertuples()]
    L += ["", "## Figures", ""] + [f"- `{p.as_posix()}`" for p in figures]
    return "\n".join(L) + "\n"


def run(cfg: dict, model_dir: str | Path = "models", out_dir: str | Path = "reports/figures",
        report: str | Path = "reports/evaluation.md",
        predictions: str | Path = "data/processed/test_predictions.parquet", repeats: int = 5) -> pd.DataFrame:
    seed = int(cfg.get("seed", 42))
    sp = time_split(load_features(cfg), cfg)
    print(sp.log())
    bundles = load_bundles(model_dir)
    if not bundles:
        raise FileNotFoundError(f"No models in {model_dir}; run python -m src.train first")
    pred = predict_all(sp, sp.test, bundles)
    res = metrics(pred)
    by_hour, by_zone = breakdown(pred, "hour"), breakdown(pred, "AreaName")
    imps = {n: importance(b, sp.test, seed, repeats) for n, b in bundles.items()}
    reload = reload_check(bundles, sp)

    res24 = None
    b24 = load_bundles(model_dir, "_h24")
    if b24:
        c24 = with_horizon(cfg, 24)
        sp24 = time_split(load_features(c24, rebuild=True), c24)
        res24 = metrics(predict_all(sp24, sp24.test, b24))

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    figs = [plot_comparison(res, out / "fig_eval_comparison.png"),
            plot_by_hour(by_hour, out / "fig_eval_rmse_by_hour.png"),
            plot_by_zone(by_zone, out / "fig_eval_rmse_by_zone.png"),
            plot_importance(imps, out / "fig_eval_importance.png"),
            plot_pred_vs_actual(pred, sample_zones(pred), out / "fig_eval_pred_vs_actual.png"),
            plot_residuals(pred, out / "fig_eval_residuals.png")]
    Path(predictions).parent.mkdir(parents=True, exist_ok=True)
    pred.to_parquet(predictions, index=False)
    Path(report).parent.mkdir(parents=True, exist_ok=True)
    Path(report).write_text(report_markdown(sp, res, by_hour, by_zone, imps, reload, res24, figs), encoding="utf-8")
    print(res.to_string(index=False))
    print(f"Saved {report}, {predictions} and {len(figs)} figures in {out}")
    return res


if __name__ == "__main__":
    run(load_config())
