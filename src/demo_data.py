"""T12: package the files the Streamlit demo needs into ``app/`` (committed).

The deployed app runs from a copy of the git repo, where ``models/`` and
``data/processed/`` are git-ignored. This stage copies what the demo needs into
``app/`` so it can be committed (about 22 MB):

- ``app/models/<name>.joblib``: the next-hour models, plus the next-day (``_h24``)
  models that are small enough to commit (the next-day Random Forest is not);
- ``app/data/demo.parquet``: the feature rows of the test period (the period the
  demo replays), including rows with missing features so charts show the gaps.

Run after ``python -m src.train`` (and ``--horizon 24``): ``python -m src.demo_data``
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

from src.load import load_config
from src.train import MODELS

MAX_MODEL_MB = 50  # larger files are left out (GitHub rejects files over 100 MB)


def demo_rows(features: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Feature rows from split.val_end on (the test period), sorted by zone and time."""
    start = pd.Timestamp(cfg["split"]["val_end"])
    rows = features[features["window_start"] >= start]
    return rows.sort_values(["AreaName", "window_start"]).reset_index(drop=True)


def copy_models(model_dir: str | Path, out_dir: str | Path, max_mb: float = MAX_MODEL_MB) -> list[Path]:
    """Copy saved bundles (both horizons) that are at most ``max_mb``; return the copied paths."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    copied = []
    for suffix in ("", "_h24"):
        for name in MODELS:
            src = Path(model_dir) / f"{name}{suffix}.joblib"
            if not src.exists():
                continue
            mb = src.stat().st_size / 1e6
            if mb > max_mb:
                print(f"Skipped {src} ({mb:.0f} MB > {max_mb} MB)")
                continue
            copied.append(Path(shutil.copy2(src, out / src.name)))
    return copied


def run(cfg: dict, model_dir: str | Path = "models", app_dir: str | Path = "app") -> dict:
    feats = pd.read_parquet(cfg.get("features", {}).get("output", "data/processed/features.parquet"))
    rows = demo_rows(feats, cfg)
    data = Path(app_dir) / "data" / "demo.parquet"
    data.parent.mkdir(parents=True, exist_ok=True)
    rows.to_parquet(data, index=False)
    models = copy_models(model_dir, Path(app_dir) / "models")
    if not models:
        raise FileNotFoundError(f"No models in {model_dir}; run python -m src.train first")
    print(f"Saved {data} ({len(rows):,} rows) and {len(models)} models in {Path(app_dir) / 'models'}")
    return {"data": data, "models": models}


if __name__ == "__main__":
    run(load_config())
