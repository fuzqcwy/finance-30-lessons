"""D2 利率与债券价格直觉：收益率与价格反向变动、久期差异，以及 10 倍杠杆银行的久期错配冲击。

运行：uv run python -m scenarios.d02_bond_duration
单位：百万美元（示例数字；对比 2Y 短债、30Y 长债与 10 倍杠杆银行持有 10Y 国债）
"""

from tools import pricing
from tools.ledger import A, E, L, Ledger

FACE = 100.0
COUPON = 0.04
Y0 = 0.04
Y_UP = 0.05
Y_DOWN = 0.03


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    lg.add_entity("短债基金(2Y)", base="USD")
    lg.add_entity("长债基金(30Y)", base="USD")
    lg.add_entity("商业银行(10Y杠杆)", base="USD")

    lg.step("期初：利率 4.0%，三方均按面值 100 买入票息 4% 的美国国债（银行用 90 活期存款 + 10 股本加杠杆）", [
        A("短债基金(2Y)", "2年期美债", FACE), E("短债基金(2Y)", "基金净值", FACE),
        A("长债基金(30Y)", "30年期美债", FACE), E("长债基金(30Y)", "基金净值", FACE),
        A("商业银行(10Y杠杆)", "10年期美债", FACE),
        L("商业银行(10Y杠杆)", "客户活期存款", 90.0),
        E("商业银行(10Y杠杆)", "股本", 10.0),
    ])

    p2_up = pricing.bond_price(FACE, COUPON, Y_UP, years=2)
    p10_up = pricing.bond_price(FACE, COUPON, Y_UP, years=10)
    p30_up = pricing.bond_price(FACE, COUPON, Y_UP, years=30)

    d2_up = p2_up - FACE
    d10_up = p10_up - FACE
    d30_up = p30_up - FACE

    lg.step("冲击①：市场收益率上行 +100bp（4.0% → 5.0%），按公允价值重估债券", [
        A("短债基金(2Y)", "2年期美债", d2_up), E("短债基金(2Y)", "公允价值变动损益", d2_up),
        A("长债基金(30Y)", "30年期美债", d30_up), E("长债基金(30Y)", "公允价值变动损益", d30_up),
        A("商业银行(10Y杠杆)", "10年期美债", d10_up), E("商业银行(10Y杠杆)", "公允价值变动损益", d10_up),
    ])

    p2_dn = pricing.bond_price(FACE, COUPON, Y_DOWN, years=2)
    p10_dn = pricing.bond_price(FACE, COUPON, Y_DOWN, years=10)
    p30_dn = pricing.bond_price(FACE, COUPON, Y_DOWN, years=30)

    lg.step("冲击②：市场收益率回落并下行至 3.0%（相对期初 -100bp），观察长久期资产的凸性反弹", [
        A("短债基金(2Y)", "2年期美债", p2_dn - p2_up), E("短债基金(2Y)", "公允价值变动损益", p2_dn - p2_up),
        A("长债基金(30Y)", "30年期美债", p30_dn - p30_up), E("长债基金(30Y)", "公允价值变动损益", p30_dn - p30_up),
        A("商业银行(10Y杠杆)", "10年期美债", p10_dn - p10_up), E("商业银行(10Y杠杆)", "公允价值变动损益", p10_dn - p10_up),
    ])

    d_mod_2 = pricing.modified_duration(FACE, COUPON, Y0, years=2)
    d_mod_10 = pricing.modified_duration(FACE, COUPON, Y0, years=10)
    d_mod_30 = pricing.modified_duration(FACE, COUPON, Y0, years=30)

    print(f"""## 要点
- 修正久期对比（基准 4%）：2Y = {d_mod_2:.2f} | 10Y = {d_mod_10:.2f} | 30Y = {d_mod_30:.2f}。
- 收益率 +100bp（4% → 5%）时：
  - 2Y 短债基金净值变动 {d2_up:+.2f}（{d2_up / FACE:+.2%}）；
  - 30Y 长债基金净值变动 {d30_up:+.2f}（{d30_up / FACE:+.2%}），跌幅是短债的 {abs(d30_up / d2_up):.1f} 倍；
  - 商业银行持 10Y 国债表面只跌 {d10_up / FACE:+.2%}，但因 10 倍杠杆，股本从 10.00 瞬间蒸发至 {10.0 + d10_up:.2f}（损失 {abs(d10_up) / 10.0:.1%} 股本，正是 2023 年硅谷银行挤兑的底层会计机制）。
- 收益率降至 3.0%（相对 4% 下降 100bp）时，30Y 国债升至 {p30_dn:.2f}（涨幅 {p30_dn - FACE:+.2f} > 跌幅 {abs(d30_up):.2f}），这就是正凸性（Convexity）。
- 资产传导：成长股（纳指）与黄金同样具备长久期特征——无风险长端利率上行抬高贴现率与机会成本，压制估值；反之则带来估值弹性。
""")
    return lg


if __name__ == "__main__":
    main()
