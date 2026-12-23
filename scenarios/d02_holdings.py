"""D02 我的持仓 demo · 一个示例国债类组合的利率风险，几乎全部来自长久期那一小块。

对应讲义：lessons/week1-money-plumbing/day02.md M7（连接我的交易）
运行：uv run python -m scenarios.d02_holdings
单位：美元（示例组合，不是建议）。收益率沿用 d02_breakeven 的示例曲线，1 年期国库券示例 3.3%，均按面值附近买入。

票息垫子（Carry Cushion）：持有一年拿到的票息，最多能抵消多少 bp 的收益率上行 ≈ 收益率 ÷ 修正久期。
股票、黄金、BTC 没有合同现金流，这里不硬算久期（见讲义 M7 的待检验假设）。
"""

from tools.pricing import bond_price, modified_duration

# (名称, 金额, 期限年, 收益率, 票面利率)
HOLDINGS = [
    ("1 年期国库券（T-bill）", 40_000, 1, 0.033, 0.0),
    ("短期国债（2Y）", 30_000, 2, 0.035, 0.035),
    ("长期国债（30Y）", 30_000, 30, 0.045, 0.045),
]
SHOCK = 0.01


def position(amount: float, years: int, y: float, coupon: float) -> dict[str, float]:
    p0 = bond_price(100, coupon, y, years)
    md = modified_duration(100, coupon, y, years)
    return {
        "修正久期": md,
        "+100bp 损益": amount * (bond_price(100, coupon, y + SHOCK, years) / p0 - 1),
        "−100bp 损益": amount * (bond_price(100, coupon, y - SHOCK, years) / p0 - 1),
        "票息垫子bp": y / md * 10_000,
    }


def analyse() -> dict[str, dict[str, float]]:
    return {name: {"金额": amt, **position(amt, yrs, y, c)} for name, amt, yrs, y, c in HOLDINGS}


def main() -> dict[str, dict[str, float]]:
    res = analyse()
    total = sum(r["金额"] for r in res.values())
    loss = sum(r["+100bp 损益"] for r in res.values())
    print("| 持仓（示例） | 金额 | 修正久期 | +100bp 损益 | −100bp 损益 | 一年票息垫子 | 占 +100bp 亏损 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, r in res.items():
        print(f"| {name} | {r['金额']:,.0f} | {r['修正久期']:.2f} | {r['+100bp 损益']:+,.0f} | {r['−100bp 损益']:+,.0f} | "
              f"{r['票息垫子bp']:,.0f}bp | {r['+100bp 损益'] / loss:.0%} |")
    dur = sum(r["金额"] * r["修正久期"] for r in res.values()) / total
    long_ = res["长期国债（30Y）"]
    print(f"""| **组合** | **{total:,.0f}** | **{dur:.2f}** | **{loss:+,.0f}** | **{sum(r['−100bp 损益'] for r in res.values()):+,.0f}** | | 100% |

## 要点
- 长期国债只占 {long_['金额'] / total:.0%} 的金额，却贡献了 +100bp 亏损的 {long_['+100bp 损益'] / loss:.0%}：组合的利率风险看久期，不看金额。
- 一年票息垫子：30Y 只有约 {long_['票息垫子bp']:.0f}bp，也就是收益率一年内上行超过这个数，全年票息就被价格下跌吃掉；2Y 约 {res['短期国债（2Y）']['票息垫子bp']:.0f}bp。
- 组合修正久期约 {dur:.2f}：收益率 +100bp，组合约亏 {dur:.1f}%（实际 {loss / total:+.2%}，凸性让实际略少）。
- 这是机制演示，不是配置建议：买什么、买多少由你自己决定。
""")
    return res


if __name__ == "__main__":
    main()
