"""D10 主线：黄金不付利息，持有它放弃了什么；以及「水平相关」为什么会骗人。

对应讲义：lessons/week2-asset-pricing/day10.md M1、M3
运行：uv run python -m scenarios.d10_opportunity_cost
全部是示例数字。第 ② 部分是人造数据：每个月金价都严格地「利率升就少涨、利率降就多涨」，另外有一个买家每月稳定推高 3%。
"""

import numpy as np

REAL_YIELDS = (-.01, 0.0, .01, .02, .03)
RATE_STEPS = (.3, .3, -.2)          # 实际利率每月变动（百分点），循环
STEADY_BUYER, SENSITIVITY = 3.0, 8.0  # 稳定买家每月推高 3%；利率每 +1 个百分点，当月少涨 8%


def tips_growth(real_yield: float, years: int = 10) -> float:
    """1 美元购买力，按实际利率滚 years 年后变成多少。黄金要打平，扣掉通胀后也得涨到这个数。"""
    return (1 + real_yield) ** years


def toy_series(months: int = 24) -> tuple[np.ndarray, np.ndarray]:
    dy = np.array([RATE_STEPS[i % 3] for i in range(months)])
    gold = 100 * np.cumprod(1 + (STEADY_BUYER - SENSITIVITY * dy) / 100)
    return np.cumsum(dy) - 1.0, gold


def toy_correlations() -> tuple[float, float]:
    """（水平相关，变化相关）。"""
    y, g = toy_series()
    return float(np.corrcoef(y, g)[0, 1]), float(np.corrcoef(np.diff(y), np.diff(g) / g[:-1])[0, 1])


def main() -> None:
    print("### ① 10 年里，黄金要涨多少才追得上通胀保值国债（示例，都已扣掉通胀）\n\n| 实际利率 | 10,000 美元的购买力变成 | 黄金要实际上涨 |\n|---:|---:|---:|")
    for y in REAL_YIELDS:
        print(f"| {y:.0%} | {10_000 * tips_growth(y):,.0f} | {tips_growth(y) - 1:+.1%} |")
    y, g = toy_series()
    print("\n### ② 人造数据：利率一路升，金价也一路升（示例）\n\n| 月 | 实际利率 | 当月变动 | 金价 | 当月涨跌 |\n|---:|---:|---:|---:|---:|")
    for i in (1, 2, 3, 4, 5, 6):
        print(f"| {i} | {y[i]:.1f}% | {y[i] - y[i - 1]:+.1f} | {g[i]:.1f} | {g[i] / g[i - 1] - 1:+.1%} |")
    lv, ch = toy_correlations()
    print(f"\n24 个月：利率 {y[0]:.1f}% → {y[-1]:.1f}%，金价 {g[0]:.1f} → {g[-1]:.1f}。水平相关 {lv:+.2f}，变化相关 {ch:+.2f}。")


if __name__ == "__main__":
    main()
