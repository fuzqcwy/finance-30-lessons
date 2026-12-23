"""D03 M2 · 财政部发 100 国库券：谁买、用什么钱买，决定准备金变不变。

对应讲义：lessons/week1-money-plumbing/day03.md M2、对练决策 1
运行：uv run python -m scenarios.d03_who_buys_bills
单位：十亿美元（示例数字）

同一个起点（美联储资产 1,000：准备金 800 / TGA 100 / ON RRP 100），财政部发 100 国库券，钱都进 TGA。
分出 4 个平行宇宙，只有买家和付款来源不同：
  A 货基用银行存款买  B 货基撤出 ON RRP 买  C 银行用准备金自己买  D 交易商接盘、找货基做回购（货基钱来自 RRP）
"""

from tools.ledger import A, E, L, Ledger

ISSUE = 100
# 货基视角的代价（示例年化利率）：对练决策 1 的每个选项都要有引擎算得出的代价
R_RRP, R_BILL, R_DEPOSIT = 0.0400, 0.0415, 0.0350
TGA_IN = [A("财政部", "TGA 存款", ISSUE), L("财政部", "已发行国债", ISSUE),
          L("美联储", "财政部 TGA", ISSUE)]
RES_OUT = [A("商业银行", "美联储准备金", -ISSUE), L("美联储", "准备金", -ISSUE)]  # 准备金 → TGA
RRP_OUT = [A("货币基金", "逆回购（对美联储）", -ISSUE), L("美联储", "逆回购 RRP", -ISSUE)]  # RRP → TGA

BRANCH_LEGS = {
    "A 货基用银行存款买": TGA_IN + RES_OUT + [
        A("货币基金", "银行存款", -ISSUE), A("货币基金", "国库券", ISSUE), L("商业银行", "货基存款", -ISSUE)],
    "B 货基撤出 RRP 买": TGA_IN + RRP_OUT + [A("货币基金", "国库券", ISSUE)],
    "C 银行用准备金自己买": TGA_IN + RES_OUT + [A("商业银行", "国库券", ISSUE)],
    "D 交易商接盘+回购融资": TGA_IN + RRP_OUT + [
        A("一级交易商", "国库券", ISSUE), L("一级交易商", "回购借款（货基）", ISSUE),
        A("货币基金", "回购借出（交易商）", ISSUE)],
}


def start() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for n in ["美联储", "商业银行", "财政部", "货币基金", "一级交易商"]:
        lg.add_entity(n)
    lg.post("起点", [
        A("美联储", "持有国债", 1000), L("美联储", "准备金", 800), L("美联储", "财政部 TGA", 100),
        L("美联储", "逆回购 RRP", 100),
        A("商业银行", "美联储准备金", 800), L("商业银行", "货基存款", 300), L("商业银行", "其他存款", 390),
        L("商业银行", "交易商存款", 10), E("商业银行", "股本", 100),
        A("财政部", "TGA 存款", 100), L("财政部", "已发行国债", 1300), E("财政部", "累计赤字", -1200),
        A("货币基金", "银行存款", 300), A("货币基金", "逆回购（对美联储）", 100), L("货币基金", "基金份额", 400),
        A("一级交易商", "银行存款", 10), E("一级交易商", "股本", 10),
    ])
    return lg


def branches() -> dict[str, Ledger]:
    out = {}
    for name, legs in BRANCH_LEGS.items():
        lg = start()
        lg.post(name, legs)
        out[name] = lg
    return out


def mmf_income() -> dict[str, float]:
    """货基手里 100 的三种放法，一年利息（十亿美元，示例利率）。"""
    return {"留在 ON RRP": ISSUE * R_RRP, "撤出 RRP 买国库券": ISSUE * R_BILL,
            "放在银行存款": ISSUE * R_DEPOSIT}


def main() -> dict[str, Ledger]:
    result = branches()
    print("| 买家（付款来源） | 准备金 | 银行存款 | TGA | ON RRP | 交易商资产 |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, lg in result.items():
        fed = lg.entity("美联储")
        print(f"| {name} | {lg.account_total('assets', '准备金', ['商业银行']):,.0f} | "
              f"{lg.account_total('liabilities', '存款', ['商业银行']):,.0f} | "
              f"{fed.get('liabilities', '财政部 TGA'):,.0f} | {fed.get('liabilities', '逆回购 RRP'):,.0f} | "
              f"{lg.entity('一级交易商').total('assets'):,.0f} |")
    print(f"\n货基的代价（示例利率 RRP {R_RRP:.2%} / 国库券 {R_BILL:.2%} / 银行存款 {R_DEPOSIT:.2%}，100 放一年）：\n")
    print("| 货基怎么放这 100 | 一年利息 |\n|---|---:|")
    for k, v in mmf_income().items():
        print(f"| {k} | {v:,.2f} |")
    print("""
## 要点
- 四个宇宙 TGA 都从 100 涨到 200：发债的钱一定进 TGA，变的只是「这 100 从美联储哪一行负债搬过来」。
- 钱从准备金来（A 货基动用银行存款、C 银行自己买）→ 准备金 800 → 700，抽水。
- 钱从 ON RRP 来（B、D）→ 准备金不变，RRP 100 → 0：RRP 当了缓冲垫，这就是 2023–24 年的故事。
- A 让银行存款也少 100；C 不动存款，只是银行把准备金换成国库券（资产互换）。
- D 准备金不变，但交易商用 10 股本撑起 110 资产：准备金没少 ≠ 没有风险，杠杆挪到了非银（M5）。
- 货基为什么选 B：国库券比 RRP 每年多 0.15（1.5 亿美元）；留在 RRP 的代价就是放弃这 0.15。
""")
    return result


if __name__ == "__main__":
    main()
