"""D10 进阶：黄金 ETF 的管理费、黄金期货的升水，各要花多少钱。

对应讲义：lessons/week2-asset-pricing/day10-extras/02
运行：uv run python -m scenarios.d10_extras
全部是示例数字：金价 4,000 美元/盎司，美元利率 4%，ETF 年费 0.40%。
"""

SPOT, RATE, FEE = 4000.0, .04, .004


def etf_ounces(years: int, fee: float = FEE) -> float:
    """每份 ETF 对应的黄金，会因为卖金付管理费而慢慢变少。起点 1 盎司。"""
    return (1 - fee) ** years


def futures_price(months: int, spot: float = SPOT, rate: float = RATE) -> float:
    """借钱买现货放到到期的成本，和 D04 的远期价是同一个道理（忽略仓储费）。"""
    return spot * (1 + rate * months / 12)


def main() -> None:
    print("### ① ETF 年费 0.40%（示例）\n\n| 年数 | 每份剩下的黄金 |\n|---:|---:|")
    for n in (1, 5, 10, 20):
        print(f"| {n} | {etf_ounces(n):.1%} |")
    f = futures_price(6)
    print(f"\n### ② 6 个月期货（示例）\n\n现货 {SPOT:,.0f}，期货 {f:,.0f}，贵 {f - SPOT:,.0f}（{f / SPOT - 1:.1%}）。到期时金价没动，买期货的人亏 {f - SPOT:,.0f}；他没有付出现货的本金，那笔现金同期可以拿到差不多的利息。")


if __name__ == "__main__":
    main()
