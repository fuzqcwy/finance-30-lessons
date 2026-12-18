"""tools.backtest 集成测试：趋势假设检验、100 组参数过拟合审计、双层策略回测。"""

import numpy as np
import pandas as pd
import pytest

from tools import backtest


def _synthetic_trending_series(n: int = 500, seed: int = 7) -> pd.Series:
    """构造带明显趋势段与震荡段的价格序列（集成测试用真实计算，无 Mock）。"""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2022-01-03", periods=n)
    drift = np.concatenate([
        np.full(150, 0.0018),   # 上升趋势
        np.full(100, -0.0020),  # 下跌趋势
        np.full(150, 0.0016),   # 再上涨
        np.full(max(0, n - 400), -0.0005),  # 温和回撤
    ])[:n]
    rets = drift + rng.normal(0.0, 0.009, size=n)
    prices = 100.0 * np.exp(np.cumsum(rets))
    return pd.Series(prices, index=dates, name="SYNTH")


def test_ma_filter_hypothesis_returns_valid_distribution():
    s = _synthetic_trending_series(500)
    res = backtest.test_ma_filter_hypothesis(s, ma_window=100, forward_days=20)
    assert res["above_count"] > 50
    assert res["below_count"] > 20
    assert 0.0 <= res["above_win_rate"] <= 1.0
    assert 0.0 <= res["below_win_rate"] <= 1.0
    assert res["above_vol_ann"] > 0 and res["below_vol_ann"] > 0


def test_scan_ma_overfit_evaluates_100_pairs_and_reports_oos_degradation():
    # 纯随机游走序列：100 组参数在样本内必然能筛出虚高夏普，样本外显著退化
    rng = np.random.default_rng(123)
    dates = pd.bdate_range("2020-01-02", periods=600)
    rw = pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.012, size=600))), index=dates, name="RW")

    res = backtest.scan_ma_overfit(rw, split_ratio=0.6)
    assert res["n_tested"] == 100
    assert res["best_in_sample_sharpe"] > res["out_of_sample_sharpe"]
    assert res["sharpe_degradation"] < 0


def test_audit_backtest_traps_flags_high_risk_configurations():
    dates = pd.bdate_range("2024-01-02", periods=100)
    sig = pd.Series(1.0, index=dates)
    rets = pd.Series(0.001, index=dates)
    flags = backtest.audit_backtest_traps(sig, rets, n_params_tested=100, sample_days=100, fee_bps=0.0)
    names = {f["trap"] for f in flags}
    assert "过拟合与数据窥探" in names
    assert "忽略交易成本" in names
    assert "样本期过短" in names


def test_two_layer_trend_backtest_respects_macro_budget_and_no_lookahead():
    s = _synthetic_trending_series(500)
    full = backtest.run_trend_backtest(s, fast_ma=15, slow_ma=50, atr_period=14, atr_mult=2.0, macro_budget=1.0)
    defensive = backtest.run_trend_backtest(s, fast_ma=15, slow_ma=50, atr_period=14, atr_mult=2.0, macro_budget=0.3)

    assert full["trades"] >= 1
    assert len(full["equity_curve"]) == len(s)
    # 严格防守预算下最大回撤幅度应小于等于满仓预算
    assert abs(defensive["max_drawdown"]) <= abs(full["max_drawdown"]) + 1e-6

    # 校验无未来函数：修改最后 30 天的价格，不得改变前 400 天的净值曲线
    s_mutated = s.copy()
    s_mutated.iloc[-30:] *= 2.0
    full_mutated = backtest.run_trend_backtest(s_mutated, fast_ma=15, slow_ma=50, atr_period=14, atr_mult=2.0, macro_budget=1.0)
    pd.testing.assert_series_equal(full["equity_curve"].iloc[:400], full_mutated["equity_curve"].iloc[:400])


def test_backtest_cli_end_to_end(tmp_path, capsys):
    s = _synthetic_trending_series(450)
    csv_path = tmp_path / "synth.csv"
    s.to_csv(csv_path, index_label="date")

    rc1 = backtest.main(["hypothesis", "--csv", str(csv_path), "--ma", "100", "--forward", "20"])
    out1 = capsys.readouterr().out
    assert rc1 == 0 and "均线之上" in out1

    rc2 = backtest.main(["overfit", "--csv", str(csv_path), "--split", "0.6"])
    out2 = capsys.readouterr().out
    assert rc2 == 0 and "样本外" in out2

    rc3 = backtest.main(["run", "--csv", str(csv_path), "--fast", "15", "--slow", "50", "--macro-budget", "0.7"])
    out3 = capsys.readouterr().out
    assert rc3 == 0 and "最大回撤" in out3
