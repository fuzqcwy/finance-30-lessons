"""tools.pricing 集成测试：债券久期、DCF 敏感度、预期差、滚动相关性与宏观评分。"""

import numpy as np
import pandas as pd
import pytest

from tools import pricing


def test_bond_price_at_par_and_inverse_rate_relationship():
    # 票息等于到期收益率时，债券严格平价
    par = pricing.bond_price(face=100.0, coupon_rate=0.04, ytm=0.04, years=10, freq=2)
    assert par == pytest.approx(100.0, abs=1e-6)

    # 利率上行 +100bp，长债跌幅显著大于短债
    p2_up = pricing.bond_price(100.0, 0.04, 0.05, years=2, freq=2)
    p30_up = pricing.bond_price(100.0, 0.04, 0.05, years=30, freq=2)
    assert p2_up < 100.0
    assert p30_up < p2_up
    assert 100.0 - p30_up > 14.0  # 30Y 4% 债加息 100bp 跌超 14%


def test_modified_duration_approximates_small_rate_shock():
    mod_d = pricing.modified_duration(face=100.0, coupon_rate=0.04, ytm=0.04, years=10, freq=2)
    p0 = pricing.bond_price(100.0, 0.04, 0.04, years=10, freq=2)
    p_up = pricing.bond_price(100.0, 0.04, 0.0401, years=10, freq=2)  # +1bp
    actual_pct = (p_up - p0) / p0
    approx_pct = -mod_d * 0.0001
    assert actual_pct == pytest.approx(approx_pct, rel=1e-2)


def test_bond_shock_table_contains_expected_columns_and_monotonic_sensitivity():
    df = pricing.bond_shock_table(face=100.0, coupon_rate=0.04, ytm=0.04, years_list=[2, 10, 30], shock_bps=100)
    assert list(df["years"]) == [2, 10, 30]
    assert (df["pct_change_up"] < 0).all()
    assert df.loc[df["years"] == 30, "pct_change_up"].iloc[0] < df.loc[df["years"] == 2, "pct_change_up"].iloc[0]


def test_dcf_long_duration_growth_more_sensitive_than_short_duration_value():
    near_cf = [50.0, 40.0, 30.0, 10.0, 10.0]
    far_cf = [0.0, 0.0, 10.0, 40.0, 120.0]
    near_tbl = pricing.dcf_rate_sensitivity(near_cf, base_rate=0.08, shocks_bps=[100.0])
    far_tbl = pricing.dcf_rate_sensitivity(far_cf, base_rate=0.08, shocks_bps=[100.0])
    near_drop = near_tbl.loc[near_tbl["shock_bps"] == 100.0, "pct_change"].iloc[0]
    far_drop = far_tbl.loc[far_tbl["shock_bps"] == 100.0, "pct_change"].iloc[0]
    assert far_drop < near_drop < 0


def test_equity_return_decomposition_matches_total_return():
    res = pricing.equity_return_decomposition(eps_growth=0.10, pe_start=20.0, pe_end=22.0, dividend_yield=0.015)
    # 1.10 * 1.10 - 1 = 0.21, plus 0.015 dividend = 0.225
    assert res["price_return"] == pytest.approx(0.21)
    assert res["multiple_change"] == pytest.approx(0.10)
    assert res["total_return"] == pytest.approx(0.225)


def test_expectation_surprise_identifies_priced_in_sell_the_news():
    # 实际高于一致预期，但低于市场抢跑预期（whisper）
    res = pricing.expectation_surprise(actual=2.10, consensus=2.00, whisper=2.30, std=0.10)
    assert res["vs_consensus"] == pytest.approx(0.10)
    assert res["vs_whisper"] == pytest.approx(-0.20)
    assert res["z_score"] == pytest.approx(1.0)
    assert "低于抢跑预期" in str(res["regime"])


def test_rolling_and_regime_correlation_detects_regime_shift():
    dates = pd.bdate_range("2021-01-04", periods=400)
    rng = np.random.default_rng(42)
    base = rng.normal(0.0, 0.01, size=400)
    noise = rng.normal(0.0, 0.002, size=400)
    # 前 200 天强负相关，后 200 天强正相关
    r2 = np.concatenate([-base[:200] + noise[:200], base[200:] + noise[200:]])
    s1 = pd.Series(100.0 * np.exp(np.cumsum(base)), index=dates, name="A")
    s2 = pd.Series(100.0 * np.exp(np.cumsum(r2)), index=dates, name="B")

    rc = pricing.rolling_correlation(s1, s2, window=60)
    assert rc.dropna().iloc[0] < -0.7
    assert rc.dropna().iloc[-1] > 0.7

    split_date = dates[200].strftime("%Y-%m-%d")
    summary = pricing.regime_correlation_summary(s1, s2, split_date=split_date)
    assert summary["before_corr"] < -0.7
    assert summary["after_corr"] > 0.7
    assert summary["shift"] > 1.4


def test_macro_regime_score_tiers():
    tailwind = pricing.macro_regime_score(growth_signal=1, inflation_signal=1, liquidity_signal=1, rates_signal=1)
    assert tailwind["total_score"] == 4
    assert tailwind["risk_budget_mult"] == pytest.approx(1.0)

    headwind = pricing.macro_regime_score(growth_signal=-1, inflation_signal=-1, liquidity_signal=-1, rates_signal=-1)
    assert headwind["total_score"] == -4
    assert headwind["risk_budget_mult"] == pytest.approx(0.2)


def test_pricing_cli_end_to_end(tmp_path, capsys):
    rc1 = pricing.main(["bond", "--coupon", "0.04", "--ytm", "0.04", "--years", "2,10,30", "--shock-bps", "100"])
    out1 = capsys.readouterr().out
    assert rc1 == 0 and "30" in out1

    rc2 = pricing.main(["dcf", "--base-rate", "0.08", "--shock-bps", "100"])
    out2 = capsys.readouterr().out
    assert rc2 == 0 and "远期成长" in out2

    rc3 = pricing.main(["surprise", "--actual", "2.1", "--consensus", "2.0", "--whisper", "2.3"])
    out3 = capsys.readouterr().out
    assert rc3 == 0 and "抢跑" in out3

    rc4 = pricing.main(["regime", "--growth", "1", "--inflation", "0", "--liquidity", "1", "--rates", "-1"])
    out4 = capsys.readouterr().out
    assert rc4 == 0 and "风险预算" in out4

    # CSV 相关性 CLI 端到端测试
    dates = pd.bdate_range("2023-01-02", periods=90)
    s1 = pd.Series(np.linspace(100, 140, 90), index=dates, name="A")
    s2 = pd.Series(np.linspace(200, 260, 90), index=dates, name="B")
    p1, p2 = tmp_path / "a.csv", tmp_path / "b.csv"
    s1.to_csv(p1, index_label="date")
    s2.to_csv(p2, index_label="date")
    rc5 = pricing.main(["corr", "--csv-a", str(p1), "--csv-b", str(p2), "--window", "20"])
    out5 = capsys.readouterr().out
    assert rc5 == 0 and "相关性" in out5


def test_bond_shock_table_applies_the_full_down_shock_below_zero():
    """低利率起点（0.5%）下行 100bp 要算到 −0.5%，不能悄悄截断成 0%（实际只冲击 50bp）。"""
    row = pricing.bond_shock_table(face=100.0, coupon_rate=0.005, ytm=0.005, years_list=[10], shock_bps=100).iloc[0]
    assert row["price_down"] == pytest.approx(pricing.bond_price(100.0, 0.005, -0.005, 10))
    assert row["pct_change_down"] > -row["pct_change_up"] > 0  # 正凸性在负利率区间同样成立
