"""D19 进阶：夏普要多少年才看得清；用全部历史定「极端」门槛，偷看了多少。

对应讲义：lessons/week3-trading-toolkit/day19-extras/01、02
运行：uv run python -m scenarios.d19_extras
① 是公式加模拟（示例，每年 252 天、收益互相独立）；② SPY 复权收盘价，yfinance，到 2026-12-18，--live 可重算。
"""

import sys

import numpy as np

# 标普 20 日波动「超过平均 + 2 个标准差」的天数。（用全部历史的门槛, 只用当天以前的门槛, 两边判断不同的天数, 总天数）
EXTREME = (289, 537, 284, 8007)


def years_needed(sharpe: float, z: float = 1.96) -> float:
    """夏普的标准误约为 1/√年数（夏普不大时）。要让 夏普 − z × 误差 > 0，需要几年。"""
    return (z / sharpe) ** 2


def luck_share(sharpe: float, years: int, paths: int = 4000, seed: int = 0) -> float:
    """真实夏普为 sharpe 的策略，跑 years 年后，仍然显示亏钱（平均收益 ≤ 0）的比例。"""
    x = np.random.default_rng(seed).normal(sharpe / 252**.5, 1, (paths, years * 252)).mean(axis=1)
    return float((x <= 0).mean())


def live() -> tuple[int, int, int, int]:
    from scenarios._w3 import bars

    v = bars("SPY")["Close"].pct_change().rolling(20).std().dropna()
    peek = v > v.mean() + 2 * v.std()
    past = v > (v.expanding(504).mean() + 2 * v.expanding(504).std()).shift(1)
    ok = v.expanding(504).mean().shift(1).notna()
    return int(peek[ok].sum()), int(past[ok].sum()), int((peek != past)[ok].sum()), int(ok.sum())


def main() -> None:
    print("### ① 真实夏普是多少，要几年才看得清（示例）\n\n| 真实夏普 | 需要几年 | 做 3 年，看着还是亏的机会 | 做 10 年 |\n|---:|---:|---:|---:|")
    for s in (.3, .5, 1.0, 2.0):
        print(f"| {s} | {years_needed(s):.0f} | {luck_share(s, 3):.0%} | {luck_share(s, 10):.0%} |")
    a, b, d, n = EXTREME
    print(f"\n### ② 「波动异常高」的日子（SPY，{n:,} 天）\n\n用全部历史定门槛：{a} 天；只用当天以前的数据定门槛：{b} 天；两种判断不一致：{d} 天")


if __name__ == "__main__":
    print(live()) if "--live" in sys.argv else main()
