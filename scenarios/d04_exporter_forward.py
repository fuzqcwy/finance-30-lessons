"""D04 你是一家出口商的财务：3 个月后收 1,000 万美元，怎么锁汇？银行卖你远期后自己怎么对冲？

运行：uv run python -m scenarios.d04_exporter_forward
     到期即期换成 7.50：uv run python -c "from scenarios import d04_exporter_forward as m; m.main(s1=7.50)"
对应主文：M2（银行三步合成）、M5（表外与综合现金流）。
单位：百万；所有利率、汇率都是示例数字。
简化：远期合约不做期中公允价值计量，交割时一次性确认损益。
"""

from tools import fx
from tools.ledger import A, E, L, OFF, Ledger

S0 = 7.20       # USDCNY 即期
R_CNY = 0.020   # 人民币 3M 利率
R_USD = 0.040   # 美元 3M 利率
T = 0.25
S1 = 6.90       # 3 个月后人民币升值到 6.90
USD_RECV = 10.0


def main(s1: float = S1) -> Ledger:
    lg = Ledger(rates={"USD": 1.0, "CNY": 1 / S0})
    lg.add_entity("出口商", base="CNY")
    lg.add_entity("中资银行", base="CNY")

    fwd = fx.forward_rate(S0, R_CNY, R_USD, T)
    pv_usd = USD_RECV / (1 + R_USD * T)
    cny_lent = pv_usd * S0
    print(f"> CIP 远期 F = {S0} × (1 + {R_CNY:.1%}×{T}) / (1 + {R_USD:.1%}×{T}) = {fwd:.4f}；"
          f"远期点 {fx.forward_points(S0, fwd, 0.0001):,.0f} pips\n")

    lg.step("期初：出口商发货，确认 1,000 万美元应收账款", [
        A("出口商", "应收账款", USD_RECV, "USD"), E("出口商", "销售收入", USD_RECV * S0),
        A("中资银行", "央行准备金", 200), L("中资银行", "其他存款", 180), E("中资银行", "股本", 20),
    ])

    lg.step(f"出口商与银行签 3M 远期：卖出 USD 10，价格 {fwd:.4f}（表外）", [
        OFF("出口商", "远期：卖出美元", USD_RECV, "USD"), OFF("出口商", "远期：收到人民币", USD_RECV * fwd),
        OFF("中资银行", "远期：买入美元", USD_RECV, "USD"), OFF("中资银行", "远期：支付人民币", USD_RECV * fwd),
    ])

    lg.step("银行对冲①：借入美元现值（到期正好还 10）", [
        A("中资银行", "存放纽约代理行（美元）", pv_usd, "USD"), L("中资银行", "海外同业美元借款", pv_usd, "USD"),
    ], show=["中资银行"])
    lg.step("银行对冲②：即期卖出美元换人民币", [
        A("中资银行", "存放纽约代理行（美元）", -pv_usd, "USD"), A("中资银行", "央行准备金", cny_lent),
    ], show=["中资银行"])
    lg.step("银行对冲③：把人民币拆出 3 个月——借美元+即期换汇+拆出人民币 = 合成远期", [
        A("中资银行", "央行准备金", -cny_lent), A("中资银行", "同业拆出（人民币）", cny_lent),
    ], show=["中资银行"])

    move = "人民币升值" if s1 < S0 else "美元升值"
    lg.fx_move("CNY", 1 / s1, f"3 个月后{move}：USDCNY {S0} → {s1}")

    usd_int = pv_usd * R_USD * T
    cny_int = cny_lent * R_CNY * T
    lg.step("银行计提 3 个月利息", [
        L("中资银行", "海外同业美元借款", usd_int, "USD"), E("中资银行", "利息支出", -usd_int * s1),
        A("中资银行", "同业拆出（人民币）", cny_int), E("中资银行", "利息收入", cny_int),
    ], show=["中资银行"])

    lg.step("进口商付款：美元进入出口商在银行的美元账户", [
        A("出口商", "应收账款", -USD_RECV, "USD"), A("出口商", "美元存款", USD_RECV, "USD"),
        A("中资银行", "存放纽约代理行（美元）", USD_RECV, "USD"), L("中资银行", "出口商美元存款", USD_RECV, "USD"),
    ])

    settle_cny = USD_RECV * fwd
    gain = settle_cny - USD_RECV * s1
    lg.step("远期交割：出口商按锁定价卖出美元", [
        A("出口商", "美元存款", -USD_RECV, "USD"), A("出口商", "人民币存款", settle_cny),
        E("出口商", "远期交割收益", gain),
        OFF("出口商", "远期：卖出美元", -USD_RECV, "USD"), OFF("出口商", "远期：收到人民币", -settle_cny),
        L("中资银行", "出口商美元存款", -USD_RECV, "USD"), L("中资银行", "出口商人民币存款", settle_cny),
        E("中资银行", "远期交割损失", -gain),
        OFF("中资银行", "远期：买入美元", -USD_RECV, "USD"), OFF("中资银行", "远期：支付人民币", -settle_cny),
    ])

    lg.step("银行平掉对冲：收回人民币拆借、用收到的美元还美元借款", [
        A("中资银行", "同业拆出（人民币）", -(cny_lent + cny_int)), A("中资银行", "央行准备金", cny_lent + cny_int),
        A("中资银行", "存放纽约代理行（美元）", -USD_RECV, "USD"),
        L("中资银行", "海外同业美元借款", -USD_RECV, "USD"),
    ], show=["中资银行"])

    exp = lg.entity("出口商")
    bank = lg.entity("中资银行")
    print(f"""## 要点
- 出口商最终拿到人民币 {settle_cny:,.4f}，和即期怎么走无关；不锁汇会拿到 {USD_RECV * s1:,.2f}。
- 应收账款汇兑损益 {USD_RECV * (s1 - S0):+,.4f}，远期交割损益 {gain:+,.4f}，两条腿合计 {USD_RECV * (s1 - S0) + gain:+,.4f} = 10 × (F − 即期 {S0})。
- 出口商权益合计 {exp.total('equity'):,.4f} = 10 × F；比签单时的 72 少的部分就是远期点（美元利率更高所以远期贴水）。
- 银行权益变动 {bank.total('equity') - 20:+,.4f}：用"借美元 + 即期换汇 + 拆人民币"完美复制了远期，赚的只是报价点差（此处未计）。
- 所以远期价不是对未来汇率的预测，而是两种货币利率的差。
- 期权方案的期权费与三种方案对比见 scenarios.d04_hedge_choices。
""")
    return lg


if __name__ == "__main__":
    main()
