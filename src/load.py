"""FR-1: Load and inspect the raw parking sensor data.

The raw download is a zip containing one large CSV (~7.45 GB) plus a ``__MACOSX``
metadata entry, so ``pd.read_csv("file.zip")`` fails. This module opens the CSV
member inside the zip and streams it in chunks, so the file never needs unzipping.

Run: ``python -m src.load`` (writes reports/schema_summary.md).
"""
from __future__ import annotations

import time
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import yaml

TIME_FORMAT = "%m/%d/%Y %I:%M:%S %p"
TIME_COLUMNS = ("ArrivalTime", "DepartureTime")
BOOL_COLUMNS = ("InViolation", "VehiclePresent")


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge ``override`` into ``base`` (override wins)."""
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path: str | Path = "config.yaml") -> dict:
    """Read the shared YAML config, then apply ``config.local.yaml`` if present.

    ``config.local.yaml`` sits next to ``config.yaml``, is git-ignored, and holds
    per-machine settings (e.g. ``data.raw_zip``) so each team member can point to
    their own copy of the dataset.
    """
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    local = path.with_name("config.local.yaml")
    if local.exists():
        with open(local, encoding="utf-8") as f:
            cfg = _deep_merge(cfg, yaml.safe_load(f) or {})
    return cfg


def find_csv_member(zf: zipfile.ZipFile, member: str | None = None) -> str:
    """Return the CSV member name, ignoring macOS ``__MACOSX`` / ``._`` artefacts."""
    if member:
        return member
    names = [
        n for n in zf.namelist()
        if n.lower().endswith(".csv")
        and not n.startswith("__MACOSX/")
        and not Path(n).name.startswith("._")
    ]
    if len(names) != 1:
        raise ValueError(f"Expected exactly one CSV in zip, found: {names}")
    return names[0]


def iter_chunks(
    zip_path: str | Path,
    member: str | None = None,
    chunksize: int = 1_000_000,
    max_rows: int | None = None,
    usecols: list[str] | None = None,
) -> Iterator[pd.DataFrame]:
    """Yield raw DataFrame chunks (all columns as strings) streamed from the zip."""
    with zipfile.ZipFile(zip_path) as zf:
        name = find_csv_member(zf, member)
        with zf.open(name) as fh:
            reader = pd.read_csv(
                fh,
                encoding="utf-8-sig",  # file starts with a BOM
                dtype=str,
                keep_default_na=True,
                chunksize=chunksize,
                nrows=max_rows,
                usecols=usecols,
            )
            yield from reader


def parse_times(s: pd.Series) -> pd.Series:
    """Parse ``MM/DD/YYYY hh:mm:ss AM/PM`` strings (naive local time); bad values -> NaT."""
    return pd.to_datetime(s, format=TIME_FORMAT, errors="coerce")


def parse_duration(s: pd.Series) -> pd.Series:
    """Parse DurationMinutes. Values >= 1000 use a thousands separator ("1,440")."""
    return pd.to_numeric(s.str.replace(",", "", regex=False), errors="coerce").astype("Int32")


@dataclass
class SchemaSummary:
    """Accumulates FR-1 statistics across chunks without holding the data in memory."""

    columns: list[str] = field(default_factory=list)
    rows: int = 0
    nulls: dict[str, int] = field(default_factory=dict)
    examples: dict[str, str] = field(default_factory=dict)
    time_min: dict[str, pd.Timestamp] = field(default_factory=dict)
    time_max: dict[str, pd.Timestamp] = field(default_factory=dict)
    time_unparsed: dict[str, int] = field(default_factory=dict)
    bool_counts: dict[str, dict[str, int]] = field(default_factory=dict)
    duration_min: float | None = None
    duration_max: float | None = None
    duration_negative: int = 0
    departure_before_arrival: int = 0
    duplicate_rows_in_chunk: int = 0
    distinct: dict[str, set] = field(default_factory=dict)

    DISTINCT_COLS = ("DeviceId", "BayId", "StreetMarker", "AreaName", "StreetName")

    def update(self, chunk: pd.DataFrame) -> None:
        if not self.columns:
            self.columns = list(chunk.columns)
            self.nulls = {c: 0 for c in self.columns}
        self.rows += len(chunk)
        for c, n in chunk.isna().sum().items():
            self.nulls[c] += int(n)
        for c in self.columns:
            if c not in self.examples:
                nonnull = chunk[c].dropna()
                if len(nonnull):
                    self.examples[c] = str(nonnull.iloc[0])

        parsed = {}
        for c in TIME_COLUMNS:
            if c not in chunk:
                continue
            t = parse_times(chunk[c])
            parsed[c] = t
            self.time_unparsed[c] = self.time_unparsed.get(c, 0) + int(
                (t.isna() & chunk[c].notna()).sum()
            )
            lo, hi = t.min(), t.max()
            if pd.notna(lo):
                self.time_min[c] = min(self.time_min.get(c, lo), lo)
                self.time_max[c] = max(self.time_max.get(c, hi), hi)
        if len(parsed) == 2:
            self.departure_before_arrival += int(
                (parsed["DepartureTime"] < parsed["ArrivalTime"]).sum()
            )

        for c in BOOL_COLUMNS:
            if c in chunk:
                vc = chunk[c].fillna("<null>").str.lower().value_counts()
                d = self.bool_counts.setdefault(c, {})
                for k, v in vc.items():
                    d[k] = d.get(k, 0) + int(v)

        if "DurationMinutes" in chunk:
            dur = parse_duration(chunk["DurationMinutes"])
            if dur.notna().any():
                lo, hi = float(dur.min()), float(dur.max())
                self.duration_min = lo if self.duration_min is None else min(self.duration_min, lo)
                self.duration_max = hi if self.duration_max is None else max(self.duration_max, hi)
            self.duration_negative += int((dur < 0).sum())

        # Exact duplicates within a chunk (cross-chunk duplicates are handled in FR-2).
        self.duplicate_rows_in_chunk += int(chunk.duplicated().sum())

        for c in self.DISTINCT_COLS:
            if c in chunk:
                self.distinct.setdefault(c, set()).update(chunk[c].dropna().unique())

    def to_markdown(self, source: str, seconds: float) -> str:
        lines = [
            "# FR-1 Schema summary",
            "",
            f"- Source: `{source}`",
            f"- Rows: {self.rows:,}",
            f"- Columns: {len(self.columns)}",
            f"- Scan time: {seconds:.0f} s",
            "",
            "## Columns",
            "",
            "| Column | Nulls | Null % | Example |",
            "|---|---:|---:|---|",
        ]
        for c in self.columns:
            n = self.nulls[c]
            pct = 100 * n / self.rows if self.rows else 0
            lines.append(f"| {c} | {n:,} | {pct:.2f} | {self.examples.get(c, '')} |")
        lines += ["", "## Time range (naive local time)", ""]
        for c in TIME_COLUMNS:
            lines.append(
                f"- {c}: {self.time_min.get(c)} to {self.time_max.get(c)} "
                f"(unparseable: {self.time_unparsed.get(c, 0):,})"
            )
        lines.append(f"- Rows with DepartureTime < ArrivalTime: {self.departure_before_arrival:,}")
        lines += ["", "## DurationMinutes", ""]
        lines.append(f"- Min: {self.duration_min}, max: {self.duration_max}")
        lines.append(f"- Negative values: {self.duration_negative:,}")
        lines += ["", "## Boolean columns", ""]
        for c, d in self.bool_counts.items():
            parts = ", ".join(f"{k}: {v:,}" for k, v in sorted(d.items()))
            lines.append(f"- {c}: {parts}")
        lines += ["", "## Distinct values", ""]
        for c, s in self.distinct.items():
            lines.append(f"- {c}: {len(s):,}")
        if "AreaName" in self.distinct:
            lines.append(f"- AreaName values: {', '.join(sorted(self.distinct['AreaName']))}")
        lines += ["", f"- Exact duplicate rows (within chunks): {self.duplicate_rows_in_chunk:,}", ""]
        return "\n".join(lines)


def inspect(cfg: dict) -> SchemaSummary:
    """Stream the raw file once, print and save the FR-1 schema summary."""
    d = cfg["data"]
    max_rows = cfg.get("inspect", {}).get("max_rows")
    summary = SchemaSummary()
    t0 = time.perf_counter()
    for i, chunk in enumerate(
        iter_chunks(d["raw_zip"], d.get("raw_member"), d.get("chunksize", 1_000_000), max_rows)
    ):
        summary.update(chunk)
        print(f"chunk {i + 1}: {summary.rows:,} rows read", flush=True)
    seconds = time.perf_counter() - t0
    md = summary.to_markdown(Path(d["raw_zip"]).name, seconds)
    out = Path(cfg.get("inspect", {}).get("report_path", "reports/schema_summary.md"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(md)
    print(f"Saved {out}")
    return summary


if __name__ == "__main__":
    inspect(load_config())
