"""D05 M5：美联储 ↔ 日本央行货币互换，再转贷给日资银行。美联储资产负债表怎么变？

运行：uv run python -m scenarios.d05_swap_line
对应主文：M5（Swap Lines 与 FIMA 兜底），回接 D03 的准备金恒等式。
单位：亿美元（日元一侧按 150 折算）；全部是示例数字。
美联储多出「外国官方存款」这一项负债，所以不用 _tracker 的恒等式，直接打印总量。
"""

from tools.ledger import A, E, L, Ledger

S0 = 150.0
AMT = 100.0      # 亿美元
FED, BOJ, JBANK, US_BANK = "美联储", "日本央行", "日资银行", "美国代理行"


def totals(lg: Ledger) -> dict[str, float]:
    fed = lg.entity(FED)
    return {
        "美联储资产": fed.total("assets"),
        "准备金": lg.account_total("liabilities", "准备金", [FED]),
        "外国官方存款": lg.account_total("liabilities", "外国官方存款", [FED]),
        "日资银行持有美债": lg.account_total("assets", "美国国债", [JBANK]),
        "日资银行欠交易商美元": lg.account_total("liabilities", "美资交易商", [JBANK]),
        "日资银行欠日本央行美元": lg.account_total("liabilities", "日本央行美元贷款", [JBANK]),
    }


def main() -> dict:
    lg = Ledger(rates={"USD": 1.0, "JPY": 1 / S0})
    lg.add_entity(FED)
    lg.add_entity(BOJ, base="JPY")
    lg.add_entity(JBANK, base="JPY")
    lg.add_entity(US_BANK)
    rows = []

    def step(desc, legs, show):
        lg.step(desc, legs, show=show)
        rows.append((desc.split(" ")[0] if desc[0] in "①②③④⑤" else desc.split("：")[0], totals(lg)))

    step("期初：美联储持有国债，准备金在美国代理行", [
        A(FED, "持有国债", 1000), L(FED, "准备金（美国代理行）", 1000),
        A(US_BANK, "准备金", 1000), L(US_BANK, "客户存款", 950), E(US_BANK, "股本", 50),
        A(BOJ, "日本国债", 30_000), L(BOJ, "日元准备金", 30_000),
        A(JBANK, "日元准备金", 30_000), L(JBANK, "日元存款", 27_000), E(JBANK, "股本", 3_000),
        A(JBANK, "美国国债", AMT, "USD"), L(JBANK, "美资交易商美元借款（FX Swap 远端到期）", AMT, "USD"),
    ], show=[FED])
    step("① 互换近端：美联储给日本央行 100 亿美元，收下 15,000 亿日元作抵押", [
        A(FED, "央行流动性互换（日元）", AMT), L(FED, "外国官方存款（日本央行）", AMT),
        A(BOJ, "存放美联储（美元）", AMT, "USD"), L(BOJ, "美联储日元存款", AMT * S0),
    ], show=[FED, BOJ])
    step("② 日本央行把 100 亿美元贷给日资银行，钱进了日资银行在美国代理行的账户", [
        A(BOJ, "存放美联储（美元）", -AMT, "USD"), A(BOJ, "对日资银行美元贷款", AMT, "USD"),
        L(FED, "外国官方存款（日本央行）", -AMT), L(FED, "准备金（美国代理行）", AMT),
        A(US_BANK, "准备金", AMT), L(US_BANK, "日资银行存款", AMT),
        A(JBANK, "存放美国代理行（美元）", AMT, "USD"), L(JBANK, "日本央行美元贷款", AMT, "USD"),
    ], show=[FED, BOJ, JBANK])
    step("③ 日资银行用这 100 亿美元偿还到期的 FX Swap 远端，不必在市场上抛售美债", [
        A(JBANK, "存放美国代理行（美元）", -AMT, "USD"), L(JBANK, "美资交易商美元借款（FX Swap 远端到期）", -AMT, "USD"),
        L(US_BANK, "日资银行存款", -AMT), L(US_BANK, "客户存款", AMT),
    ], show=[JBANK])

    cols = list(rows[0][1])
    print("\n## 每笔之后的总量（亿美元）\n")
    print("| 笔 | " + " | ".join(cols) + " |\n|---|" + "---:|" * len(cols))
    for name, r in rows:
        print(f"| {name} | " + " | ".join(f"{r[c]:,.0f}" for c in cols) + " |")
    print(f"""
## 要点
- 互换近端（①）让美联储资产 +{AMT:.0f}（FRED `SWPT` 记的就是这一行），负债端先记在「外国官方存款」。
- 日本央行把美元贷出去（②），钱才进入美国银行体系：准备金 +{AMT:.0f}，和 D03 恒等式一致。
- 日资银行拿到美元，用来还到期的美元债务（③），美债 {totals(lg)["日资银行持有美债"]:.0f} 一分没卖：没有互换额度，它就得在最差的时点抛售美债换美元。
- 代价：日资银行的美元债主从市场换成了日本央行，到期还要还；互换额度买的是时间，不是免费的美元。
- 美联储不直接借钱给外国商业银行；它只和外国央行交易，信用风险由日本央行承担。
""")
    return {"rows": rows}


if __name__ == "__main__":
    main()
