"""D17：胜率、期望值和连亏。

对应讲义：lessons/week3-trading-toolkit/day17.md M4
运行：uv run python -m scenarios.d17_expectancy
①③ 是示例和模拟；② 来自交易计划原文的回测（D20 用同一套），到 2026-12-18，用 scenarios.d20_checkup --live 可重算。
"""

import numpy as np

# （笔数, 胜率, 平均每笔 R, 赢家平均 R, 输家平均 R, ≥3R 的占比, 最大一笔 R, 最好 5 笔占全部 R 的比例, 最长连亏）
TRADES = {"SPY": (217, .429, .06, 1.02, -.66, .014, 4.8, 1.25, 8), "GLD": (103, .456, .39, 1.76, -.76, .097, 4.7, .51, 4),
          "BTC": (68, .603, 1.52, 3.03, -.77, .206, 18.3, .52, 4)}


def expectancy(win_rate: float, avg_win: float, avg_loss: float) -> float:
    """平均每笔赚几 R。avg_loss 填正数。"""
    return win_rate * avg_win - (1 - win_rate) * avg_loss


def streak_probability(loss_rate: float, streak: int, trades: int, trials: int = 20_000, seed: int = 0) -> float:
    """trades 笔里，至少出现一次连亏 streak 笔的概率。"""
    lose = np.random.default_rng(seed).random((trials, trades)) < loss_rate
    run, best = np.zeros(trials, int), np.zeros(trials, int)
    for i in range(trades):
        run = np.where(lose[:, i], run + 1, 0)
        best = np.maximum(best, run)
    return float((best >= streak).mean())


def main() -> None:
    print("### ① 哪套规则更好（示例）\n\n| 规则 | 胜率 | 赢时赚 | 输时亏 | 平均每笔 |\n|---|---:|---:|---:|---:|")
    for n, w, a, b in (("甲", .70, .5, 1.5), ("乙", .40, 2.2, 1.0), ("乙，去掉大赢家", .40, 1.4, 1.0)):
        print(f"| {n} | {w:.0%} | {a}R | {b}R | {expectancy(w, a, b):+.2f}R |")
    print("\n### ② 交易计划的规则，真实历史上每一笔\n\n| 标的 | 笔数 | 胜率 | 平均每笔 | 赢 / 输平均 | ≥3R 占比 | 最好 5 笔占总 R | 最长连亏 |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, (n, w, r, a, b, big, _, top, s) in TRADES.items():
        print(f"| {k} | {n} | {w:.0%} | {r:+.2f}R | {a:+.2f} / {b:+.2f} | {big:.0%} | {top:.0%} | {s} |")
    print("\n### ③ 胜率 43% 的规则，做 20 笔，至少连亏几笔的概率（模拟）\n\n| 连亏 | 概率 |\n|---:|---:|")
    for s in (3, 4, 5, 6):
        print(f"| ≥{s} | {streak_probability(.57, s, 20):.0%} |")


if __name__ == "__main__":
    main()
