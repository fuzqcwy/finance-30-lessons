"""tools.replay 集成测试：严格截断未来数据（--as-of）、盲测快照与交易结算。"""

import numpy as np
import pandas as pd
import pytest

from tools import replay


def _make_replay_csvs(tmp_path):
    dates = pd.bdate_range("2024-05-01", "2024-09-30")
    n = len(dates)
    rng = np.random.default_rng(99)
    # 构造 2024-08-05 出现剧烈下跌的行情，验证 as-of 2024-07-31 看不到 8 月暴跌
    spx = pd.Series(5300.0 + np.cumsum(rng.normal(2.0, 20.0, size=n)), index=dates, name="^GSPC")
    gold = pd.Series(2350.0 + np.cumsum(rng.normal(1.0, 10.0, size=n)), index=dates, name="GC=F")
    jpy = pd.Series(156.0 + np.cumsum(rng.normal(0.0, 0.4, size=n)), index=dates, name="DEXJPUS")

    # 8 月初人为制造暴跌与日元飙升
    crash_mask = dates >= pd.Timestamp("2024-08-01")
    spx.loc[crash_mask] -= 400.0
    jpy.loc[crash_mask] -= 12.0

    spx.to_csv(tmp_path / "yf__GSPC.csv", index_label="date")
    gold.to_csv(tmp_path / "yf_GC_F.csv", index_label="date")
    jpy.to_csv(tmp_path / "fred_DEXJPUS.csv", index_label="observation_date")
    return spx, gold, jpy


def test_slice_as_of_strictly_blocks_future_data():
    dates = pd.bdate_range("2024-07-25", "2024-08-10")
    s = pd.Series(range(len(dates)), index=dates, name="TEST")
    sliced = replay.slice_as_of(s, "2024-07-31")
    assert sliced.index.max() <= pd.Timestamp("2024-07-31")
    assert len(sliced) == 5


def test_build_snapshot_never_leaks_post_cutoff_crash(tmp_path):
    spx, gold, jpy = _make_replay_csvs(tmp_path)
    snap = replay.build_snapshot({"^GSPC": spx, "GC=F": gold, "DEXJPUS": jpy}, as_of="2024-07-31", lookback_days=30)

    assert snap["as_of"] == "2024-07-31"
    for name, info in snap["series"].items():
        assert pd.Timestamp(info["last_date"]) <= pd.Timestamp("2024-07-31"), name
    assert snap["series"]["^GSPC"]["last_value"] == pytest.approx(spx.loc["2024-07-31"])
    assert "^GSPC" in snap["correlations"]


def test_settle_decision_triggers_stop_loss_during_path():
    dates = pd.to_datetime(["2024-07-31", "2024-08-01", "2024-08-02", "2024-08-05", "2024-08-09"])
    # 07-31 入场 100，止损 3%（97）；08-05 跌到 92 触发止损，即使 08-09 反弹到 105 也已出局
    s = pd.Series([100.0, 99.0, 98.0, 92.0, 105.0], index=dates, name="^GSPC")
    res = replay.settle_decision(
        s, entry_date="2024-07-31", exit_date="2024-08-09",
        direction="long", stop_pct=0.03, risk_pct=0.01, account=100_000.0, fee_bps=0.0,
    )
    assert res["exit_reason"] == "stop_loss"
    assert res["exit_date"] == "2024-08-05"
    # 跳空跌穿止损价（92 < 97），按实际成交价 92 结算，反映真实跳空滑点风险！
    assert res["exit_price"] == pytest.approx(92.0)
    assert res["r_multiple"] < -2.0


def test_score_replay_session():
    trades = [{"r_multiple": 1.5}, {"r_multiple": -1.0}, {"r_multiple": 2.0}]
    preds = [(0.8, 1), (0.6, 0)]
    summary = replay.score_replay_session(trades, preds)
    assert summary["trades"] == 3
    assert summary["total_r"] == pytest.approx(2.5)
    assert summary["brier_score"] == pytest.approx((0.04 + 0.36) / 2)


def test_replay_cli_end_to_end(tmp_path, capsys):
    _make_replay_csvs(tmp_path)

    rc0 = replay.main(["--list-scenarios"])
    out0 = capsys.readouterr().out
    assert rc0 == 0 and "2024-yen-carry" in out0

    rc1 = replay.main([
        "--as-of", "2024-07-31",
        "--assets", "^GSPC,GC=F",
        "--macro", "DEXJPUS",
        "--csv-dir", str(tmp_path),
    ])
    out1 = capsys.readouterr().out
    assert rc1 == 0
    assert "2024-07-31" in out1
    assert "2024-08-05" not in out1  # 严禁泄漏未来日期

    rc2 = replay.main([
        "--settle",
        "--asset", "^GSPC",
        "--entry", "2024-07-31",
        "--exit", "2024-08-09",
        "--direction", "long",
        "--stop-pct", "0.03",
        "--csv-dir", str(tmp_path),
    ])
    out2 = capsys.readouterr().out
    assert rc2 == 0 and "R 倍数" in out2
