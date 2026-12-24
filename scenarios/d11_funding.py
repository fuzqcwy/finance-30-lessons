"""D11 主线：永续合约的资金费率，谁付给谁，占本金多少。

对应讲义：lessons/week2-asset-pricing/day11.md M4
运行：uv run python -m scenarios.d11_funding
全部是示例数字：保证金 10,000 美元，每 8 小时结算一次，按名义仓位收。
"""

MARGIN = 10_000.0


def annualize(rate_8h: float) -> float:
    return rate_8h * 3 * 365


def cost(rate_8h: float, leverage: float, days: int, margin: float = MARGIN) -> tuple[float, float]:
    """多头 days 天付出的（金额，占保证金比例）。费率为负时是收到。"""
    paid = margin * leverage * rate_8h * 3 * days
    return paid, paid / margin


def main() -> None:
    print("### ① 费率换成年化，再乘杠杆（示例）\n\n| 每 8 小时 | 年化（占名义） | 5 倍多头：30 天付 | 占保证金 | 10 倍多头：30 天占保证金 |\n|---:|---:|---:|---:|---:|")
    for r in (-.0001, .0001, .0005, .0010):
        paid, share = cost(r, 5, 30)
        print(f"| {r:+.2%} | {annualize(r):+.1%} | {paid:+,.0f} | {share:+.1%} | {cost(r, 10, 30)[1]:+.1%} |")
    paid, _ = cost(.0001, 5, 1)
    print(f"\n### ② 一天的账\n\n5 倍多头，名义 {MARGIN * 5:,.0f}：每天付 {paid:.0f}，对面的空头合计收 {paid:.0f}。交易所只是转手（手续费另算）。")


if __name__ == "__main__":
    main()
