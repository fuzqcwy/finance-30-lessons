"""第 3 周信号假设检验、过拟合审计与双层策略回测工具。

核心原则：
  1. 严格无未来函数：所有信号基于 t 日收盘价计算，在 t+1 日生效，避免收盘前偷看收盘价。
  2. 显式计入交易成本（手续费 + 滑点）。
  3. 双层架构：Layer 1 宏观风险预算档位（macro_budget）× Layer 2 趋势信号 + ATR 跟踪止损。
  4. 不只和「满仓一直拿着」比，还和「拿着同样多的平均仓位」比，否则分不清是规则有用还是只是买得少。

用法示例（--yf 默认取全部历史；--csv 只有收盘价时，ATR 用收盘差近似，会偏小）：
  uv run python -m tools.backtest hypothesis --yf SPY --ma 200 --forward 20 --start 2013-01-01
  uv run python -m tools.backtest overfit --yf SPY --split 0.6
  uv run python -m tools.backtest run --yf SPY --fee-bps 1 --slippage-bps 2 --tbill
  uv run python -m tools.backtest run --yf SPY --macro-budget 0.4 --trend-ma 0      # 0 表示不加 200 日均线过滤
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


def periods_per_year(index: pd.Index) -> int:
    """有周末数据的（BTC 等）按 365 天年化，其余按 252 个交易日。"""
    return 365 if (pd.DatetimeIndex(index).day_of_week >= 5).any() else 252


def test_ma_filter_hypothesis(
    close: pd.Series,
    ma_window: int = 200,
    forward_days: int = 20,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> dict[str, float | int | bool]:
    """D17 假设检验：收盘价位于 N 日均线之上/之下时，未来 M 日收益分布与波动率对比。

    均线还没算出来的日子不计入任何一边。start/end 只截取统计区间，均线仍用之前的数据计算。
    """
    s = close.dropna().astype(float)
    ma = s.rolling(ma_window).mean()
    frame = pd.DataFrame({
        "above": s > ma,
        "fwd": s.shift(-forward_days) / s - 1.0,
        "next_day": s.pct_change().shift(-1),
    })[ma.notna()].dropna().loc[start:end]
    ann = math.sqrt(periods_per_year(s.index))
    out: dict[str, float | int | bool] = {"ma_window": ma_window, "forward_days": forward_days}
    for name, part in (("above", frame[frame["above"]]), ("below", frame[~frame["above"]])):
        n = len(part)
        out |= {
            f"{name}_count": n,
            f"{name}_mean_fwd": float(part["fwd"].mean()) if n else float("nan"),
            f"{name}_median_fwd": float(part["fwd"].median()) if n else float("nan"),
            f"{name}_win_rate": float((part["fwd"] > 0).mean()) if n else float("nan"),
            f"{name}_worst_decile": float(part["fwd"].quantile(.1)) if n else float("nan"),
            f"{name}_vol_ann": float(part["next_day"].std() * ann) if n > 1 else float("nan"),
        }
    below = ~frame["above"].astype(bool)
    out["below_episodes"] = int((below & ~below.shift(1, fill_value=False)).sum())  # 连续待在均线之下算一次
    out["lower_vol_above_ma"] = bool(out["above_vol_ann"] < out["below_vol_ann"])
    return out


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
    sharpe = float(strat_ret.mean() / std * math.sqrt(periods_per_year(close.index))) if std > 1e-12 else 0.0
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
    # 只看冠军会误导：同一段样本外里，全部参数的中位和没调过的 20/60 表现如何
    oos_all = np.array([_ma_cross_sharpe(out_sample, f, sl, fee_bps=fee_bps)[0] for f in fasts for sl in slows if f < sl])
    return {
        "n_tested": tested,
        "split_date": out_sample.index[0].strftime("%Y-%m-%d") if len(out_sample) else "",
        "best_fast": best_pair[0],
        "best_slow": best_pair[1],
        "best_in_sample_sharpe": best_is_sharpe,
        "best_in_sample_return": best_is_ret,
        "out_of_sample_sharpe": oos_sharpe,
        "out_of_sample_return": oos_ret,
        "median_oos_sharpe": float(np.median(oos_all)),
        "oos_rank_pct": float((oos_all < oos_sharpe).mean()),
        "baseline_oos_sharpe": _ma_cross_sharpe(out_sample, 20, 60, fee_bps=fee_bps)[0],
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
    """回测审计员（Backtest Auditor）：机械检查四项（扫参数、零成本、样本短、疑似未来函数）。

    幸存者偏差和「有没有样本外检验」从数据里看不出来，要问做回测的人。
    """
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


def _performance(ret: pd.Series, cash_ret: pd.Series, ppy: int) -> dict[str, float]:
    """年化收益、最大回撤、超额夏普（减去现金利息）。"""
    curve = (1.0 + ret).cumprod()
    excess = ret - cash_ret
    std = float(excess.std())
    return {
        "total_return": float(curve.iloc[-1] - 1.0),
        "cagr": float(curve.iloc[-1] ** (ppy / len(ret)) - 1.0),
        "max_drawdown": float((curve / curve.cummax().clip(lower=1.0) - 1.0).min()),
        "sharpe": float(excess.mean() / std * math.sqrt(ppy)) if std > 1e-12 else 0.0,
    }


def plan_indicators(bars: pd.DataFrame, fast_ma: int = 20, slow_ma: int = 60, trend_ma: int | None = 200, atr_period: int = 14) -> pd.DataFrame:
    """《交易计划》第 3 节用到的三个量，每一行只用到当天收盘为止的数据：真实 ATR、快线高于慢线、收盘在长期均线之上。"""
    close = bars["Close"]
    return pd.DataFrame({
        "atr": risk_tool.atr(bars["High"], bars["Low"], close, period=atr_period),
        "up": close.rolling(fast_ma).mean() > close.rolling(slow_ma).mean(),
        "above": close > close.rolling(trend_ma).mean() if trend_ma else True,
    }, index=close.index)


def hold_day(
    open_px: float, low: float, prev_close: float, prev_atr: float, prev_up: bool, trail: float, high_close: float, atr_mult: float = 2.0,
) -> tuple[float, float, float | None, str | None]:
    """已有多单怎样走过一天（回测和第 4 周盲测共用）。返回（止损价, 最高收盘价, 成交价或 None, 离场原因或 None）。

    先用昨天收盘把止损上移；昨天收盘快线已跌破慢线，今天开盘离场；否则盘中碰到止损按止损价成交，跳空穿过按开盘价成交。
    """
    high_close = max(high_close, prev_close)
    trail = max(trail, prev_close - atr_mult * prev_atr)
    if not prev_up:
        return trail, high_close, open_px, "trend_exit"
    if low <= trail:
        return trail, high_close, min(open_px, trail), "atr_stop"
    return trail, high_close, None, None


def run_trend_backtest(
    df: pd.DataFrame | pd.Series,
    fast_ma: int = 20,
    slow_ma: int = 60,
    trend_ma: int | None = 200,
    atr_period: int = 14,
    atr_mult: float = 2.0,
    risk_pct: float = 0.01,
    macro_budget: pd.Series | float = 1.0,
    fee_bps: float = 5.0,
    slippage_bps: float = 5.0,
    cash_yield: pd.Series | float = 0.0,
    initial_capital: float = 100_000.0,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> dict[str, object]:
    """D20 双层趋势策略回测，规则和《交易计划 v1》第 3 节一致：

      进场：前一日收盘在 trend_ma 之上，且快线高于慢线；次日成交。
      出场：碰到「最高收盘 − atr_mult × ATR」的跟踪止损（只上移），或快线跌破慢线后的次日。
      止损后：等收盘创出那笔持仓期间的新高，或快线先跌破再重新上穿，才能再进。

    严格因果顺序：第 t−1 日收盘及之前的数据决定第 t 日的动作。
    有开高低收时，按开盘价进出场，止损在盘中按止损价成交，跳空穿过则按开盘价成交；
    只有收盘价时，全部按收盘价成交，ATR 用收盘差近似（约为真实 ATR 的六成，止损会偏紧）。
    start/end 只截取统计区间，信号和持仓仍从头开始算。cash_yield 是闲置现金的年利率。
    """
    has_ohlc = isinstance(df, pd.DataFrame) and {"Open", "High", "Low", "Close"}.issubset(df.columns)
    if has_ohlc:
        bars = df[["Open", "High", "Low", "Close"]].dropna().astype(float)
        close = bars["Close"]
        ind = plan_indicators(bars, fast_ma, slow_ma, trend_ma, atr_period)
    else:
        close = _to_close_series(df)
        bars = pd.DataFrame({c: close for c in ("Open", "High", "Low", "Close")})
        ind = plan_indicators(bars, fast_ma, slow_ma, trend_ma, atr_period).assign(atr=risk_tool.atr_from_close(close, period=atr_period))

    def daily(x: pd.Series | float) -> np.ndarray:
        if isinstance(x, pd.Series):
            return x.dropna().reindex(close.index, method="ffill").bfill().to_numpy(float)
        return np.full(len(close), float(x))

    ppy = periods_per_year(close.index)
    warmup = max(slow_ma, trend_ma or 0, atr_period + 1)
    if len(close) <= warmup + 1:
        raise ValueError(f"只有 {len(close)} 天数据，至少要 {warmup + 2} 天才能算出全部指标")
    px, opens, lows = close.to_numpy(), bars["Open"].to_numpy(), bars["Low"].to_numpy()
    atr_v, up, above = ind["atr"].to_numpy(), ind["up"].to_numpy(), ind["above"].to_numpy()
    budget, interest = daily(macro_budget), daily(cash_yield) / ppy
    cost = (fee_bps + slippage_bps) / 10_000.0

    cash, units = initial_capital, 0.0
    pos: dict[str, object] = {}
    trail = high_close = 0.0
    wait_for_high: float | None = None  # 止损后要等收盘超过这个价
    equity, exposure = np.full(len(px), initial_capital), np.zeros(len(px))
    trades: list[dict[str, object]] = []
    entries: list[pd.Timestamp] = []

    def close_position(i: int, raw_px: float, reason: str) -> None:
        nonlocal cash, units
        exit_px = raw_px * (1.0 - cost)
        cash += units * exit_px
        trades.append(pos | {
            "exit_date": close.index[i].strftime("%Y-%m-%d"),
            "exit_price": exit_px,
            "exit_reason": reason,
            "stop_price": trail,
            "r_multiple": risk_tool.r_multiple(pos["entry_price"], pos["initial_stop"], exit_px),
            "pnl": units * (exit_px - pos["entry_price"]),
        })
        units = 0.0

    for i in range(len(px)):
        if i > 0:
            cash *= 1.0 + interest[i - 1]
        if i >= warmup:
            j = i - 1  # 只能用到昨天收盘的信息
            if not up[j] or (wait_for_high is not None and px[j] > wait_for_high):
                wait_for_high = None
            if units > 0:
                trail, high_close, exit_px, reason = hold_day(opens[i], lows[i], px[j], atr_v[j], up[j], trail, high_close, atr_mult)
                if exit_px is not None:
                    close_position(i, exit_px, reason)
                    if reason == "atr_stop":
                        wait_for_high = high_close
            elif up[j] and above[j] and wait_for_high is None and atr_v[j] > 0 and budget[j] > 0:
                entry_px = opens[i] * (1.0 + cost)
                stop = max(entry_px * 0.5, entry_px - atr_mult * atr_v[j])
                size = risk_tool.position_size(cash, risk_pct, entry_px, stop, risk_budget_mult=budget[j])
                units = min(size["units"], cash / entry_px)  # 不加杠杆
                cash -= units * entry_px
                trail, high_close = stop, opens[i]
                entries.append(close.index[i])
                pos = {"entry_date": close.index[i].strftime("%Y-%m-%d"), "entry_price": entry_px, "initial_stop": stop}
                # 只有收盘价时，进场当天的成交价就是收盘价，当天不再判断止损
                if has_ohlc and lows[i] <= trail:
                    close_position(i, min(opens[i], trail), "atr_stop")
                    wait_for_high = high_close
        equity[i] = cash + units * px[i]
        exposure[i] = units * px[i] / equity[i]

    eq = pd.Series(equity, index=close.index, name="equity")
    window = close.index[warmup:]
    window = window[(window >= pd.Timestamp(start or window[0])) & (window <= pd.Timestamp(end or window[-1]))]
    if len(window) < 2:
        raise ValueError(f"统计区间 {start} ~ {end} 内没有数据")
    cash_ret = pd.Series(interest, index=close.index).shift(1, fill_value=0.0).loc[window]
    hold_ret = close.pct_change().loc[window]
    weight = float(pd.Series(exposure, index=close.index).loc[window].mean())
    strategy = _performance(eq.pct_change().loc[window], cash_ret, ppy)
    hold = _performance(hold_ret, cash_ret, ppy)

    trade_df = pd.DataFrame(trades)
    if not trade_df.empty:
        inside = pd.to_datetime(trade_df["entry_date"]).between(window[0], window[-1])
        trade_df = trade_df[inside].reset_index(drop=True)
    r = trade_df["r_multiple"] if not trade_df.empty else pd.Series(dtype=float)

    return strategy | {
        "trades": int(len(r)),
        "entries": sum(window[0] <= d <= window[-1] for d in entries),
        "win_rate": float((r > 0).mean()) if len(r) else 0.0,
        "avg_r": float(r.mean()) if len(r) else 0.0,
        "expectancy_r": float(r.mean()) if len(r) else 0.0,
        "top5_r_share": float(r.nlargest(5).sum() / r.sum()) if len(r) and r.sum() > 0 else float("nan"),
        "avg_exposure": weight,
        "hold": hold,
        "same_exposure": _performance(weight * hold_ret + (1.0 - weight) * cash_ret, cash_ret, ppy),
        "buy_and_hold_return": hold["total_return"],
        "buy_and_hold_mdd": hold["max_drawdown"],
        "period": (window[0].strftime("%Y-%m-%d"), window[-1].strftime("%Y-%m-%d")),
        "true_atr": has_ohlc,
        "open_trade": pos if units > 0 else None,
        "equity_curve": eq,
        "trade_log": trade_df,
    }


def _load_prices(csv_path: Path | None, yf_ticker: str | None, ohlc: bool = False) -> pd.DataFrame | pd.Series:
    """ohlc=True 时尽量返回开高低收；CSV 只有一列价格时返回收盘价序列。"""
    if csv_path is not None:
        df = pd.read_csv(csv_path, na_values=["."])
        idx = pd.to_datetime(df.iloc[:, 0])
        if {"Open", "High", "Low", "Close"}.issubset(df.columns):
            bars = df[["Open", "High", "Low", "Close"]].apply(pd.to_numeric, errors="coerce").set_axis(idx)
            return bars.dropna() if ohlc else bars["Close"].dropna().rename(csv_path.stem)
        s = pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").to_numpy(), index=idx, name=csv_path.stem)
        return s.dropna()
    if yf_ticker is not None:
        return data_tool.yf_ohlc(yf_ticker) if ohlc else data_tool.yf_close(yf_ticker, period="max")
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
        if name != "overfit":
            p.add_argument("--start", type=str, default=None, help="统计区间起点（含）")
            p.add_argument("--end", type=str, default=None, help="统计区间终点（含）")
        if name == "hypothesis":
            p.add_argument("--ma", type=int, default=200)
            p.add_argument("--forward", type=int, default=20)
        elif name == "overfit":
            p.add_argument("--split", type=float, default=0.6)
            p.add_argument("--fee-bps", type=float, default=5.0)
        elif name == "run":
            p.add_argument("--fast", type=int, default=20)
            p.add_argument("--slow", type=int, default=60)
            p.add_argument("--trend-ma", type=int, default=200, help="长期均线过滤；0 表示不用")
            p.add_argument("--atr-mult", type=float, default=2.0)
            p.add_argument("--macro-budget", type=float, default=1.0)
            p.add_argument("--fee-bps", type=float, default=5.0)
            p.add_argument("--slippage-bps", type=float, default=5.0)
            p.add_argument("--tbill", action="store_true", help="闲置现金按 3 个月国库券（FRED DTB3）计息")

    args = parser.parse_args(argv)
    label = args.csv.stem if args.csv else args.yf
    s = _load_prices(args.csv, args.yf, ohlc=args.cmd == "run")

    if args.cmd == "hypothesis":
        res = test_ma_filter_hypothesis(s, ma_window=args.ma, forward_days=args.forward, start=args.start, end=args.end)
        print(f"### D17 假设检验：{label}（{args.ma} 日均线过滤，观察未来 {args.forward} 日）\n")
        for key, name in (("above", "均线之上"), ("below", "均线之下")):
            print(f"- {name}（n={res[f'{key}_count']}）：平均收益 {res[f'{key}_mean_fwd']:+.2%} | 中位 {res[f'{key}_median_fwd']:+.2%}"
                  f" | 胜率 {res[f'{key}_win_rate']:.1%} | 最差一成 ≤ {res[f'{key}_worst_decile']:.1%} | 年化波动率 {res[f'{key}_vol_ann']:.1%}")
        print(f"- 「均线之下」一共分成 {res['below_episodes']} 段，段内的日子互相重叠，不是独立样本")
        return 0

    if args.cmd == "overfit":
        res = scan_ma_overfit(s, split_ratio=args.split, fee_bps=args.fee_bps)
        print(f"### D19 过拟合审计：{label}（共扫描 {res['n_tested']} 组参数，切分日 {res['split_date']}）\n")
        print(f"- 样本内最优参数：SMA({res['best_fast']}, {res['best_slow']})")
        print(f"- 样本内表现：夏普 {res['best_in_sample_sharpe']:.2f} | 累计收益 {res['best_in_sample_return']:+.2%}")
        print(f"- 样本外表现：夏普 {res['out_of_sample_sharpe']:.2f} | 累计收益 {res['out_of_sample_return']:+.2%}")
        print(f"- 同一段样本外：没调过的 SMA(20, 60) 夏普 {res['baseline_oos_sharpe']:.2f} | 100 组的中位 {res['median_oos_sharpe']:.2f}"
              f" | 冠军排在第 {res['oos_rank_pct']:.0%} 百分位")
        print(f"- 样本外退化：夏普 {res['sharpe_degradation']:+.2f} | 收益 {res['return_degradation']:+.2%}")
        return 0

    if args.cmd == "run":
        res = run_trend_backtest(
            s, fast_ma=args.fast, slow_ma=args.slow, trend_ma=args.trend_ma or None, atr_mult=args.atr_mult,
            macro_budget=args.macro_budget, fee_bps=args.fee_bps, slippage_bps=args.slippage_bps,
            cash_yield=data_tool.fred("DTB3") / 100.0 if args.tbill else 0.0, start=args.start, end=args.end,
        )
        rule = f"SMA {args.fast}/{args.slow}" + (f" + {args.trend_ma} 日过滤" if args.trend_ma else "")
        print(f"### D20 双层趋势回测：{label}（{rule}，ATR×{args.atr_mult}，宏观预算 {args.macro_budget:.0%}）\n")
        print(f"{res['period'][0]} → {res['period'][1]}，{'真实 ATR，盘中止损' if res['true_atr'] else '只有收盘价，ATR 为近似值（偏小）'}\n")
        print("| | 年化 | 最大回撤 | 超额夏普 | 平均仓位 |\n|---|---:|---:|---:|---:|")
        for name, r, w in (("策略", res, res["avg_exposure"]), ("一直满仓拿着", res["hold"], 1.0),
                           ("一直拿着同样多的仓位", res["same_exposure"], res["avg_exposure"])):
            print(f"| {name} | {r['cagr']:+.1%} | {r['max_drawdown']:.1%} | {r['sharpe']:.2f} | {w:.0%} |")
        print(f"\n- 交易次数：{res['trades']} | 胜率：{res['win_rate']:.1%} | 平均 R：{res['avg_r']:+.2f}R | 最好的 5 笔占总 R 的 {res['top5_r_share']:.0%}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
