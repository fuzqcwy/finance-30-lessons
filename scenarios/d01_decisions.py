"""D01 对练决策 1 · 银行收到 QE 投放的 100 准备金后，四种选择分别会动哪些总量？

对应讲义：lessons/week1-money-plumbing/day01.md「对练」决策 1、M3、M4、M6
运行：uv run python -m scenarios.d01_decisions
单位：百万美元（示例数字）

同一个起点（QE 之后：商业银行持有 100 准备金、100 股本），分出 4 个平行宇宙：
  A 留着准备金  B 放贷给企业  C 从养老金（非银）买国债  D 从银行B 买国债
"""

from tools.ledger import A, E, L, Ledger

BRANCH_LEGS = {
    "A 留着准备金": [],
    "B 放贷给企业": [
        A("商业银行", "贷款（企业）", 100), L("商业银行", "存款（企业）", 100),
        A("企业", "银行存款", 100), L("企业", "银行贷款", 100),
    ],
    "C 从养老金买国债": [  # 养老金也在商业银行开户：银行用「给它记存款」付款
        A("商业银行", "国债", 100), L("商业银行", "存款（养老金）", 100),
        A("养老金", "国债", -100), A("养老金", "银行存款", 100),
    ],
    "D 从银行B 买国债": [  # 银行之间只能用准备金结算
        A("商业银行", "国债", 100), A("商业银行", "美联储准备金", -100),
        A("银行B", "国债", -100), A("银行B", "美联储准备金", 100),
        L("美联储", "准备金（商业银行）", -100), L("美联储", "准备金（银行B）", 100),
    ],
}


def start() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for name in ["美联储", "商业银行", "银行B", "企业", "养老金"]:
        lg.add_entity(name)
    lg.post("起点：QE 之后（商业银行 100 准备金；银行B 100 准备金 + 100 国债；养老金 100 国债）", [
        A("商业银行", "美联储准备金", 100), E("商业银行", "股本", 100),
        A("银行B", "美联储准备金", 100), A("银行B", "国债", 100), E("银行B", "股本", 200),
        A("美联储", "持有国债", 200), L("美联储", "准备金（商业银行）", 100), L("美联储", "准备金（银行B）", 100),
        A("养老金", "国债", 100), E("养老金", "股本", 100),
    ])
    return lg


def branches() -> dict[str, Ledger]:
    out = {}
    for name, legs in BRANCH_LEGS.items():
        lg = start()
        if legs:
            lg.post(name, legs)
        out[name] = lg
    return out


def main() -> dict[str, Ledger]:
    result = branches()
    print("| 选择 | 本行准备金 | 体系准备金 | 体系存款 | 本行资产合计 | 本行权益 |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, lg in result.items():
        bank = lg.entity("商业银行")
        print(f"| {name} | {bank.get('assets', '美联储准备金'):,.0f} | {lg.account_total('assets', '准备金'):,.0f} | "
              f"{lg.account_total('liabilities', '存款'):,.0f} | {bank.total('assets'):,.0f} | {bank.total('equity'):,.0f} |")
    print("""
## 要点
- 四个选择里，银行权益都是 100：放贷、买债都不会让银行「变富」，只是换资产或撑大表。
- 体系准备金总量四个宇宙都是 200：银行的任何选择都不能把准备金「花出」美联储账本。
- B 放贷、C 从非银买债都创造了 100 存款（表变大）；D 从银行买债只让准备金从本行搬到银行B。
- B 里本行准备金没动：放贷不「消耗」准备金，只有企业把存款转去别的银行时准备金才会跟着走。
""")
    return result


if __name__ == "__main__":
    main()
