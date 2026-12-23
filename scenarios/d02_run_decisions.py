"""D02 对练决策 2 · 加息 +100bp 后储户取走 20，银行三种选择的会计后果（平行宇宙 demo）。

对应讲义：lessons/week1-money-plumbing/day02.md M6、「对练」决策 2
运行：uv run python -m scenarios.d02_run_decisions
单位：百万美元（示例数字）

起点：银行 90 存款 + 10 股本满仓 10Y 国债（票息 4%，HTM 按成本记账）；收益率升到 5% 后储户要取走 20。
分支：A 按市价卖债  B 押国债向交易商回购借 20  C 不卖也不借。结论：三个分支的经济股本相同，账面股本不同。

HTM 规则：卖出一部分 HTM，通常整包都要重分类为可供出售（AFS）并按市值计价；押债回购是有抵押借款，不触发。
来源：美联储 SVB 复盘报告（2023-04-28）。简化：忽略税和监管资本的不同处理。
"""

from tools.ledger import A, E, L, Ledger
from tools.pricing import bond_price

WITHDRAW = 20.0
MV_PER_100 = bond_price(100, 0.04, 0.05, 10)  # 每 100 面值的市价
FACE_SOLD = WITHDRAW / MV_PER_100 * 100        # 卖出多少面值才能换回 20 现金


FACE_LEFT = 100 - FACE_SOLD                     # A 分支卖完之后剩下的面值


def start() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    for name in ["银行", "储户", "交易商"]:
        lg.add_entity(name)
    lg.post("起点：银行持 100 国债（HTM 按成本记账）；收益率已升到 5%，账面看不到浮亏", [
        A("银行", "10Y 国债（摊余成本）", 100), L("银行", "存款（储户）", 90), E("银行", "股本", 10),
        A("储户", "银行存款", 90), E("储户", "净值", 90), A("交易商", "现金", 50), E("交易商", "股本", 50)])
    return lg


PAY_OUT = [A("银行", "现金", -WITHDRAW), L("银行", "存款（储户）", -WITHDRAW),
           A("储户", "银行存款", -WITHDRAW), A("储户", "现金", WITHDRAW)]

BRANCH_LEGS = {
    "A 卖债": [A("银行", "现金", WITHDRAW), A("银行", "10Y 国债（摊余成本）", -FACE_SOLD),
              E("银行", "已实现亏损", WITHDRAW - FACE_SOLD),
              A("交易商", "10Y 国债", WITHDRAW), A("交易商", "现金", -WITHDRAW)],
    "B 回购借款": [A("银行", "现金", WITHDRAW), L("银行", "回购借款（交易商）", WITHDRAW),  # 国债只是押出，仍在银行表上
                 A("交易商", "回购借出（银行）", WITHDRAW), A("交易商", "现金", -WITHDRAW)],
    "C 不卖也不借": [],
}

RECLASSIFY = [A("银行", "10Y 国债（摊余成本）", -FACE_LEFT), A("银行", "10Y 国债（AFS 市值）", FACE_LEFT * MV_PER_100 / 100),
              E("银行", "其他综合损益（AFS 浮亏）", FACE_LEFT * (MV_PER_100 / 100 - 1))]


LATER = [0.03, 0.05, 0.06]  # 取款之后收益率的三种走向


def face_held(lg: Ledger) -> float:
    """银行仍持有的国债面值：HTM 按面值记，AFS 按收益率 5% 的市值记，要换算回来。"""
    bank = lg.entity("银行")
    return bank.get("assets", "10Y 国债（摊余成本）") + bank.get("assets", "10Y 国债（AFS 市值）") / MV_PER_100 * 100


def economic_equity_at(lg: Ledger, y: float) -> float:
    """收益率为 y 时的经济股本 = 国债市值 + 现金 − 负债（忽略回购利息，示例）。"""
    bank = lg.entity("银行")
    market = face_held(lg) * bond_price(100, 0.04, y, 10) / 100 + bank.get("assets", "现金")
    return market - bank.total("liabilities")


def metrics(lg: Ledger) -> dict[str, float]:
    bank = lg.entity("银行")
    market = face_held(lg) * MV_PER_100 / 100 + bank.get("assets", "现金")
    return {"已兑付取款": lg.entity("储户").get("assets", "现金"), "账面股本": bank.total("equity"),
            "资产市值": market, "经济股本": market - bank.total("liabilities"),
            "短期借款": bank.get("liabilities", "回购借款（交易商）")}


def branches() -> dict[str, Ledger]:
    out = {}
    for name, legs in BRANCH_LEGS.items():
        lg = start()
        if legs:
            lg.post(f"{name}：筹到 20 现金", legs)
            lg.post(f"{name}：兑付储户取款 20", PAY_OUT)
        if name == "A 卖债":
            lg.post("A 卖债：剩下的 HTM 整包重分类为 AFS，按市值入账", RECLASSIFY)
        out[name] = lg
    return out


def main() -> dict[str, Ledger]:
    result = branches()
    print(f"每 100 面值 10Y 国债的市价：{MV_PER_100:.2f}（收益率 5%）\n")
    print("| 选择 | 已兑付取款 | 账面股本 | 资产市值 | **经济股本** | 新增短期借款 |")
    print("|---|---:|---:|---:|---:|---:|")
    for name, lg in result.items():
        m = metrics(lg)
        print(f"| {name} | {m['已兑付取款']:.2f} | {m['账面股本']:.2f} | {m['资产市值']:.2f} | "
              f"**{m['经济股本']:.2f}** | {m['短期借款']:.2f} |")
    print("\n### 之后收益率再变：经济股本（C 已无法兑付，不再列出）\n")
    print("| 选择 | 仍持有面值 | " + " | ".join(f"收益率 {y:.0%}" for y in LATER) + " |\n|---|---:|" + "---:|" * len(LATER))
    for name in ["A 卖债", "B 回购借款"]:
        lg = result[name]
        print(f"| {name} | {face_held(lg):.2f} | "
              + " | ".join(f"{economic_equity_at(lg, y):.2f}" for y in LATER) + " |")
    econ = metrics(result["A 卖债"])["经济股本"]
    print(f"""
## 要点
- 三个平行宇宙的经济股本都是 {econ:.2f}：亏损在利率上行那一刻就发生了，卖不卖都改变不了。
- A 卖债：卖出面值 {FACE_SOLD:.2f} 才换回 20，确认已实现亏损 {FACE_SOLD - WITHDRAW:.2f}；剩下的 HTM 整包重分类为 AFS，再确认浮亏 {FACE_LEFT * (1 - MV_PER_100 / 100):.2f}。账面股本从 10 一步掉到 {econ:.2f}。
- B 回购：押债借款不算卖出，HTM 不用重分类，账面股本仍是 10；但多了 20 短期借款，能否续借取决于交易商；私人回购按市值（通常再打折扣）估算抵押品。
- C 不卖也不借：手里没有现金，20 的取款付不出去，这家银行当天就会被认定无法兑付。
- 之后：收益率回落到 3% 时 B 更好（{economic_equity_at(result["B 回购借款"], 0.03):.2f} vs {economic_equity_at(result["A 卖债"], 0.03):.2f}），继续升到 6% 时 A 更好（{economic_equity_at(result["A 卖债"], 0.06):.2f} vs {economic_equity_at(result["B 回购借款"], 0.06):.2f}）。B 保留了全部久期风险，A 减少了风险；回购借来的是时间，不是确定性。
- 会计分类（HTM / AFS）不改变经济现实，储户和市场会自己按市值重估。
""")
    return result


if __name__ == "__main__":
    main()
