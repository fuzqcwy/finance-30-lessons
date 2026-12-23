"""D05 M1：离岸美元是一层叠一层的负债，准备金从未离开美国。

运行：uv run python -m scenarios.d05_offshore_layers
对应主文：M1（离岸美元是谁的负债）。单位：亿美元；全部是示例数字。
主体：美联储 → 美国代理行（有美联储主账户）→ 东京银行（没有，只在代理行开户）。
客户（美国进口商、日本出口商、印尼企业、美国供应商）不单独建账，只看他们在银行的存款。
"""

from tools.ledger import A, E, L, Ledger

FED, US_BANK, TOKYO = "美联储", "美国代理行", "东京银行"


def totals(lg: Ledger) -> dict[str, float]:
    return {
        "准备金": lg.account_total("assets", "准备金", [US_BANK]),
        "美国银行存款": lg.account_total("liabilities", "存款", [US_BANK]),
        "离岸美元存款": lg.account_total("liabilities", "美元存款", [TOKYO]),
        "东京银行存放代理行": lg.account_total("assets", "存放美国代理行", [TOKYO]),
        "东京银行同业借款": lg.account_total("liabilities", "代理行借款", [TOKYO]),
    }


def main(credit_line: bool = True) -> dict:
    lg = Ledger()
    for name in (FED, US_BANK, TOKYO):
        lg.add_entity(name)
    rows: list[tuple[str, dict]] = []

    def step(desc, legs):
        lg.step(desc, legs, show=[US_BANK, TOKYO])
        rows.append((desc.split("：")[0].split(" ")[0], totals(lg)))

    step("期初：美联储持有国债，美国代理行持有准备金", [
        A(FED, "持有国债", 100), L(FED, "准备金（美国代理行）", 100),
        A(US_BANK, "准备金", 100), L(US_BANK, "美国客户存款", 90), E(US_BANK, "股本", 10),
        A(TOKYO, "日元资产（折美元）", 50), L(TOKYO, "日元存款（折美元）", 45), E(TOKYO, "股本", 5),
    ])
    step("① 美国进口商付货款 10 给日本出口商，出口商把美元存在东京银行", [
        L(US_BANK, "美国客户存款", -10), L(US_BANK, "东京银行存款", 10),
        A(TOKYO, "存放美国代理行", 10), L(TOKYO, "日本出口商美元存款", 10),
    ])
    step("② 东京银行把 8 美元贷给印尼企业，钱先留在东京银行", [
        A(TOKYO, "美元贷款（印尼企业）", 8), L(TOKYO, "印尼企业美元存款", 8),
    ])
    step("③ 印尼企业把 8 美元付给美国供应商", [
        A(TOKYO, "存放美国代理行", -8), L(TOKYO, "印尼企业美元存款", -8),
        L(US_BANK, "东京银行存款", -8), L(US_BANK, "美国客户存款", 8),
    ])
    shortfall = 10 - totals(lg)["东京银行存放代理行"]
    if credit_line:
        step(f"④ 日本出口商要汇走 10；东京银行在代理行只剩 {10 - shortfall:.0f}，先借入 {shortfall:.0f}", [
            A(US_BANK, "同业贷款（东京银行）", shortfall), L(US_BANK, "东京银行存款", shortfall),
            A(TOKYO, "存放美国代理行", shortfall), L(TOKYO, "代理行借款（美元）", shortfall),
        ])
        step("⑤ 汇款完成：钱回到美国客户的存款", [
            A(TOKYO, "存放美国代理行", -10), L(TOKYO, "日本出口商美元存款", -10),
            L(US_BANK, "东京银行存款", -10), L(US_BANK, "美国客户存款", 10),
        ])

    cols = list(rows[0][1])
    print("## 每笔之后的总量（亿美元）\n")
    print("| 笔 | " + " | ".join(cols) + " |\n|---|" + "---:|" * len(cols))
    for name, r in rows:
        print(f"| {name} | " + " | ".join(f"{r[c]:,.0f}" for c in cols) + " |")

    peak = max(r["离岸美元存款"] for _, r in rows)
    print(f"""
## 要点
- 准备金从头到尾都是 {rows[0][1]['准备金']:.0f}：美元无论在东京怎么转，结算都发生在美国代理行的账上。
- 离岸美元存款最高到 {peak:.0f}，而东京银行存放在代理行的真美元只有 10：东京银行的美元贷款派生出了离岸美元存款（第 ② 笔）。
- 钱一旦要汇回美国（第 ④ 笔），东京银行缺 {shortfall:.0f}，只能向美国银行借。{'平时借得到；' if credit_line else ''}危机时代理行收紧额度，缺口就变成「美元荒」。
""")
    return {"rows": rows, "shortfall": shortfall}


if __name__ == "__main__":
    main()
