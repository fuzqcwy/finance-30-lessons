"""D6 日元套息交易：借日元 → 换美元 → 买美国资产；日元升值 + 资产下跌 → 被迫去杠杆。

运行：uv run python -m scenarios.d06_yen_carry_trade
单位：亿（与角色扮演场景 5 一致；示例数字，汇率路径参考 2024 年 7–8 月：约 161 → 142）
"""

from tools import fx
from tools.ledger import A, E, L, Ledger

S0 = 150.0
S1 = 142.0
R_JPY = 0.005
R_USD_ASSET = 0.045
TARGET_LEVERAGE = 6.0


def leverage(lg: Ledger) -> float:
    hf = lg.entity("对冲基金")
    return hf.total("assets") / hf.total("equity")


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0, "JPY": 1 / S0})
    lg.add_entity("对冲基金", base="USD")
    lg.add_entity("日资银行", base="JPY")

    lg.step("期初", [
        A("对冲基金", "美元现金", 20), E("对冲基金", "净值", 20),
        A("日资银行", "日本央行准备金", 50_000), L("日资银行", "存款", 45_000), E("日资银行", "股本", 5_000),
    ])

    jpy = 100 * S0
    lg.step("借 15,000 亿日元（利率 0.5%）：贷款创造日元存款", [
        A("对冲基金", "日元存款", jpy, "JPY"), L("对冲基金", "日元借款", jpy, "JPY"),
        A("日资银行", "贷款（对冲基金）", jpy), L("日资银行", "对冲基金存款", jpy),
    ])
    lg.step("卖日元换美元：日元存款换了主人，卖压落在日元汇率上", [
        A("对冲基金", "日元存款", -jpy, "JPY"), A("对冲基金", "美元现金", 100),
        L("日资银行", "对冲基金存款", -jpy), L("日资银行", "外汇对手方存款", jpy),
    ])
    lg.step("买 120 亿美元美国资产（美股/美债）", [
        A("对冲基金", "美元现金", -120), A("对冲基金", "美国资产组合", 120),
    ], show=["对冲基金"])

    be = fx.breakeven_spot(S0, R_JPY, R_USD_ASSET, 1.0)
    print(f"> 杠杆 {leverage(lg):.1f}x。一年套息收益约 {fx.carry_trade_pnl(jpy, R_JPY, R_USD_ASSET, S0, S0, 1.0) / S0:.2f} 亿美元，"
          f"但只要 USDJPY 跌破 {be:.1f}（日元升值 {1 - be / S0:.1%}）就把一年的利差全部亏掉。\n")

    lg.fx_move("JPY", 1 / S1, f"日本央行加息 + 美国数据转弱：USDJPY {S0:.0f} → {S1:.0f}，日元负债变重",
               show=["对冲基金"])
    lg.step("美国资产同时下跌 5%", [
        A("对冲基金", "美国资产组合", -6), E("对冲基金", "投资损失", -6),
    ], show=["对冲基金"])
    lev_after = leverage(lg)

    hf = lg.entity("对冲基金")
    sell = hf.total("assets") - TARGET_LEVERAGE * hf.total("equity")
    lg.step(f"风控/追保要求杠杆回到 {TARGET_LEVERAGE:.0f}x：卖美国资产 {sell:.1f}，买日元还债", [
        A("对冲基金", "美国资产组合", -sell), L("对冲基金", "日元借款", -sell * S1, "JPY"),
        A("日资银行", "贷款（对冲基金）", -sell * S1), L("日资银行", "外汇对手方存款", -sell * S1),
    ])

    print(f"""## 要点
- 两个亏损来源叠加：融资货币升值（负债变重）+ 风险资产下跌（资产缩水），净值从 20 掉到 {hf.total('equity'):.1f}，杠杆升到 {lev_after:.1f}x。
- 去杠杆 = 卖美国资产 + 买日元 → 日元继续升值 → 其他套息者也被迫平仓：反身性。2024-08-05 日经单日跌约 12%。
- 所以大资金盯的是：日本央行政策、USDJPY、日债和 30Y 美债收益率、美日利差——它们决定了这类杠杆资金的成本和平仓压力。
- 练习：把 S1 改成 155（日元贬值）重跑，看看套息交易在顺风时如何自我强化。
""")
    return lg


if __name__ == "__main__":
    main()
