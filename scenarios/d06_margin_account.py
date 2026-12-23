"""D06 M2、进阶 01：券商 Margin 账户与永续合约。同样跌 35%，无杠杆和 2 倍杠杆的结局差在哪？

运行：uv run python -m scenarios.d06_margin_account
单位：美元，全部为示例数字。维持保证金按 FINRA Rule 4210 的 25% 下限，券商自己的要求通常更高。
简化：触线后一次卖光；现实中券商可以只卖到重新达标，也可以不等你补钱就卖。
"""

from tools.ledger import A, E, L, Ledger


def trigger_drop(leverage: float, maintenance: float) -> float:
    """标的从建仓价跌多少会触线：权益 / 市值 = maintenance。"""
    loan = 1 - 1 / leverage
    return 1 - loan / (1 - maintenance)


def sale_to_restore(assets: float, loan: float, maintenance: float) -> float:
    """不补钱、只靠卖出回到维持保证金，最少要卖多少（卖出所得全部还款，忽略费用）。"""
    return max(0.0, assets - (assets - loan) / maintenance)


def funding_drag(leverage: float, rate_per_8h: float, days: int = 365) -> float:
    """永续合约资金费率（多头付）占保证金的比例：费率按名义仓位收，所以要乘杠杆。"""
    return leverage * rate_per_8h * 3 * days


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for name in ["投资者(无杠杆)", "投资者(2x杠杆)", "券商"]:
        lg.add_entity(name)
    lg.post("期初建仓：无杠杆 10,000 买 SPY；2x 杠杆 10,000 自有 + 10,000 融资买 SPY", [
        A("投资者(无杠杆)", "SPY", 10_000), E("投资者(无杠杆)", "净资产", 10_000),
        A("投资者(2x杠杆)", "SPY", 20_000), L("投资者(2x杠杆)", "融资借款", 10_000), E("投资者(2x杠杆)", "净资产", 10_000),
        A("券商", "融资融出债权", 10_000), E("券商", "股本", 10_000),
    ])
    lg.post("SPY 下跌 25%：无杠杆亏 25%，2x 杠杆净资产腰斩（−50%）", [
        A("投资者(无杠杆)", "SPY", -2_500), E("投资者(无杠杆)", "未实现盈亏", -2_500),
        A("投资者(2x杠杆)", "SPY", -5_000), E("投资者(2x杠杆)", "未实现盈亏", -5_000),
    ])
    lg.post("SPY 累计跌 35%：2x 杠杆维持保证金率跌破 25%（3,000/13,000 = 23.1%）", [
        A("投资者(无杠杆)", "SPY", -1_000), E("投资者(无杠杆)", "未实现盈亏", -1_000),
        A("投资者(2x杠杆)", "SPY", -2_000), E("投资者(2x杠杆)", "未实现盈亏", -2_000),
    ])
    lg.post("券商强平：卖出全部 13,000 SPY 偿还 10,000 融资借款，剩 3,000 现金锁定亏损", [
        A("投资者(2x杠杆)", "SPY", -13_000), A("投资者(2x杠杆)", "现金", 3_000), L("投资者(2x杠杆)", "融资借款", -10_000),
        A("券商", "融资融出债权", -10_000), A("券商", "现金", 10_000),
    ])

    print("## 2x Margin 触线跌幅（示例）\n\n| 维持保证金 | 标的跌多少触线 |\n|---:|---:|")
    for m in (0.25, 0.30, 0.40):
        print(f"| {m:.0%} | {trigger_drop(2, m):.1%} |")
    a, b = lg.entity("投资者(无杠杆)").total("equity"), lg.entity("投资者(2x杠杆)").total("equity")
    print(f"\n- 累计跌 35% 后：无杠杆净资产 {a:,.0f}（仍持有 SPY）；2x 杠杆被强平后只剩 {b:,.0f} 现金，之后的反弹与它无关。")
    print(f"- 券商若只卖到刚好达标（25%）：最少卖 {sale_to_restore(13_000, 10_000, 0.25):,.0f}，而不是全部 13,000。")
    print("\n## 永续合约多头（维持保证金 0.5%，示例）\n\n| 杠杆 | 跌多少强平 | 资金费率 0.01%/8 小时，持有 30 天占保证金 |\n|---:|---:|---:|")
    for k in (3, 5, 10, 20, 50):
        print(f"| {k}x | {trigger_drop(k, 0.005):.2%} | {funding_drag(k, 0.0001, 30):.1%} |")
    return lg


if __name__ == "__main__":
    main()
