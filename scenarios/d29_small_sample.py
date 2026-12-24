"""D29：二三十笔交易能说明什么：胜率的范围、平均 R 的范围、运气好的机会。

对应讲义：lessons/week4-live-practice/day29.md M1、M3；day29-extras/01
运行：uv run python -m scenarios.d29_small_sample           # 离线可复现
      uv run python -m scenarios.d29_small_sample --live    # 用真实的 217 笔重算 ②
② 从 D20 的 SPY 回测（217 笔，标准差 1.06R）里反复抽样，把平均值平移成 0 或 +0.2R；抽 20,000 次，固定种子。
"""

import sys
from math import sqrt

# （真实平均 R, 笔数）→ 平均 R 的 5%、95% 位置，算出来是正数的机会
DRAWS = {(0.0, 12): (-.47, .53, .48), (0.0, 30): (-.30, .33, .49), (0.0, 100): (-.17, .18, .49), (0.0, 400): (-.08, .09, .50),
         (.2, 12): (-.27, .73, .73), (.2, 30): (-.10, .53, .85), (.2, 100): (.03, .38, .98), (.2, 400): (.12, .29, 1.0)}


def win_rate_range(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """胜率的 95% 范围（Wilson 区间）。"""
    p, d = wins / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def live() -> dict[tuple[float, int], tuple[float, ...]]:
    import numpy as np

    from scenarios import _w3 as w
    from tools.backtest import run_trend_backtest

    r = run_trend_backtest(w.bars("SPY"), fee_bps=w.COST_BPS["SPY"], slippage_bps=0)["trade_log"]["r_multiple"].to_numpy()
    out = {}
    for true, n in DRAWS:
        m = np.random.default_rng(0).choice(r - r.mean() + true, (20_000, n)).mean(axis=1)
        out[true, n] = tuple(round(float(x), 2) for x in (*np.quantile(m, [.05, .95]), (m > 0).mean()))
    return out


def main() -> None:
    print("### ① 胜率 50%，真实胜率可能在哪里（95% 范围）\n\n| 笔数 | 范围 |\n|---:|---|")
    for n in (12, 30, 100, 400):
        a, b = win_rate_range(n // 2, n)
        print(f"| {n} | {a:.0%} – {b:.0%} |")
    print("\n### ② 平均每笔 R，算出来会落在哪里\n\n| 规则真实的平均 | 笔数 | 九成情况落在 | 算出来是正数的机会 |\n|---:|---:|---|---:|")
    for (true, n), (a, b, pos) in DRAWS.items():
        print(f"| {true:+.1f}R | {n} | {a:+.2f} – {b:+.2f}R | {pos:.0%} |")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
