"""D01 进阶 01：你的一个月。8 笔日常交易，存款和净资产各怎么走？

运行：uv run python -m scenarios.d01_month
单位：美元，全部为示例数字。期初沿用 day01 M1 的个人资产负债表。

结论：存款少了 900，净资产反而多了 1,470。「账户余额」和「变富变穷」是两件事。
"""

from tools.ledger import A, E, L, Ledger

TRANSACTIONS = [
    ("① 发工资 3,000", [A("你", "支票存款", 3_000), E("你", "收入", 3_000)]),
    ("② 付房租 1,500", [A("你", "支票存款", -1_500), E("你", "费用", -1_500)]),
    ("③ 刷信用卡买菜 200", [L("你", "信用卡", 200), E("你", "费用", -200)]),
    ("④ 还上月信用卡 1,000", [A("你", "支票存款", -1_000), L("你", "信用卡", -1_000)]),
    ("⑤ 买 1,000 SPY", [A("你", "支票存款", -1_000), A("你", "股票", 1_000)]),
    ("⑥ 还车贷 400（本金 320 + 利息 80）", [A("你", "支票存款", -400), L("你", "车贷", -320), E("你", "费用", -80)]),
    ("⑦ 股票上涨 5%", [A("你", "股票", 550), E("你", "未实现盈亏", 550)]),
    ("⑧ 汽车折旧 300", [A("你", "汽车", -300), E("你", "费用", -300)]),
]


def equity_path(lg: Ledger) -> list[tuple[float, float, float]]:
    """逐笔回放，返回每笔之后的（净资产, 支票存款, 负债合计）。"""
    replay, rows = Ledger(rates={"USD": 1.0}), []
    replay.add_entity("你")
    for tx in lg.history:
        replay.post(tx.description, tx.legs)
        you = replay.entity("你")
        rows.append((you.total("equity"), you.get("assets", "支票存款"), you.total("liabilities")))
    return rows


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    lg.add_entity("你")
    lg.post("期初", [
        A("你", "支票存款", 5_000), A("你", "股票", 10_000), A("你", "汽车", 20_000),
        L("你", "车贷", 15_000), L("你", "信用卡", 1_000), E("你", "期初净资产", 19_000),
    ])
    for desc, legs in TRANSACTIONS:
        lg.post(desc, legs)

    print("## 你的一个月（示例数字，美元）\n\n| 笔 | 支票存款 | 负债合计 | 净资产 | 净资产变化 |\n|---|---:|---:|---:|---:|")
    prev = None
    for tx, (eq, cash, debt) in zip(lg.history, equity_path(lg)):
        delta = "—" if prev is None else f"{eq - prev:+,.0f}" if eq != prev else "0"
        print(f"| {tx.description} | {cash:,.0f} | {debt:,.0f} | {eq:,.0f} | {delta} |")
        prev = eq
    print("\n## 要点\n- ④⑤ 动了 2,000 存款，净资产一分没变：还债和买入都只是重排。"
          "\n- ③ 没动存款，净资产却少了 200：刷卡那一刻就已经花掉了，不是还款那一刻。")
    return lg


if __name__ == "__main__":
    main()
