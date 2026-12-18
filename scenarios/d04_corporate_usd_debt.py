"""D4 你是一家要融资、要付息的非美上市公司：发美元债、发人民币债、还是发美元债 + 交叉货币互换（CCS）？

运行：uv run python -m scenarios.d04_corporate_usd_debt
单位：百万；利率、汇率都是示例数字。三家公司除融资方式外完全相同，收入都是人民币。
"""

from tools.ledger import A, E, L, OFF, Ledger

S0 = 7.20
S1 = 7.92                 # 美元升值 10%
USD_COUPON = 0.050        # 美元债票息
CNY_COUPON = 0.025        # 人民币债票息
CCS_CNY_LEG = 0.029       # CCS 里支付的人民币固定利率（含基差成本）
USD_AMT = 100.0

CORPS = ["甲·美元债不对冲", "乙·人民币债", "丙·美元债+CCS"]


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0, "CNY": 1 / S0})
    for c in CORPS:
        lg.add_entity(c, base="CNY")
        lg.post("期初", [A(c, "现金", 200), E(c, "股本", 200)])
    cny_amt = USD_AMT * S0

    lg.step("融资 720 人民币等值", [
        A(CORPS[0], "现金", cny_amt), L(CORPS[0], "美元债", USD_AMT, "USD"),
        A(CORPS[1], "现金", cny_amt), L(CORPS[1], "人民币债", cny_amt),
        A(CORPS[2], "现金", cny_amt), L(CORPS[2], "美元债", USD_AMT, "USD"),
        OFF(CORPS[2], "CCS：到期收回美元本金", USD_AMT, "USD"),
        OFF(CORPS[2], "CCS：到期支付人民币本金", cny_amt),
    ])

    lg.step("建厂：钱全部变成人民币资产", [
        x for c in CORPS for x in (A(c, "现金", -cny_amt), A(c, "工厂", cny_amt))
    ])

    lg.fx_move("CNY", 1 / S1, f"美元升值 10%：USDCNY {S0} → {S1}")

    mtm = USD_AMT * (S1 - S0)
    lg.step("丙公司的 CCS 按公允价值计量：美元升值让互换变成资产", [
        A(CORPS[2], "衍生品公允价值", mtm), E(CORPS[2], "衍生品收益", mtm),
    ], show=[CORPS[2]])

    usd_cpn = USD_AMT * USD_COUPON
    lg.step("第一年付息", [
        A(CORPS[0], "现金", -usd_cpn * S1), E(CORPS[0], "利息费用", -usd_cpn * S1),
        A(CORPS[1], "现金", -cny_amt * CNY_COUPON), E(CORPS[1], "利息费用", -cny_amt * CNY_COUPON),
        # 丙：CCS 对手方付来美元票息 → 转付债券持有人；自己只付人民币利息
        A(CORPS[2], "现金", -cny_amt * CCS_CNY_LEG), E(CORPS[2], "利息费用", -cny_amt * CCS_CNY_LEG),
    ])

    print("## 对比\n\n| 公司 | 权益 | 负债 | 负债/权益 | 第一年利息（人民币） |\n|---|---:|---:|---:|---:|")
    interest = {CORPS[0]: usd_cpn * S1, CORPS[1]: cny_amt * CNY_COUPON, CORPS[2]: cny_amt * CCS_CNY_LEG}
    for c in CORPS:
        ent = lg.entity(c)
        eq, debt = ent.total("equity"), ent.total("liabilities")
        print(f"| {c} | {eq:,.1f} | {debt:,.1f} | {debt / eq:,.2f}x | {interest[c]:,.1f} |")
    print(f"""
## 要点
- 甲：常见理由是在岸借不到、或境外市场给的额度更大期限更长；代价是收入是人民币、负债是美元（货币错配）。美元升值 10% 直接吃掉 {mtm:,.0f} 权益，
  利息也变贵。杠杆率飙升 → 触发债务条款 / 评级下调 → 汇率风险变成了信用风险（参考 2021–22 年中资地产美元债）。
- 乙：最干净，但取决于本地债市能不能、愿不愿意借给你这么多钱。
- 丙：借到了美元市场的深度，又把风险换回人民币；代价是 CCS 里的基差和对手方信用、保证金需求。
- 练习：如果美元反而贬值 10%，丙公司要给 CCS 对手方交保证金，现金从哪来？把表画出来。
""")
    return lg


if __name__ == "__main__":
    main()
