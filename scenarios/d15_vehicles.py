"""D15：同一个观点，装进四种工具，结局差多少。

对应讲义：lessons/week3-trading-toolkit/day15.md M1–M3；day15-extras/01
运行：uv run python -m scenarios.d15_vehicles
全部是示例数字（合约乘数和 2026-12-18 收盘价除外）。单位：美元；收益用小数。
"""

import math

TWO_DAY = [.10, 1 / 1.10 - 1]  # 先涨 10%，再跌回原点
# 20 天震荡、最后 +5%：19 天里 ±3.5% 来回，最后一天补到 +5%
CHOP = [.035, -.033] * 9 + [.035]
CHOP.append(1.05 / math.prod(1 + r for r in CHOP) - 1)
TREND = [1.05 ** (1 / 20) - 1] * 20  # 同样 +5%，每天匀速

# 合约乘数来自 CME 合约规格；价格是 2026-12-18 收盘（yfinance ^GSPC、GC=F）
FUTURES = {"标普 E-mini（ES）": (50, 7295.36), "微型标普（MES）": (5, 7295.36),
           "黄金（GC）": (100, 3678.90), "微型黄金（MGC）": (10, 3678.90)}


def leveraged_etf(path: list[float], k: float) -> float:
    """每天收盘把杠杆调回 k 倍：每天的收益是当天指数的 k 倍，再连乘。不计费用。"""
    v = 1.0
    for r in path:
        v *= 1 + k * r
    return v - 1


def perp(path: list[float], k: float, funding_8h: float, maintenance: float = .005) -> tuple[float, int | None]:
    """k 倍永续多单，开仓后不再调整。返回（对保证金的收益, 第几天被强平）。按收盘判断，忽略盘中。"""
    price, margin = 1.0, 1.0
    for day, r in enumerate(path, 1):
        price *= 1 + r
        margin -= k * price * funding_8h * 3  # 资金费率按名义价值收
        equity = margin + k * (price - 1)
        if equity <= maintenance * k * price:
            return -1.0, day
    return margin + k * (price - 1) - 1, None


def after_tax(gain: float, rate: float) -> float:
    return gain * (1 - rate)


def total(path: list[float]) -> float:
    return leveraged_etf(path, 1)


def main() -> None:
    print("### ① 两天：先涨 10%，再跌回原点（示例）\n\n| 倍数 | 第 1 天 | 第 2 天 | 两天合计 |\n|---:|---:|---:|---:|")
    for k in (1, 2, 3):
        print(f"| {k} | {k * TWO_DAY[0]:+.1%} | {k * TWO_DAY[1]:+.1%} | {leveraged_etf(TWO_DAY, k):+.2%} |")
    print("\n### ② 20 天，指数都是 +5%（示例）\n\n| 工具 | 来回震荡 | 匀速上涨 |\n|---|---:|---:|")
    print(f"| 1 倍 ETF | {total(CHOP):+.1%} | {total(TREND):+.1%} |")
    print(f"| 3 倍每日重置 ETF | {leveraged_etf(CHOP, 3):+.1%} | {leveraged_etf(TREND, 3):+.1%} |")
    for f in (.0001, .0003):
        (a, _), (b, _) = perp(CHOP, 5, f), perp(TREND, 5, f)
        print(f"| 5 倍永续，费率 {f:.2%}/8 小时 | {a:+.1%} | {b:+.1%} |")
    print("\n### ③ 5 倍永续，先跌 20% 再全部收回（示例）\n")
    dip = [-.10, -.1112, .125, 1 / (.9 * .8888 * 1.125) - 1]
    r, day = perp(dip, 5, .0001)
    print(f"指数回到原价；永续 {r:+.0%}，第 {day} 天被强平；1 倍 ETF 回到原价。")
    print("\n### ④ 一张期货合约有多大（2026-12-18）\n\n| 合约 | 每点 / 每盎司 | 一张的名义价值 | 指数动 1%，盈亏 |\n|---|---:|---:|---:|")
    for name, (m, p) in FUTURES.items():
        print(f"| {name} | {m} | {m * p:,.0f} | {m * p * .01:,.0f} |")
    print("\n### ⑤ 赚了 10,000，税后剩多少（示例：普通所得税率 32%，长期资本利得 15%）\n\n| 情形 | 税率 | 税后 |\n|---|---:|---:|")
    for name, t in (("持有不到一年，任何一种", .32), ("持有超过一年，股票 ETF", .15), ("持有超过一年，黄金 ETF（收藏品上限）", .28)):
        print(f"| {name} | {t:.0%} | {after_tax(10_000, t):,.0f} |")


if __name__ == "__main__":
    main()
