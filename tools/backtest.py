"""第 3 周信号假设检验、过拟合审计与双层策略回测工具。

核心原则：
  1. 严格无未来函数：所有信号基于 t 日收盘价计算，在 t+1 日生效，避免收盘前偷看收盘价。
  2. 显式计入交易成本（手续费 + 滑点）。
  3. 双层架构：Layer 1 宏观风险预算档位（macro_budget）× Layer 2 趋势信号 + ATR 跟踪止损。

用法示例：
  uv run python -m tools.backtest hypothesis --csv data/cache/yf__GSPC.csv --ma 200 --forward 20
  uv run python -m tools.backtest overfit --csv data/cache/yf__GSPC.csv --split 0.6
  uv run python -m tools.backtest run --csv data/cache/yf__GSPC.csv --fast 20 --slow 60 --macro-budget 0.7
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tools import data as data_tool
from tools import risk as risk_tool


def _to_close_series(df_or_s: pd.DataFrame | pd.Series) -> pd.Series:
    if isinstance(df_or_s, pd.Series):
        return df_or_s.dropna().astype(float)
    for col in ("Close", "close"):
        if col in df_or_s.columns:
            return df_or_s[col].dropna().astype(float)
    return df_or_s.iloc[:, 0].dropna().astype(float)


def test_ma_filter_hypothesis(
    close: pd.Series,
    ma_window: int = 200,
    forward_days: int = 20,
) -> dict[str, float | int | bool]:
    """D17 假设检验：收盘价位于 N 日均线之上/之下时，未来 M 日收益分布与波动率对比。"""
    s = close.dropna().astype(float)
    ma = s.rolling(ma_window).mean()
    fwd_ret = s.shift(-forward_days) / s - 1.0
    daily_ret = s.pct_change()

    frame = pd.DataFrame({"above": s > ma, "fwd": fwd_ret, "next_day": daily_ret.shift(-1)}).dropna()
    above = frame[frame["above"]]
    below = frame[~frame["above"]]

    above_mean = float(above["fwd"].mean()) if len(above) else float("nan")
    below_mean = float(below["fwd"].mean()) if len(below) else float("nan")
    above_vol = float(above["next_day"].std() * math.sqrt(252)) if len(above) > 1 else float("nan")
    below_vol = float(below["next_day"].std() * math.sqrt(252)) if len(below) > 1 else float("nan")

    return {
        "ma_window": ma_window,
        "forward_days": forward_days,
        "above_count": int(len(above)),
        "below_count": int(len(below)),
        "above_mean_fwd": above_mean,
        "below_mean_fwd": below_mean,
        "above_win_rate": float((above["fwd"] > 0).mean()) if len(above) else float("nan"),
        "below_win_rate": float((below["fwd"] > 0).mean()) if len(below) else float("nan"),
        "above_vol_ann": above_vol,
        "below_vol_ann": below_vol,
        "lower_vol_above_ma": bool(above_vol < below_vol) if not (math.isnan(above_vol) or math.isnan(below_vol)) else False,
    }


def _ma_cross_sharpe(close: pd.Series, fast: int, slow: int, fee_bps: float = 5.0) -> tuple[float, float]:
    """严格 t 日收盘出信号、t+1 日持仓的均线交叉净值指标（返回夏普比率, 累计收益）。"""
    if fast >= slow or len(close) <= slow + 5:
        return float("-inf"), float("-inf")
    sma_f = close.rolling(fast).mean()
    sma_s = close.rolling(slow).mean()
    pos = (sma_f > sma_s).astype(float).shift(1).fillna(0.0)
    rets = close.pct_change().fillna(0.0)
    turnover = pos.diff().abs().fillna(0.0)
    strat_ret = pos * rets - turnover * (fee_bps / 10_000.0)
    std = float(strat_ret.std())
    sharpe = float(strat_ret.mean() / std * math.sqrt(252)) if std > 1e-12 else 0.0
    total_ret = float((1.0 + strat_ret).prod() - 1.0)
    return sharpe, total_ret


def scan_ma_overfit(
    close: pd.Series,
    split_ratio: float = 0.6,
    fast_range: list[int] | None = None,
    slow_range: list[int] | None = None,
    fee_bps: float = 5.0,
) -> dict[str, object]:
    """D19 过拟合实验：在样本内扫描 100 组均线参数，挑出最优组并在样本外检验退化幅度。"""
    s = close.dropna().astype(float)
    split_idx = int(len(s) * split_ratio)
    in_sample = s.iloc[:split_idx]
    out_sample = s.iloc[split_idx:]

    fasts = fast_range or [5, 8, 10, 12, 15, 18, 20, 25, 30, 35]
    slows = slow_range or [40, 50, 60, 70, 80, 90, 100, 120, 150, 180]

    best_pair = (fasts[0], slows[0])
    best_is_sharpe = float("-inf")
    best_is_ret = float("-inf")
    tested = 0

    for f in fasts:
        for sl in slows:
            if f >= sl:
                continue
            tested += 1
            sh, ret = _ma_cross_sharpe(in_sample, f, sl, fee_bps=fee_bps)
            if sh > best_is_sharpe:
                best_is_sharpe = sh
                best_is_ret = ret
                best_pair = (f, sl)

    oos_sharpe, oos_ret = _ma_cross_sharpe(out_sample, best_pair[0], best_pair[1], fee_bps=fee_bps)
    return {
        "n_tested": tested,
        "split_date": out_sample.index[0].strftime("%Y-%m-%d") if len(out_sample) else "",
        "best_fast": best_pair[0],
        "best_slow": best_pair[1],
        "best_in_sample_sharpe": best_is_sharpe,
        "best_in_sample_return": best_is_ret,
        "out_of_sample_sharpe": oos_sharpe,
        "out_of_sample_return": oos_ret,
        "sharpe_degradation": oos_sharpe - best_is_sharpe,
        "return_degradation": oos_ret - best_is_ret,
    }


def audit_backtest_traps(
    signal: pd.Series,
    returns: pd.Series,
    n_params_tested: int,
    sample_days: int,
    fee_bps: float,
) -> list[dict[str, str]]:
    """回测审计员（Backtest Auditor）：检查六大常见回测陷阱。"""
    findings: list[dict[str, str]] = []
    if n_params_tested >= 20:
        findings.append({
            "trap": "过拟合与数据窥探",
            "severity": "高",
            "detail": f"共扫描 {n_params_tested} 组参数，多重检验会系统性抬高样本内夏普并导致样本外退化。",
        })
    if fee_bps <= 0:
        findings.append({
            "trap": "忽略交易成本",
            "severity": "高",
            "detail": "手续费与滑点设置为 0，高频换手策略的真实收益会被大幅高估。",
        })
    if sample_days < 252:
        findings.append({
            "trap": "样本期过短",
            "severity": "中",
            "detail": f"仅 {sample_days} 个交易日，未覆盖完整加息/流动性周期，统计显著性不足。",
        })

    aligned = pd.concat([signal.rename("sig"), returns.rename("ret")], axis=1, sort=True).dropna()
    if len(aligned) > 20:
        same_day_corr = float(aligned["sig"].corr(aligned["ret"]))
        next_day_corr = float(aligned["sig"].shift(1).corr(aligned["ret"]))
        if not math.isnan(same_day_corr) and not math.isnan(next_day_corr) and same_day_corr > next_day_corr + 0.35:
            findings.append({
                "trap": "疑似未来函数（Look-ahead Bias）",
                "severity": "高",
                "detail": f"信号与当日收益相关性（{same_day_corr:.2f}）远高于次日（{next_day_corr:.2f}），疑似用当日收盘价决定当日交易。",
            })
    return findings


def run_trend_backtest(
    df: pd.DataFrame | pd.Series,
    fast_ma: int = 20,
    slow_ma: int = 60,
    atr_period: int = 14,
    atr_mult: float = 2.0,
    risk_pct: float = 0.01,
    macro_budget: pd.Series | float = 1.0,
    fee_bps: float = 5.0,
    slippage_bps: float = 5.0,
    initial_capital: float = 100_000.0,
) -> dict[str, object]:
    """D20 双层趋势策略回测：Layer 1 宏观预算 × Layer 2 双均线趋势 + ATR 跟踪止损。

    严格因果顺序：第 t-1 日收盘指标决定第 t 日的开仓/平仓动作，第 t 日收盘结算净值。
    """
    close = _to_close_series(df)
    if isinstance(df, pd.DataFrame) and {"High", "Low", "Close"}.issubset(df.columns):
        atr_s = risk_tool.atr(df["High"], df["Low"], df["Close"], period=atr_period)
    else:
        atr_s = risk_tool.atr_from_close(close, period=atr_period)

    sma_fast = close.rolling(fast_ma).mean()
    sma_slow = close.rolling(slow_ma).mean()

    if isinstance(macro_budget, pd.Series):
        budget_s = macro_budget.reindex(close.index).ffill().fillna(1.0)
    else:
        budget_s = pd.Series(float(macro_budget), index=close.index)

    cost_rate = (fee_bps + slippage_bps) / 10_000.0
    cash = initial_capital
    units = 0.0
    entry_price = 0.0
    init_stop = 0.0
    trail_stop = 0.0
    entry_date = None

    equity_vals: list[float] = []
    trades: list[dict[str, object]] = []

    for i in range(len(close)):
        dt = close.index[i]
        px = float(close.iloc[i])

        if i > 0:
            prev_fast = float(sma_fast.iloc[i - 1])
            prev_slow = float(sma_slow.iloc[i - 1])
            prev_atr = float(atr_s.iloc[i - 1])
            prev_budget = float(budget_s.iloc[i - 1])

            if units > 0:
                # 更新跟踪止损（只上移不下移）
                if not math.isnan(prev_atr) and prev_atr > 0:
                    trail_stop = max(trail_stop, float(close.iloc[i - 1]) - atr_mult * prev_atr)

                hit_stop = px <= trail_stop
                trend_exit = (not math.isnan(prev_fast)) and (not math.isnan(prev_slow)) and (prev_fast < prev_slow)
                if hit_stop or trend_exit:
                    exit_px = px * (1.0 - cost_rate)
                    cash += units * exit_px
                    r_val = risk_tool.r_multiple(entry_price, init_stop, exit_px, direction="long")
                    trades.append({
                        "entry_date": entry_date,
                        "exit_date": dt.strftime("%Y-%m-%d"),
                        "entry_price": entry_price,
                        "exit_price": exit_px,
                        "exit_reason": "atr_stop" if hit_stop else "trend_exit",
                        "r_multiple": r_val,
                        "pnl": units * (exit_px - entry_price),
                    })
                    units = 0.0

            if units == 0 and not (math.isnan(prev_fast) or math.isnan(prev_slow) or math.isnan(prev_atr)):
                if prev_fast > prev_slow and prev_atr > 0 and prev_budget > 0:
                    eff_entry = px * (1.0 + cost_rate)
                    stop_dist = atr_mult * prev_atr
                    stop_px = max(eff_entry * 0.5, eff_entry - stop_dist)
                    sz = risk_tool.position_size(cash, risk_pct, eff_entry, stop_px, risk_budget_mult=prev_budget)
                    # 不加杠杆上限：最大投入不超过当前现金
                    max_units = cash / eff_entry
                    buy_units = min(sz["units"], max_units)
                    if buy_units > 0:
                        cash -= buy_units * eff_entry
                        units = buy_units
                        entry_price = eff_entry
                        init_stop = stop_px
                        trail_stop = stop_px
                        entry_date = dt.strftime("%Y-%m-%d")

        equity_vals.append(cash + units * px)

    eq = pd.Series(equity_vals, index=close.index, name="equity")
    eq_ret = eq.pct_change().fillna(0.0)
    running_max = eq.cummax()
    dd = eq / running_max - 1.0
    max_dd = float(dd.min())
    total_ret = float(eq.iloc[-1] / initial_capital - 1.0)
    years = max(len(eq) / 252.0, 1e-6)
    cagr = float((eq.iloc[-1] / initial_capital) ** (1.0 / years) - 1.0)
    std = float(eq_ret.std())
    sharpe = float(eq_ret.mean() / std * math.sqrt(252)) if std > 1e-12 else 0.0

    bh_ret = float(close.iloc[-1] / close.iloc[0] - 1.0)
    bh_mdd = float((close / close.cummax() - 1.0).min())

    trade_df = pd.DataFrame(trades)
    if not trade_df.empty:
        win_rate = float((trade_df["r_multiple"] > 0).mean())
        avg_r = float(trade_df["r_multiple"].mean())
    else:
        win_rate, avg_r = 0.0, 0.0

    return {
        "total_return": total_ret,
        "cagr": cagr,
        "max_drawdown": max_dd,
        "sharpe": sharpe,
        "trades": int(len(trades)),
        "win_rate": win_rate,
        "avg_r": avg_r,
        "expectancy_r": avg_r,
        "buy_and_hold_return": bh_ret,
        "buy_and_hold_mdd": bh_mdd,
        "equity_curve": eq,
        "trade_log": trade_df,
    }


def _load_series(csv_path: Path | None, yf_ticker: str | None) -> pd.Series:
    if csv_path is not None:
        df = pd.read_csv(csv_path, na_values=["."])
        s = pd.Series(
            pd.to_numeric(df.iloc[:, 1], errors="coerce").to_numpy(),
            index=pd.to_datetime(df.iloc[:, 0]),
            name=csv_path.stem,
        )
        return s.dropna()
    if yf_ticker is not None:
        return data_tool.yf_close(yf_ticker)
    raise ValueError("必须提供 --csv 或 --yf")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="趋势假设检验、过拟合审计与双层策略回测")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name, help_text in [
        ("hypothesis", "D17 检验均线过滤后的未来收益与波动率分布"),
        ("overfit", "D19 扫描 100 组均线参数演示样本内过拟合与样本外退化"),
        ("run", "D20 运行双层趋势策略回测（宏观档位 × 趋势/ATR 止损）"),
    ]:
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--csv", type=Path, default=None, help="本地价格 CSV 路径")
        p.add_argument("--yf", type=str, default=None, help="yfinance 代码，如 ^GSPC")
        if name == "hypothesis":
            p.add_argument("--ma", type=int, default=200)
            p.add_argument("--forward", type=int, default=20)
        elif name == "overfit":
            p.add_argument("--split", type=float, default=0.6)
            p.add_argument("--fee-bps", type=float, default=5.0)
        elif name == "run":
            p.add_argument("--fast", type=int, default=20)
            p.add_argument("--slow", type=int, default=60)
            p.add_argument("--atr-mult", type=float, default=2.0)
            p.add_argument("--macro-budget", type=float, default=1.0)
            p.add_argument("--fee-bps", type=float, default=5.0)

    args = parser.parse_args(argv)
    s = _load_series(args.csv, args.yf)

    if args.cmd == "hypothesis":
        res = test_ma_filter_hypothesis(s, ma_window=args.ma, forward_days=args.forward)
        print(f"### D17 假设检验：{s.name}（{args.ma} 日均线过滤，观察未来 {args.forward} 日）\n")
        print(f"- 均线之上（n={res['above_count']}）：平均收益 {res['above_mean_fwd']:+.2%} | 胜率 {res['above_win_rate']:.1%} | 年化波动率 {res['above_vol_ann']:.1%}")
        print(f"- 均线之下（n={res['below_count']}）：平均收益 {res['below_mean_fwd']:+.2%} | 胜率 {res['below_win_rate']:.1%} | 年化波动率 {res['below_vol_ann']:.1%}")
        return 0

    if args.cmd == "overfit":
        res = scan_ma_overfit(s, split_ratio=args.split, fee_bps=args.fee_bps)
        print(f"### D19 过拟合审计：{s.name}（共扫描 {res['n_tested']} 组参数，切分日 {res['split_date']}）\n")
        print(f"- 样本内最优参数：SMA({res['best_fast']}, {res['best_slow']})")
        print(f"- 样本内表现：夏普 {res['best_in_sample_sharpe']:.2f} | 累计收益 {res['best_in_sample_return']:+.2%}")
        print(f"- 样本外表现：夏普 {res['out_of_sample_sharpe']:.2f} | 累计收益 {res['out_of_sample_return']:+.2%}")
        print(f"- 样本外退化：夏普 {res['sharpe_degradation']:+.2f} | 收益 {res['return_degradation']:+.2%}")
        return 0

    if args.cmd == "run":
        res = run_trend_backtest(
            s, fast_ma=args.fast, slow_ma=args.slow, atr_mult=args.atr_mult,
            macro_budget=args.macro_budget, fee_bps=args.fee_bps,
        )
        print(f"### D20 双层趋势回测：{s.name}（SMA {args.fast}/{args.slow}，ATR×{args.atr_mult}，宏观预算 {args.macro_budget:.0%}）\n")
        print(f"- 策略累计收益：{res['total_return']:+.2%}（CAGR {res['cagr']:+.2%}）| 买入持有：{res['buy_and_hold_return']:+.2%}")
        print(f"- 策略最大回撤：{res['max_drawdown']:.2%} | 买入持有最大回撤：{res['buy_and_hold_mdd']:.2%}")
        print(f"- 夏普比率：{res['sharpe']:.2f} | 交易次数：{res['trades']} | 胜率：{res['win_rate']:.1%} | 平均 R：{res['avg_r']:+.2f}R")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
