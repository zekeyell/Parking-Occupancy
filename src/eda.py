"""T5: exploratory data analysis of the FR-4 occupancy table.

Reads ``data/shared/occupancy.parquet`` (all zones) and writes thesis-ready
figures (300 dpi PNG) to ``reports/figures/`` plus ``reports/eda_summary.md``:

1. ``fig_heatmap_hour_weekday.png``: mean occupancy by hour of day x weekday;
2. ``fig_hourly_day_type.png``: mean occupancy by hour, weekdays vs Saturday vs Sunday;
3. ``fig_zone_mean.png``: mean occupancy per zone, sorted;
4. ``fig_coverage_zone_day.png``: daily sensor coverage per zone over time.

Figures 1-2 use the zones kept for modelling (``features.exclude_areas`` removed);
figures 3-4 show every zone and mark the excluded ones. Means are averages of the
zone-hour occupancy rates (rows with a NaN rate, i.e. low coverage, are ignored).

Run: ``python -m src.eda``
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.load import load_config  # noqa: E402

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DPI = 300
RATE = "occupancy_rate"


def modelled(occ: pd.DataFrame, exclude: list[str]) -> pd.DataFrame:
    return occ[~occ["AreaName"].isin(exclude)]


def hour_weekday_table(occ: pd.DataFrame) -> pd.DataFrame:
    """Mean rate, rows = hour 0-23, columns = Mon..Sun."""
    ws = occ["window_start"]
    t = occ.groupby([ws.dt.hour.rename("hour"), ws.dt.dayofweek.rename("dow")])[RATE].mean().unstack()
    t = t.reindex(index=range(24), columns=range(7))
    t.columns = DAYS
    return t


DAY_TYPES = ["Weekday", "Saturday", "Sunday"]


def hourly_by_day_type(occ: pd.DataFrame) -> pd.DataFrame:
    """Mean rate by hour for Mon-Fri, Saturday and Sunday (columns DAY_TYPES)."""
    ws = occ["window_start"]
    dow = ws.dt.dayofweek
    kind = np.select([dow == 5, dow == 6], ["Saturday", "Sunday"], "Weekday")
    t = occ.groupby([ws.dt.hour.rename("hour"), pd.Series(kind, index=occ.index, name="kind")])[RATE].mean()
    return t.unstack().reindex(index=range(24), columns=DAY_TYPES)


def zone_table(occ: pd.DataFrame, exclude: list[str]) -> pd.DataFrame:
    """Per zone: bays, mean rate, median coverage, share of rows with a rate; sorted by mean rate."""
    t = occ.groupby("AreaName").agg(
        bays=("bays_in_area", "first"),
        mean_rate=(RATE, "mean"),
        median_coverage=("coverage", "median"),
        rows_with_rate=(RATE, lambda s: s.notna().mean()),
    )
    t["excluded"] = t.index.isin(exclude)
    return t.sort_values("mean_rate", ascending=False)


def coverage_by_day(occ: pd.DataFrame) -> pd.DataFrame:
    """Mean daily coverage, rows = zones (fewest bays first), columns = dates."""
    t = occ.groupby(["AreaName", occ["window_start"].dt.normalize().rename("date")])["coverage"].mean().unstack()
    order = occ.groupby("AreaName")["bays_in_area"].first().sort_values(kind="stable").index
    return t.loc[order]


def _save(fig: plt.Figure, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def plot_heatmap(t: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.5, 6))
    im = ax.imshow(t.to_numpy(), aspect="auto", cmap="viridis", vmin=0, vmax=100)
    ax.set_xticks(range(7), t.columns)
    ax.set_yticks(range(0, 24, 2), [f"{h:02d}:00" for h in range(0, 24, 2)])
    ax.set_xlabel("Day of week")
    ax.set_ylabel("Hour of day (window start)")
    for (i, j), v in np.ndenumerate(t.to_numpy()):
        if not np.isnan(v):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6,
                    color="white" if v < 55 else "black")
    fig.colorbar(im, ax=ax, label="Mean occupancy rate (%)")
    return _save(fig, path)


def plot_hourly(t: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    for col, style in (("Weekday", "-o"), ("Saturday", "--s"), ("Sunday", ":^")):
        ax.plot(t.index, t[col], style, markersize=3, label=col)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlim(-0.5, 23.5)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Hour of day (window start)")
    ax.set_ylabel("Mean occupancy rate (%)")
    ax.grid(alpha=0.3)
    ax.legend()
    return _save(fig, path)


def plot_zones(t: pd.DataFrame, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.5, 7))
    colors = np.where(t["excluded"], "lightgrey", "tab:blue")
    y = np.arange(len(t))
    ax.barh(y, t["mean_rate"], color=colors, edgecolor=np.where(t["excluded"], "grey", "none"),
            hatch=None)
    labels = [f"{a} ({b:.0f})" + (" *" if e else "") for a, b, e in zip(t.index, t["bays"], t["excluded"])]
    ax.set_yticks(y, labels, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Mean occupancy rate (%), March–May 2019")
    ax.grid(axis="x", alpha=0.3)
    ax.set_title("Zone (bays); * = excluded from modelling", fontsize=8, loc="left")
    return _save(fig, path)


def plot_coverage(t: pd.DataFrame, exclude: list[str], path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 7))
    im = ax.imshow(t.to_numpy(), aspect="auto", cmap="magma", vmin=0, vmax=1, interpolation="nearest")
    ax.set_yticks(range(len(t)), [f"{a} *" if a in exclude else a for a in t.index], fontsize=7)
    dates = pd.DatetimeIndex(t.columns)
    ticks = [i for i, d in enumerate(dates) if d.day in (1, 15)]
    ax.set_xticks(ticks, [dates[i].strftime("%d %b") for i in ticks], fontsize=7)
    ax.set_xlabel("Date (2019)")
    ax.set_title("Zones sorted by number of bays (fewest at top); * = excluded from modelling",
                 fontsize=8, loc="left")
    fig.colorbar(im, ax=ax, label="Mean daily coverage")
    return _save(fig, path)


def summary_markdown(hw: pd.DataFrame, hourly: pd.DataFrame, zones: pd.DataFrame,
                     exclude: list[str], n_rows: int) -> str:
    peak = hw.stack().idxmax()
    low = hw.stack().idxmin()
    kept = zones[~zones["excluded"]]
    wk, sa, su = hourly["Weekday"], hourly["Saturday"], hourly["Sunday"]
    lines = [
        "# T5 exploratory data analysis", "",
        f"Source: `data/shared/occupancy.parquet` ({n_rows:,} zone-hours). Figures 1-2 use the "
        f"{len(kept)} modelled zones; figures 3-4 show all {len(zones)} zones "
        f"(excluded: {', '.join(exclude) or 'none'}).", "",
        "## Figures", "",
        "1. `reports/figures/fig_heatmap_hour_weekday.png`: mean occupancy by hour x weekday",
        "2. `reports/figures/fig_hourly_day_type.png`: mean occupancy by hour, weekdays vs Saturday vs Sunday",
        "3. `reports/figures/fig_zone_mean.png`: mean occupancy per zone",
        "4. `reports/figures/fig_coverage_zone_day.png`: daily coverage per zone", "",
        "## Findings", "",
        f"- Highest cell: {peak[1]} {peak[0]:02d}:00 ({hw.loc[peak]:.1f}%); lowest: {low[1]} {low[0]:02d}:00 "
        f"({hw.loc[low]:.1f}%).",
        f"- Weekdays: minimum {wk.min():.1f}% at {int(wk.idxmin()):02d}:00, maximum {wk.max():.1f}% at "
        f"{int(wk.idxmax()):02d}:00. Saturday: maximum {sa.max():.1f}% at {int(sa.idxmax()):02d}:00. "
        f"Sunday: maximum {su.max():.1f}% at {int(su.idxmax()):02d}:00.",
        *[f"- {n} minus weekday: 10:00-16:00 average {(s.loc[10:16] - wk.loc[10:16]).mean():+.1f} points; "
          f"18:00-22:00 average {(s.loc[18:22] - wk.loc[18:22]).mean():+.1f} points."
          for n, s in (("Saturday", sa), ("Sunday", su))],
        f"- Modelled zones: mean rate from {kept['mean_rate'].min():.1f}% ({kept['mean_rate'].idxmin()}) to "
        f"{kept['mean_rate'].max():.1f}% ({kept['mean_rate'].idxmax()}); median coverage "
        f"{kept['median_coverage'].min():.2f}-{kept['median_coverage'].max():.2f}.",
    ]
    for a in exclude:
        if a in zones.index:
            r = zones.loc[a]
            lines.append(f"- Excluded {a}: {r['bays']:.0f} bays, median coverage {r['median_coverage']:.2f}, "
                         f"rate present in {r['rows_with_rate']:.0%} of windows.")
    lines += ["", "## Mean occupancy by hour (%)", "", "| Hour | Weekday | Saturday | Sunday |", "|---:|---:|---:|---:|"]
    lines += [f"| {h:02d}:00 | {r.Weekday:.1f} | {r.Saturday:.1f} | {r.Sunday:.1f} |" for h, r in hourly.iterrows()]
    return "\n".join(lines) + "\n"


def run(cfg: dict, out_dir: str | Path = "reports/figures", report: str | Path = "reports/eda_summary.md") -> list[Path]:
    occ = pd.read_parquet(cfg.get("features", {}).get("input", "data/shared/occupancy.parquet"))
    exclude = list(cfg.get("features", {}).get("exclude_areas") or [])
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    kept = modelled(occ, exclude)
    hw, hourly = hour_weekday_table(kept), hourly_by_day_type(kept)
    zones, cov = zone_table(occ, exclude), coverage_by_day(occ)
    paths = [
        plot_heatmap(hw, out / "fig_heatmap_hour_weekday.png"),
        plot_hourly(hourly, out / "fig_hourly_day_type.png"),
        plot_zones(zones, out / "fig_zone_mean.png"),
        plot_coverage(cov, exclude, out / "fig_coverage_zone_day.png"),
    ]
    Path(report).parent.mkdir(parents=True, exist_ok=True)
    Path(report).write_text(summary_markdown(hw, hourly, zones, exclude, len(occ)), encoding="utf-8")
    print(Path(report).read_text(encoding="utf-8"))
    print("Saved", ", ".join(str(p) for p in paths))
    return paths


if __name__ == "__main__":
    run(load_config())
