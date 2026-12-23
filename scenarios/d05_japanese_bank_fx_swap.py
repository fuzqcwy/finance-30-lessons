"""D05 你是一家日资银行的资金部：用 FX swap 借美元买美债，然后日元升值。
D04 已经推过 CIP 远期；FX swap = 近端一笔即期 + 远端一笔远期。

运行：uv run python -m scenarios.d05_japanese_bank_fx_swap
     日元反而贬值到 160：uv run python -c "from scenarios import d05_japanese_bank_fx_swap as m; m.main(s1=160)"
对应主文：M2（FX Swap 两条腿怎么记账）。
单位：亿（与角色扮演场景 3 一致）；所有利率、汇率都是示例数字，练习时换成你查到的最新值。
"""

from tools import fx
from tools.ledger import A, E, L, OFF, Ledger

S0 = 150.0        # USDJPY 即期
R_JPY = 0.005     # 日元 3M 利率
R_USD = 0.040     # 美元 3M 利率
BASIS = -0.003    # 3M USDJPY 交叉货币基差（−30bp）
T = 0.25          # 3 个月
UST_YIELD = 0.045 # 买入的美债收益率
S1 = 140.0        # 之后日元升值到 140


def main(s1: float = S1) -> Ledger:
    lg = Ledger(rates={"USD": 1.0, "JPY": 1 / S0})
    lg.add_entity("日资银行", base="JPY")
    lg.add_entity("美资交易商", base="USD")
    lg.add_entity("日本央行", base="JPY")
    lg.add_entity("美联储", base="USD")

    lg.step("期初", [
        A("日资银行", "日本央行准备金", 30_000), L("日资银行", "日元存款", 27_000), E("日资银行", "股本", 3_000),
        A("日本央行", "日本国债", 30_000), L("日本央行", "准备金（日资银行）", 30_000),
        A("美资交易商", "美联储准备金", 200), A("美资交易商", "美债库存", 100),
        L("美资交易商", "回购融资", 250), E("美资交易商", "股本", 50),
        A("美联储", "持有国债", 200), L("美联储", "准备金（美资交易商）", 200),
    ])

    usd = 100.0
    jpy = usd * S0
    fwd = fx.forward_rate(S0, R_JPY, R_USD, T, basis=BASIS)
    usd_far = usd * (1 + R_USD * T)
    print(f"> 远期汇率 F = {fwd:.3f}（CIP + 基差 {BASIS:+.2%}），年化对冲成本 = "
          f"{fx.hedge_cost(S0, fwd, T):.2%}（≈ 美元利率 − 日元利率 − 基差）\n")

    lg.step("FX swap 近端：日资银行给出 15,000 亿日元，换来 100 亿美元——本质是互相借钱、以对方货币作抵押", [
        A("日资银行", "存放美资交易商（美元）", usd, "USD"), L("日资银行", "美资交易商日元存款", jpy),
        A("美资交易商", "存放日资银行（日元）", jpy, "JPY"), L("美资交易商", "日资银行美元存款", usd),
        OFF("日资银行", "远端：交付美元（本息）", usd_far, "USD"),
        OFF("日资银行", "远端：收回日元", usd_far * fwd, "JPY"),
        OFF("美资交易商", "远端：收回美元（本息）", usd_far, "USD"),
        OFF("美资交易商", "远端：交付日元", usd_far * fwd, "JPY"),
    ], show=["日资银行", "美资交易商"])

    lg.step("日资银行用这 100 亿美元向交易商买入美债", [
        A("日资银行", "存放美资交易商（美元）", -usd, "USD"), A("日资银行", "美国国债", usd, "USD"),
        L("美资交易商", "日资银行美元存款", -usd), A("美资交易商", "美债库存", -usd),
    ], show=["日资银行", "美资交易商"])

    hy = fx.hedged_yield(UST_YIELD, S0, fwd, T)
    print(f"> 对冲后美债收益（以日元计）= {hy:.2%}；如果美债只有 3.5%："
          f"{fx.hedged_yield(0.035, S0, fwd, T):.2%}。对冲成本吃掉了大部分利差，"
          f"这就是对冲成本高时日本寿险减少买美债的原因。\n")

    move = "日元升值" if s1 < S0 else "日元贬值"
    lg.fx_move("JPY", 1 / s1, f"{move}：USDJPY {S0:.0f} → {s1:.0f}，美元资产按新汇率重估",
               show=["日资银行", "美资交易商"])

    fwd1 = fx.forward_rate(s1, R_JPY, R_USD, T, basis=BASIS)
    mtm = usd_far * (fwd - fwd1)  # 日资银行锁定按 fwd 卖美元，市场远期只剩 fwd1（简化：忽略贴现）
    lg.step("远期合约按公允价值计量：表外名义本金不进表，但它的盈亏要进表", [
        A("日资银行", "衍生品公允价值", mtm), E("日资银行", "衍生品收益", mtm),
        L("美资交易商", "衍生品公允价值", mtm / s1), E("美资交易商", "衍生品损失", -mtm / s1),
    ], show=["日资银行", "美资交易商"])

    jb = lg.entity("日资银行")
    net = jb.get("equity", "汇兑损益") + jb.get("equity", "衍生品收益")
    print(f"""## 要点
- 近端交换让两张表同时变大：FX swap ≈ 以对方货币作抵押的互相借款。
- 远端交付义务是表外的——BIS 估算这类表外美元债务超过 80 万亿美元。
- 美债资产汇兑损益 {jb.get("equity", "汇兑损益"):+,.1f}、远期合约公允价值 {jb.get("equity", "衍生品收益"):+,.1f}，几乎完全抵消，净额 {net:+,.1f} 亿日元。
- 对冲不是免费的：年化 {fx.hedge_cost(S0, fwd, T):.2%} 的成本取决于美日利差和基差。
- 日本央行通过美联储互换额度借美元、再转贷给日资银行的那条路，见 scenarios.d05_swap_line。
""")
    return lg


if __name__ == "__main__":
    main()
