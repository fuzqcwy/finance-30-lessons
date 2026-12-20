"""D01 demo · 我的 BTC 是谁的负债？入金交易所 → 在交易所买 BTC → 提币到自托管钱包。

对应讲义：lessons/week1-money-plumbing/day01.md M7
运行：uv run python -m scenarios.d01_holdings
单位：美元（示例数字；BTC 按 1,000 美元的示例市值记账）
"""

from scenarios._tracker import render_totals
from tools.ledger import A, E, L, Ledger

# 你的每项资产 → 它是谁的哪项负债（None = 不是任何人的负债）
MIRROR = {
    "Chase 存款": ("Chase", "存款（你）"),
    "交易所美元余额": ("交易所", "欠客户美元"),
    "交易所 BTC 余额": ("交易所", "欠客户 BTC"),
    "自托管 BTC": None,
}


def whose(lg: Ledger) -> tuple[str, str]:
    """你当前唯一的资产，以及它对应谁的负债。"""
    (account, _), amount = next(iter(lg.entity("你").items["assets"].items()))
    mirror = MIRROR[account]
    who = "无：不是任何人的负债（风险变成私钥保管）" if mirror is None else f"{mirror[0]}的「{mirror[1]}」"
    return f"{account} {amount:,.0f}", who


def main() -> Ledger:
    lg = Ledger(rates={"USD": 1.0})
    trail: list[tuple[str, tuple[str, str]]] = []
    for name in ["美联储", "Chase", "交易所的银行", "交易所", "你"]:
        lg.add_entity(name)

    lg.step("期初：你在 Chase 有 1,000 存款；交易所自有 1,000 的 BTC 库存", [
        A("你", "Chase 存款", 1000), E("你", "净资产", 1000),
        A("Chase", "美联储准备金", 1000), L("Chase", "存款（你）", 1000),
        A("美联储", "持有国债", 1000), L("美联储", "准备金（Chase）", 1000),
        A("交易所", "BTC 库存", 1000), E("交易所", "股本", 1000),
    ], show=["你", "交易所"])
    trail.append((lg.history[-1].description.split("：")[0], whose(lg)))

    lg.step("① 入金交易所 1,000：你的 Chase 存款变成「交易所欠你的美元」，准备金从 Chase 搬到交易所的银行", [
        A("你", "Chase 存款", -1000), A("你", "交易所美元余额", 1000),
        L("Chase", "存款（你）", -1000), A("Chase", "美联储准备金", -1000),
        A("交易所的银行", "美联储准备金", 1000), L("交易所的银行", "存款（交易所）", 1000),
        A("交易所", "银行存款", 1000), L("交易所", "欠客户美元", 1000),
        L("美联储", "准备金（Chase）", -1000), L("美联储", "准备金（交易所的银行）", 1000),
    ], show=["你", "交易所"])
    trail.append((lg.history[-1].description.split("：")[0], whose(lg)))

    lg.step("② 在交易所买 1,000 的 BTC：你拿到的是「交易所欠你的 BTC」，币仍在交易所的地址里", [
        A("你", "交易所美元余额", -1000), A("你", "交易所 BTC 余额", 1000),
        L("交易所", "欠客户美元", -1000), L("交易所", "欠客户 BTC", 1000),
    ], show=["你", "交易所"])
    trail.append((lg.history[-1].description.split("：")[0], whose(lg)))

    lg.step("③ 提币到你自己掌握私钥的钱包：交易所的负债消失，你的 BTC 不再是任何人的负债", [
        A("你", "交易所 BTC 余额", -1000), A("你", "自托管 BTC", 1000),
        A("交易所", "BTC 库存", -1000), L("交易所", "欠客户 BTC", -1000),
    ], show=["你", "交易所"])
    trail.append((lg.history[-1].description.split("：")[0], whose(lg)))

    print("## 每一笔之后，你持有的东西是谁的负债\n\n| 笔 | 你持有 | 是谁的负债 |\n|---|---|---|")
    for label, held in trail:
        print(f"| {label} | {held[0]} | {held[1]} |")
    print()
    print(render_totals(lg, banks=["Chase", "交易所的银行"]))
    print("""## 要点
- ① 入金：钱没有离开银行体系，准备金总量 1,000 不变，只是从 Chase 搬到交易所的银行。
- ② 交易所里的 BTC 余额 = 交易所的负债，和银行存款一样只是一张欠条（2022-11 FTX 破产时这张欠条打了折）。
- ③ 自托管后没有对手方：没人能挪用，也没人兜底。机制分析，不是投资建议。
""")
    return lg


if __name__ == "__main__":
    main()
