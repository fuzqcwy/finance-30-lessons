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


# ---- 2026-12-24 审计后补的回归测试 ----

def _series(values, start="2020-01-01", freq="B"):
    return pd.Series(np.asarray(values, float), index=pd.date_range(start, periods=len(values), freq=freq), name="X")


def _ohlc(open_, high, low, close, start="2020-01-01"):
    idx = pd.bdate_range(start, periods=len(close))
    return pd.DataFrame({"Open": open_, "High": high, "Low": low, "Close": close}, index=idx, dtype=float)


def test_hypothesis_skips_days_before_the_average_exists():
    """均线还没算出来的日子，既不算「之上」也不算「之下」。一路上涨的序列，「之下」应当是 0 天。"""
    res = backtest.test_ma_filter_hypothesis(_series(100 * 1.001 ** np.arange(300)), ma_window=200, forward_days=20)
    assert res["below_count"] == 0
    assert res["above_count"] == 300 - 199 - 20


def test_hypothesis_counts_separate_episodes_and_can_slice_periods():
    up, down = 1.004 ** np.arange(150), 0.99 ** np.arange(1, 40)
    v = np.concatenate([up, up[-1] * down, up[-1] * down[-1] * 1.02 ** np.arange(1, 80)])
    s = _series(100 * v)
    res = backtest.test_ma_filter_hypothesis(s, ma_window=50, forward_days=5)
    assert res["below_episodes"] == 1 and res["below_count"] > 10
    early = backtest.test_ma_filter_hypothesis(s, ma_window=50, forward_days=5, end=s.index[140])
    assert early["below_count"] == 0 and early["above_count"] < res["above_count"]


def test_annualisation_follows_the_calendar_of_the_asset():
    assert backtest.periods_per_year(pd.bdate_range("2020-01-01", periods=600)) == 252
    assert backtest.periods_per_year(pd.date_range("2020-01-01", periods=600)) == 365


def test_stop_out_does_not_buy_back_until_a_new_high():
    """趋势还在（快线在慢线上方）时被止损：同一天和之后都不买回，直到收盘创出那笔持仓期间的新高。"""
    up = list(100 * 1.01 ** np.arange(60))
    peak = up[-1]
    v = up + [peak * .93] + [peak * .94] * 8 + [peak * 1.01, peak * 1.02, peak * 1.03]
    log = backtest.run_trend_backtest(_series(v), fast_ma=5, slow_ma=20, trend_ma=None, atr_period=5)["trade_log"]
    s = _series(v)
    first = log.iloc[0]
    assert first["exit_reason"] == "atr_stop"
    res = backtest.run_trend_backtest(s, fast_ma=5, slow_ma=20, trend_ma=None, atr_period=5)
    entries = list(log["entry_date"]) + ([res["open_trade"]["entry_date"]] if res["open_trade"] else [])
    later = [d for d in entries if d > first["entry_date"]]
    new_high_day = s.index[69].strftime("%Y-%m-%d")  # 收盘第一次高过 peak
    assert first["exit_date"] not in later and all(d > new_high_day for d in later)


def test_long_average_filter_blocks_entries_below_it():
    """短期反弹但价格仍在 200 日均线之下：计划 v1 不允许进场。"""
    v = np.concatenate([200 * 0.995 ** np.arange(260), 200 * 0.995 ** 259 * 1.004 ** np.arange(1, 60)])
    s = _series(v)
    assert backtest.run_trend_backtest(s, trend_ma=200)["entries"] == 0
    assert backtest.run_trend_backtest(s, trend_ma=None)["entries"] >= 1


def test_ohlc_stop_fills_at_stop_or_at_the_gap_open():
    """有开高低收时：盘中碰到止损按止损价成交；开盘已经跳空穿过止损，按开盘价成交，亏损超过 1R。"""
    n = 40
    close = 100 * 1.01 ** np.arange(n)
    base = dict(open_=close * .998, high=close * 1.005, low=close * .995, close=close)

    def last_trade(o, h, l, c):
        d = _ohlc(*[np.append(base[k], x) for k, x in zip(("open_", "high", "low", "close"), (o, h, l, c))])
        return backtest.run_trend_backtest(d, fast_ma=5, slow_ma=20, trend_ma=None, atr_period=5,
                                           fee_bps=0, slippage_bps=0)["trade_log"].iloc[-1]

    p = close[-1]
    touched = last_trade(p, p * 1.001, p * .90, p * .95)
    gapped = last_trade(p * .90, p * .91, p * .88, p * .89)
    assert touched["exit_reason"] == gapped["exit_reason"] == "atr_stop"
    assert touched["exit_price"] == pytest.approx(touched["stop_price"])
    assert gapped["exit_price"] == pytest.approx(p * .90) and gapped["exit_price"] < gapped["stop_price"]


def test_report_compares_with_the_same_average_exposure_and_pays_interest_on_cash():
    s = _synthetic_trending_series(700)
    a = backtest.run_trend_backtest(s, trend_ma=None)
    b = backtest.run_trend_backtest(s, trend_ma=None, cash_yield=.04)
    assert b["total_return"] > a["total_return"]
    assert 0 < a["avg_exposure"] < 1
    # 一直拿着同样多的仓位：回撤必须小于满仓持有
    assert abs(a["same_exposure"]["max_drawdown"]) < abs(a["hold"]["max_drawdown"])
    # 夏普是超额夏普：全程拿现金，超额收益为 0
    flat = backtest.run_trend_backtest(_series(np.full(400, 100.0)), cash_yield=.04)
    assert flat["entries"] == 0 and flat["sharpe"] == pytest.approx(0) and flat["cagr"] == pytest.approx(.04, abs=.003)


def test_overfit_scan_reports_what_the_plain_rule_and_the_median_did():
    rng = np.random.default_rng(5)
    res = backtest.scan_ma_overfit(_series(100 * np.exp(np.cumsum(rng.normal(0, .012, 700)))))
    assert res["n_tested"] == 100 and 0 <= res["oos_rank_pct"] <= 1
    assert {"baseline_oos_sharpe", "median_oos_sharpe"} <= res.keys()


def test_price_csv_with_ohlc_columns_is_used_as_ohlc(tmp_path, capsys):
    c = _synthetic_trending_series(500).to_numpy()
    p = tmp_path / "ohlc.csv"
    _ohlc(c, c * 1.01, c * .99, c).to_csv(p, index_label="date")
    assert backtest.main(["run", "--csv", str(p), "--trend-ma", "0"]) == 0
    assert "真实 ATR" in capsys.readouterr().out


def test_hold_day_is_the_single_rule_for_managing_an_open_position():
    """回测和第 4 周盲测共用：跟踪止损只上移，跳空按开盘价成交，趋势离场优先于止损。"""
    day = backtest.hold_day
    # 昨收 110、ATR 2：止损从 95 上移到 106；今天最低 107，没碰到
    assert day(109, 107, 110, 2.0, True, trail=95, high_close=108) == (106, 110, None, None)
    # 昨收回落：止损不下移，最高收盘价不变
    assert day(109, 107, 107, 2.0, True, trail=106, high_close=110)[:2] == (106, 110)
    # 盘中碰到：按止损价成交；开盘就在止损之下：按开盘价成交
    assert day(108, 105, 110, 2.0, True, trail=95, high_close=108)[2:] == (106, "atr_stop")
    assert day(101, 99, 110, 2.0, True, trail=95, high_close=108)[2:] == (101, "atr_stop")
    # 昨天收盘快线已跌破慢线：今天开盘离场
    assert day(109, 90, 110, 2.0, False, trail=95, high_close=108)[2:] == (109, "trend_exit")
