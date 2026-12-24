import math

import pandas as pd
import pytest

from tools import data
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


# ---- 时间窗口与画图（D2、D6 要看 2021–2024 和 2024-08 的历史数据）----

def _series() -> pd.Series:
    idx = pd.to_datetime(["2024-07-30", "2024-07-31", "2024-08-01", "2024-08-02", "2024-08-05"])
    return pd.Series([152.0, float("nan"), 149.0, 146.5, 144.0], index=idx, name="DEXJPUS")


def test_window_is_inclusive_and_drops_missing():
    s = data.window(_series(), pd.Timestamp("2024-07-31"), pd.Timestamp("2024-08-02"))
    assert list(s.index.strftime("%Y-%m-%d")) == ["2024-08-01", "2024-08-02"]


def test_window_without_bounds_keeps_old_behaviour():
    assert len(data.window(_series())) == 4


def test_plot_writes_png_and_ignores_marks_outside_range(tmp_path):
    out = data.plot(_series().dropna(), tmp_path / "sub" / "x.png",
                    marks=[pd.Timestamp("2024-08-02"), pd.Timestamp("2030-01-01")])
    assert out.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_main_window_and_plot(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(data, "fred", lambda name: _series())
    png = tmp_path / "jpy.png"
    rc = data.main(["DEXJPUS", "--start", "2024-08-01", "--end", "2024-08-05",
                    "--plot", str(png), "--mark", "2024-07-31,2024-08-05"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "2024-08-05" in out and "2024-07-30" not in out
    assert png.exists() and str(png) in out


def test_main_empty_window_fails_loudly(monkeypatch, capsys):
    monkeypatch.setattr(data, "fred", lambda name: _series())
    assert data.main(["DEXJPUS", "--start", "2020-01-01", "--end", "2020-12-31"]) == 1
    assert "没有数据" in capsys.readouterr().err


def test_main_rejects_bad_date():
    with pytest.raises(SystemExit):
        data.main(["DEXJPUS", "--start", "not-a-date"])


def test_cache_is_kept_separately_for_non_default_period(monkeypatch, tmp_path):
    """默认 5 年缓存新鲜时，要 10 年的调用不能静默拿到 5 年数据。"""
    monkeypatch.setattr(data, "CACHE_DIR", tmp_path)
    (tmp_path / "yf_GC_F.csv").write_text("date,GC=F\n2021-12-20,1800\n", encoding="utf-8")
    (tmp_path / "yf_GC_F_10y.csv").write_text("date,GC=F\n2016-12-23,1130\n2021-12-20,1800\n", encoding="utf-8")
    assert len(data.yf_close("GC=F")) == 1
    long = data.yf_close("GC=F", period="10y")
    assert str(long.index[0].date()) == "2016-12-23" and long.name == "GC=F"


def test_ohlc_cache_is_read_back_with_all_four_columns(monkeypatch, tmp_path):
    monkeypatch.setattr(data, "CACHE_DIR", tmp_path)
    (tmp_path / "yfohlc_SPY.csv").write_text("date,Open,High,Low,Close\n2026-12-17,1,3,0.5,2\n2026-12-18,2,4,1,3\n", encoding="utf-8")
    d = data.yf_ohlc("SPY")
    assert list(d.columns) == ["Open", "High", "Low", "Close"] and d.iloc[-1]["High"] == 4
    assert str(d.index[-1].date()) == "2026-12-18"
