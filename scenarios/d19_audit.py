"""D19：同一条规则，偷看一天和不偷看；一份假报告一层一层剥开。

对应讲义：lessons/week3-trading-toolkit/day19.md M1、M4；day19-extras/02
运行：uv run python -m scenarios.d19_audit           # 写死的数字，离线可复现
      uv run python -m scenarios.d19_audit --live    # 从 yfinance 重算
来源：yfinance 复权收盘价，到 2026-12-18，2026-12-24 拉取。空仓不计利息，夏普没有减去国库券，只用来比较三种算法。
"""

import sys

# 规则：收盘高于 5 日均线就持有。（年化, 最大回撤, 夏普）：偷看当天 / 第二天执行 / 再加成本；一直拿着的（年化, 夏普）
PEEK = {"SPY": ((1.155, -.04, 6.6), (.016, -.66, .20), (-.004, -.73, .02), (.106, .64)),
        "GLD": ((1.182, -.04, 6.7), (.050, -.31, .44), (.017, -.41, .19), (.096, .59)),
        "BTC": ((21.98, -.15, 7.4), (.604, -.63, 1.26), (.398, -.69, .96), (.456, .90))}
# BTC 2025 年扫 100 组参数的冠军（25, 40）：（收益, 最大回撤, 夏普）
LAYERS = [("报告原样：一年、偷看当天、零成本、100 组里挑冠军", .289, -.15, 1.2), ("改成第二天执行", .114, -.15, .6),
          ("加上单边 15bp 成本", .089, -.15, .5), ("同一组参数放到 2026 年", -.264, -.31, -1.2)]
HOLD = {"2025": -.073, "2026": -.478}


def survivors(n: int = 100, years: int = 10, vol: float = .35, floor: float = .3, seed: int = 0) -> tuple[int, float, float]:
    """n 只没有任何优势的股票，跌破起点的 floor 就退市。返回（还活着几只, 活着的平均年化, 全部平均年化）。"""
    import numpy as np

    z = np.random.default_rng(seed).normal(-vol**2 / 2 / 252, vol / 252**.5, (n, years * 252))
    path = np.exp(np.cumsum(z, axis=1))
    dead = path.min(axis=1) < floor
    end = np.where(dead, floor, path[:, -1])
    return int((~dead).sum()), float(end[~dead].mean() ** (1 / years) - 1), float(end.mean() ** (1 / years) - 1)


def ma_rule(close, on, lag: int, bps: float, start=None, end=None):
    from tools.backtest import periods_per_year

    ppy, pos = periods_per_year(close.index), on.astype(float).shift(lag).fillna(0)
    r = (pos * close.pct_change() - pos.diff().abs().fillna(0) * bps / 1e4).loc[start:end].dropna()
    eq = (1 + r).cumprod()
    total = float(eq.iloc[-1] - 1)
    return total, float((1 + total) ** (ppy / len(r)) - 1), float((eq / eq.cummax() - 1).min()), float(r.mean() / r.std() * ppy**.5)


def live() -> dict[str, object]:
    from scenarios import _w3 as w

    out: dict[str, object] = {}
    for k in w.TICKERS:
        c = w.bars(k)["Close"]
        on = c > c.rolling(5).mean()
        out[k] = [tuple(round(v, 3) for v in ma_rule(c, on, lag, bps, c.index[5])[1:]) for lag, bps in ((0, 0), (1, 0), (1, w.COST_BPS[k]))]
    c = w.bars("BTC")["Close"]
    fast, slow = (5, 8, 10, 12, 15, 18, 20, 25, 30, 35), (40, 50, 60, 70, 80, 90, 100, 120, 150, 180)
    sig = {(f, s): c.rolling(f).mean() > c.rolling(s).mean() for f in fast for s in slow}
    y25, y26 = ("2025-01-01", "2025-12-31"), ("2026-01-01", None)
    best = max(sig, key=lambda p: ma_rule(c, sig[p], 0, 0, *y25)[3])
    out["champion"] = best
    out["layers"] = [tuple(round(v, 3) for v in ma_rule(c, sig[best], lag, bps, *y)) for lag, bps, y in ((0, 0, y25), (1, 0, y25), (1, 15, y25), (1, 15, y26))]
    return out


def main() -> None:
    print("### ① 收盘高于 5 日均线就持有，三种算法\n\n| 标的 | 用今天的信号吃今天的涨跌 | 第二天才执行 | 再加成本 | 一直拿着 |\n|---|---:|---:|---:|---:|")
    for k, (a, b, c, h) in PEEK.items():
        cells = " | ".join(f"年化 {x[0]:+.0%}，夏普 {x[2]:.1f}" for x in (a, b, c))
        print(f"| {k} | {cells} | 年化 {h[0]:+.0%}，夏普 {h[1]:.1f} |")
    print("\n### ② 剥开一份 BTC 报告\n\n| 做到哪一步 | 收益 | 最大回撤 | 夏普 |\n|---|---:|---:|---:|")
    for name, r, d, s in LAYERS:
        print(f"| {name} | {r:+.1%} | {d:.0%} | {s:.1f} |")
    print(f"\n一直拿着 BTC：2025 年 {HOLD['2025']:+.1%}，2026 年到 12-18 {HOLD['2026']:+.1%}")
    n, alive, every = survivors()
    print(f"\n### ③ 100 只没有优势的股票，十年后（模拟）\n\n还活着 {n} 只，它们平均年化 {alive:+.1%}；把退市的也算上 {every:+.1%}")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
