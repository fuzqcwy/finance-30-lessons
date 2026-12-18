import math

from tools.data import parse_fred_csv


def test_parse_fred_csv_new_header_and_missing_values():
    text = "observation_date,DGS30\n2026-01-02,4.80\n2026-01-05,.\n2026-01-06,4.85\n"
    s = parse_fred_csv(text, "DGS30")
    assert list(s.index.strftime("%Y-%m-%d")) == ["2026-01-02", "2026-01-05", "2026-01-06"]
    assert s.iloc[0] == 4.80
    assert math.isnan(s.iloc[1])


def test_parse_fred_csv_legacy_header():
    s = parse_fred_csv("DATE,DEXJPUS\n2024-08-05,141.7\n", "DEXJPUS")
    assert s.iloc[0] == 141.7
    assert s.name == "DEXJPUS"
