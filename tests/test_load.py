"""Tests for FR-1 loading (src/load.py) using a small synthetic zip."""
import zipfile

import pandas as pd
import pytest

from src.load import SchemaSummary, find_csv_member, iter_chunks, parse_times

HEADER = "DeviceId,ArrivalTime,DepartureTime,DurationMinutes,AreaName,BayId,InViolation,VehiclePresent"
ROWS = [
    "1,11/03/2019 03:00:56 AM,11/03/2019 03:07:26 AM,7,Windsor,10,false,true",
    "2,04/16/2019 02:14:47 PM,04/16/2019 02:15:23 PM,1,Banks,11,false,false",
    "2,04/16/2019 02:14:47 PM,04/16/2019 02:15:23 PM,1,Banks,11,false,false",
    "3,bad,04/16/2019 01:00:00 PM,-5,,12,true,true",
]


@pytest.fixture
def sample_zip(tmp_path):
    p = tmp_path / "data.zip"
    with zipfile.ZipFile(p, "w") as zf:
        zf.writestr("data.csv", "\ufeff" + HEADER + "\n" + "\n".join(ROWS) + "\n")
        zf.writestr("__MACOSX/._data.csv", "junk")
    return p


def test_find_csv_member_ignores_macosx(sample_zip):
    with zipfile.ZipFile(sample_zip) as zf:
        assert find_csv_member(zf) == "data.csv"


def test_iter_chunks_strips_bom_and_streams(sample_zip):
    chunks = list(iter_chunks(sample_zip, chunksize=2))
    assert [len(c) for c in chunks] == [2, 2]
    assert chunks[0].columns[0] == "DeviceId"  # BOM removed


def test_max_rows(sample_zip):
    assert sum(len(c) for c in iter_chunks(sample_zip, max_rows=3)) == 3


def test_parse_times_12h_month_first():
    t = parse_times(pd.Series(["11/03/2019 03:00:56 PM", "nonsense"]))
    assert t.iloc[0] == pd.Timestamp("2019-11-03 15:00:56")
    assert pd.isna(t.iloc[1])


def test_schema_summary(sample_zip):
    s = SchemaSummary()
    for c in iter_chunks(sample_zip, chunksize=10):
        s.update(c)
    assert s.rows == 4
    assert s.nulls["AreaName"] == 1
    assert s.time_unparsed["ArrivalTime"] == 1
    assert s.duration_negative == 1
    assert s.duplicate_rows_in_chunk == 1
    assert s.bool_counts["VehiclePresent"] == {"true": 2, "false": 2}
    assert s.time_min["ArrivalTime"] == pd.Timestamp("2019-04-16 14:14:47")
    assert len(s.distinct["AreaName"]) == 2
    assert "| AreaName | 1 |" in s.to_markdown("x.zip", 0)
