"""FR-2 (clean) and FR-3 (select scope).

Step 1, ``extract``: stream the raw zip once, keep only the needed columns with
compact dtypes, keep rows whose status period overlaps the configured date range
and areas, and write them to Parquet. While streaming it also profiles the whole
file for the questions that decide the cleaning rules (999-minute values, the
"All" area, DurationMinutes vs. timestamps).

Run: ``python -m src.clean extract``
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.load import iter_chunks, load_config, parse_duration, parse_times

KEEP_COLUMNS = [
    "DeviceId", "ArrivalTime", "DepartureTime", "DurationMinutes", "StreetMarker",
    "AreaName", "StreetId", "StreetName", "BayId", "InViolation", "VehiclePresent",
]


def typed(chunk: pd.DataFrame) -> pd.DataFrame:
    """Convert a raw string chunk to compact dtypes. Bad numbers/times become NA/NaT."""
    out = pd.DataFrame(index=chunk.index)
    out["DeviceId"] = pd.to_numeric(chunk["DeviceId"], errors="coerce").astype("Int32")
    out["BayId"] = pd.to_numeric(chunk["BayId"], errors="coerce").astype("Int32")
    out["StreetId"] = pd.to_numeric(chunk["StreetId"], errors="coerce").astype("Int32")
    out["StreetMarker"] = chunk["StreetMarker"]
    out["AreaName"] = chunk["AreaName"]
    out["StreetName"] = chunk["StreetName"]
    out["ArrivalTime"] = parse_times(chunk["ArrivalTime"])
    out["DepartureTime"] = parse_times(chunk["DepartureTime"])
    out["DurationMinutes"] = parse_duration(chunk["DurationMinutes"])
    for c in ("InViolation", "VehiclePresent"):
        out[c] = chunk[c].str.lower().map({"true": True, "false": False}).astype("boolean")
    return out


def scope_mask(df: pd.DataFrame, start: pd.Timestamp, end_exclusive: pd.Timestamp,
               areas: list[str] | None = None) -> pd.Series:
    """Rows whose [ArrivalTime, DepartureTime] overlaps [start, end_exclusive).

    Reversed periods (departure before arrival) are kept if either endpoint falls in
    range so that cleaning can count and drop them explicitly.
    """
    a, d = df["ArrivalTime"], df["DepartureTime"]
    lo, hi = a.where(a <= d, d), d.where(a <= d, a)
    m = (lo < end_exclusive) & (hi >= start)
    if areas:
        m &= df["AreaName"].isin(areas)
    return m.fillna(False)


@dataclass
class Profile:
    """Whole-file statistics that decide the cleaning rules."""

    rows: int = 0
    in_scope: int = 0
    dur_max: int = 0
    dur_ge_1000: int = 0                               # values written with a thousands separator
    dur_na: int = 0
    dur_999: int = 0
    dur_999_diff: list = field(default_factory=list)  # sample of timestamp diffs when DurationMinutes == 999
    dur_ge_999_by_ts: int = 0                          # timestamp diff >= 999 minutes
    dur_mismatch_gt1: int = 0                          # |DurationMinutes - timestamp diff| > 1 minute (excl. 999)
    zero_length: int = 0
    all_rows: int = 0
    all_bays: set = field(default_factory=set)
    all_streets: dict = field(default_factory=dict)
    all_vp_true: int = 0
    bay_areas: dict = field(default_factory=dict)      # BayId -> set of AreaName (to see if "All" bays also appear elsewhere)

    def update(self, df: pd.DataFrame) -> None:
        self.rows += len(df)
        diff = (df["DepartureTime"] - df["ArrivalTime"]).dt.total_seconds() / 60
        is999 = df["DurationMinutes"] == 999
        dm = df["DurationMinutes"].max()
        if pd.notna(dm):
            self.dur_max = max(self.dur_max, int(dm))
        self.dur_ge_1000 += int((df["DurationMinutes"] >= 1000).sum())
        self.dur_na += int(df["DurationMinutes"].isna().sum())
        self.dur_999 += int(is999.sum())
        if len(self.dur_999_diff) < 5000:
            self.dur_999_diff.extend(diff[is999.fillna(False)].dropna().head(5000 - len(self.dur_999_diff)).tolist())
        self.dur_ge_999_by_ts += int((diff >= 999).sum())
        self.dur_mismatch_gt1 += int(((df["DurationMinutes"] - diff).abs() > 1).fillna(False).sum())
        self.zero_length += int((diff == 0).sum())
        isall = df["AreaName"] == "All"
        if isall.any():
            sub = df[isall.fillna(False)]
            self.all_rows += len(sub)
            self.all_bays.update(sub["BayId"].dropna().unique().tolist())
            for s, n in sub["StreetName"].value_counts().items():
                self.all_streets[s] = self.all_streets.get(s, 0) + int(n)
            self.all_vp_true += int(sub["VehiclePresent"].sum())
        pairs = df[["BayId", "AreaName"]].dropna().drop_duplicates()
        for b, a in pairs.itertuples(index=False):
            self.bay_areas.setdefault(int(b), set()).add(a)

    def to_markdown(self) -> str:
        s = pd.Series(self.dur_999_diff, dtype="float64")
        multi = {b: sorted(a) for b, a in self.bay_areas.items() if len(a) > 1}
        all_elsewhere = sum(1 for b in self.all_bays if len(self.bay_areas.get(int(b), ())) > 1)
        top_streets = sorted(self.all_streets.items(), key=lambda kv: -kv[1])[:10]
        lines = [
            "# FR-2 profile (whole file)", "",
            f"- Rows: {self.rows:,}; in scope: {self.in_scope:,}",
            f"- Zero-length periods (departure == arrival): {self.zero_length:,}", "",
            "## DurationMinutes", "",
            f"- Max: {self.dur_max:,}; values >= 1000 (thousands separator in source): {self.dur_ge_1000:,}; unparseable: {self.dur_na:,}",
            f"- Rows with DurationMinutes == 999: {self.dur_999:,}",
            f"- Rows whose timestamp difference is >= 999 min: {self.dur_ge_999_by_ts:,}",
        ]
        if len(s):
            lines.append(
                f"- Timestamp difference for 999 rows (sample n={len(s):,}): min {s.min():.1f}, "
                f"median {s.median():.1f}, max {s.max():.1f} min"
            )
        lines += [
            f"- Rows where |DurationMinutes - timestamp diff| > 1 min: {self.dur_mismatch_gt1:,}", "",
            '## AreaName = "All"', "",
            f"- Rows: {self.all_rows:,}; VehiclePresent true: {self.all_vp_true:,}",
            f"- Distinct bays: {len(self.all_bays):,}; of these also recorded under another area: {all_elsewhere:,}",
            "- Top streets: " + ", ".join(f"{k} ({v:,})" for k, v in top_streets), "",
            "## Bays recorded under more than one AreaName", "",
            f"- Count: {len(multi):,}",
        ]
        for b, a in list(multi.items())[:15]:
            lines.append(f"  - Bay {b}: {', '.join(a)}")
        return "\n".join(lines) + "\n"


def extract(cfg: dict) -> Path:
    """Stream the raw file, profile it, and write the in-scope rows to Parquet."""
    d, sc = cfg["data"], cfg["scope"]
    start = pd.Timestamp(sc["start"])
    end_exclusive = pd.Timestamp(sc["end"]) + pd.Timedelta(days=1)
    out = Path(d["processed_dir"]) / "scope_raw.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    chunksize = cfg.get("clean", {}).get("chunksize", 250_000)

    prof = Profile()
    writer = None
    t0 = time.perf_counter()
    try:
        for i, raw in enumerate(iter_chunks(d["raw_zip"], d.get("raw_member"), chunksize, usecols=KEEP_COLUMNS)):
            df = typed(raw)
            del raw
            prof.update(df)
            keep = df[scope_mask(df, start, end_exclusive, sc.get("areas") or None)]
            prof.in_scope += len(keep)
            if len(keep):
                table = pa.Table.from_pandas(keep, preserve_index=False)
                if writer is None:
                    writer = pq.ParquetWriter(out, table.schema, compression="zstd")
                writer.write_table(table)
            if (i + 1) % 20 == 0:
                print(f"{prof.rows:,} rows read, {prof.in_scope:,} in scope, "
                      f"{time.perf_counter() - t0:.0f} s", flush=True)
    finally:
        if writer is not None:
            writer.close()

    report = Path("reports/clean_profile.md")
    report.write_text(prof.to_markdown(), encoding="utf-8")
    print(prof.to_markdown())
    print(f"Saved {out} and {report} in {time.perf_counter() - t0:.0f} s")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "extract"
    if cmd == "extract":
        extract(load_config())
    else:
        raise SystemExit(f"Unknown command: {cmd}")
