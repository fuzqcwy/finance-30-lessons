"""tools.risk 集成测试：ATR、仓位计算、相关性折算缩仓、熔断校验、交易统计与 Brier 分数。"""

import numpy as np
import pandas as pd
import pytest

from tools import risk


def test_atr_and_close_proxy():
    idx = pd.bdate_range("2024-01-02", periods=20)
    close = pd.Series([100 + i * 1.0 for i in range(20)], index=idx)
    high = close + 2.0
    low = close - 2.0
    atr_val = risk.atr(high, low, close, period=14)
    assert atr_val.dropna().iloc[-1] == pytest.approx(4.0)

    proxy = risk.atr_from_close(close, period=14)
    assert proxy.dropna().iloc[-1] == pytest.approx(1.0)


def test_position_size_and_r_multiple():
    res = risk.position_size(account=10_000, risk_pct=0.01, entry=100.0, stop=95.0, risk_budget_mult=0.7)
    # 风险金额 = 10000 * 0.01 * 0.7 = 70；止损距离 = 5；股数 = 14
    assert res["risk_amount"] == pytest.approx(70.0)
    assert res["stop_distance"] == pytest.approx(5.0)
    assert res["units"] == pytest.approx(14.0)
    assert res["notional"] == pytest.approx(1_400.0)

    assert risk.r_multiple(entry=100.0, stop=95.0, exit_price=110.0, direction="long") == pytest.approx(2.0)
    assert risk.r_multiple(entry=100.0, stop=105.0, exit_price=90.0, direction="short") == pytest.approx(2.0)


def test_position_size_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        risk.position_size(account=10_000, risk_pct=0.01, entry=100.0, stop=100.0)
    with pytest.raises(ValueError):
        risk.position_size(account=-100, risk_pct=0.01, entry=100.0, stop=95.0)


def test_effective_portfolio_risk_converges_when_correlation_rises():
    # 三个各 1R 的仓位：不相关时总风险 sqrt(3) ≈ 1.732R；完全相关时 = 3.0R
    r_zero = risk.effective_portfolio_risk([1.0, 1.0, 1.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    r_one = risk.effective_portfolio_risk([1.0, 1.0, 1.0], [[1, 1, 1], [1, 1, 1], [1, 1, 1]])
    assert r_zero == pytest.approx(3.0 ** 0.5)
    assert r_one == pytest.approx(3.0)


def test_correlation_adjusted_units_scales_down_under_high_correlation():
    base = risk.correlation_adjusted_units(
        account=100_000, risk_pct=0.01, entry=500.0, stop=480.0,
        existing_risks=[], corrs_with_existing=[], max_portfolio_risk_pct=0.03, macro_mult=1.0,
    )
    low_corr = risk.correlation_adjusted_units(
        account=100_000, risk_pct=0.01, entry=500.0, stop=480.0,
        existing_risks=[0.01, 0.01], corrs_with_existing=[0.1, 0.1], max_portfolio_risk_pct=0.03, macro_mult=1.0,
    )
    high_corr = risk.correlation_adjusted_units(
        account=100_000, risk_pct=0.01, entry=500.0, stop=480.0,
        existing_risks=[0.01, 0.01], corrs_with_existing=[0.9, 0.9], max_portfolio_risk_pct=0.03, macro_mult=1.0,
    )
    assert base["units"] > low_corr["units"] > high_corr["units"] > 0
    assert high_corr["corr_scale"] < 0.4
    assert high_corr["post_effective_risk_pct"] <= 0.03 + 1e-9

    # 已达组合风险上限时，新开仓被硬性压回 0
    capped = risk.correlation_adjusted_units(
        account=100_000, risk_pct=0.01, entry=500.0, stop=480.0,
        existing_risks=[0.015, 0.015], corrs_with_existing=[1.0, 1.0], max_portfolio_risk_pct=0.03, macro_mult=1.0,
    )
    assert capped["units"] == pytest.approx(0.0)


def test_circuit_breaker_and_trade_stats_and_brier(tmp_path):
    ok = risk.check_circuit_breaker(daily_r=-1.0, weekly_r=-2.0)
    assert ok["halted"] is False

    tripped = risk.check_circuit_breaker(daily_r=-2.2, weekly_r=-3.0)
    assert tripped["halted"] is True
    assert "单日" in str(tripped["reason"])

    trades = pd.DataFrame([
        {"r_multiple": 2.0, "followed_plan": "yes"},
        {"r_multiple": -1.0, "followed_plan": "yes"},
        {"r_multiple": -1.0, "followed_plan": "no"},
        {"r_multiple": 1.5, "followed_plan": "yes"},
    ])
    st = risk.trade_stats(trades)
    assert st["count"] == 4
    assert st["win_rate"] == pytest.approx(0.5)
    assert st["expectancy_r"] == pytest.approx(0.375)
    assert st["max_consecutive_losses"] == 2
    assert st["violation_count"] == 1
    assert st["compliance_rate"] == pytest.approx(0.75)

    assert risk.brier_score([0.8, 0.2], [1, 0]) == pytest.approx(0.04)


def test_risk_cli_end_to_end(tmp_path, capsys):
    rc1 = risk.main([
        "size", "--account", "100000", "--risk-pct", "0.01", "--entry", "500", "--stop", "480",
        "--macro-mult", "0.7", "--existing", "0.01,0.01", "--corrs", "0.85,0.8",
    ])
    out1 = capsys.readouterr().out
    assert rc1 == 0 and "相关性折算" in out1

    rc2 = risk.main(["breaker", "--daily-r", "-2.5", "--weekly-r", "-4.0"])
    out2 = capsys.readouterr().out
    assert rc2 == 0 and "触发熔断" in out2

    csv_path = tmp_path / "trades.csv"
    pd.DataFrame([
        {"date": "2026-01-02", "r_multiple": 1.8, "followed_plan": "yes"},
        {"date": "2026-01-05", "r_multiple": -1.0, "followed_plan": "yes"},
    ]).to_csv(csv_path, index=False)
    rc3 = risk.main(["stats", "--trades", str(csv_path)])
    out3 = capsys.readouterr().out
    assert rc3 == 0 and "期望值" in out3

    rc4 = risk.main(["brier", "--pairs", "0.7:1,0.3:0"])
    out4 = capsys.readouterr().out
    assert rc4 == 0 and "0.0900" in out4


def test_size_reports_plain_sum_and_three_positions_never_reach_the_cap():
    """三个标的、每笔不超过 1%：就算完全同步，等效风险也碰不到 3% 上限，所以要另看「全部止损直接相加」。"""
    risks: list[float] = []
    for _ in range(3):
        res = risk.correlation_adjusted_units(100_000, .01, 100, 95, risks, [1.0] * len(risks))
        risks.append(res["final_risk_pct"])
    assert res["post_effective_risk_pct"] < .03 and res["final_risk_pct"] == pytest.approx(.01 / 3)
    assert res["all_stopped_pct"] == pytest.approx(sum(risks))


def test_breaker_unit_is_one_percent_of_the_account():
    """三笔都 −1 倍止损，按笔数是 −3；按净值的 1% 算只有 −1.34。"""
    assert risk.account_r([.007, .0038, .0026], [-1, -1, -1]) == pytest.approx(-1.34)
    with pytest.raises(ValueError):
        risk.account_r([.01], [-1, -1])


def test_trade_stats_counts_discipline_on_every_row_and_never_assumes_blank_is_ok():
    df = pd.DataFrame({"r_multiple": [1.0, -1.0, None, None], "followed_plan": ["yes", "no", "no", None]})
    st = risk.trade_stats(df)
    assert (st["count"], st["violation_count"], st["unfilled_count"]) == (2, 2, 1)  # 没有盈亏的违规也算，空白不算照做
    assert st["compliance_rate"] == pytest.approx(1 / 3)
    assert np.isnan(risk.trade_stats(pd.DataFrame({"r_multiple": [1.0]}))["compliance_rate"])


def test_calibration_lines_put_each_forecast_in_one_bucket():
    lines = risk.calibration_lines([(.3, 0), (.4, 1), (.6, 1), (.61, 0), (.9, 1)])
    assert [x.split("：")[1].split(" 条")[0] for x in lines] == ["1", "2", "2"]


def test_stats_cli_splits_by_mode(tmp_path, capsys):
    p = tmp_path / "t.csv"
    p.write_text("mode,r_multiple,followed_plan\nreplay_d23,1,yes\npaper,-1,\n")
    assert risk.main(["stats", "--trades", str(p)]) == 0
    out = capsys.readouterr().out
    assert "**replay_d23**" in out and "**paper**" in out and "没填 1 行" in out
