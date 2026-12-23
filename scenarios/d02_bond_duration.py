"""D02 主线 · 同一家 10 倍杠杆银行连续经历 ①买债 ②加息 ③取款 ④降息，旁边并排两只债券基金作对照。

对应讲义：lessons/week1-money-plumbing/day02.md M0 主线、M3（重估）、M4（久期对照）、M5（凸性）、M6（主线回放）
运行：uv run python -m scenarios.d02_bond_duration
单位：百万美元（示例数字）。面值 100、票息 4%、每半年付息；为只比较期限，三种期限收益率都从 4% 出发（控制变量）。

时间口径：①–④ 视为连续快速发生，忽略期间的票息、存款利息和回购利息，债券剩余期限不变，只看收益率的影响。
记账口径：两只基金每天按市值计价（重估只有持有人一方记账）；银行把国债归为持有到期（HTM），账面按成本，
所以「账面股本」不随利率变，「经济股本」= 资产市值 − 负债，由末尾的主线状态追踪表计算。③ 银行选择回购借款（对练决策 2 的 B）。
"""

from tools import pricing
from tools.ledger import A, E, L, Ledger

FACE, COUPON = 100.0, 0.04
BANK, F2, F30 = "商业银行(10Y杠杆)", "短债基金(2Y)", "长债基金(30Y)"
PATH = [("① 期初买入", 0.04), ("② 收益率升到 5%", 0.05), ("③ 储户取走 20，银行回购借款兑付", 0.05), ("④ 收益率回落到 3%", 0.03)]


def price(y: float, years: int) -> float:
    return pricing.bond_price(FACE, COUPON, y, years)


def revalue(y_old: float, y_new: float) -> list:
    """按市值重估：只有持有人一方记账（资产与权益同变），没有对手方。HTM 的银行不记。"""
    legs = []
    for ent, acct, yrs in [(F2, "2年期美债", 2), (F30, "30年期美债", 30)]:
        d = price(y_new, yrs) - price(y_old, yrs)
        legs += [A(ent, acct, d), E(ent, "公允价值变动损益", d)]
    return legs


def track(lg: Ledger, label: str, y: float) -> dict:
    bank = lg.entity(BANK)
    market = bank.get("assets", "10年期美债（摊余成本）") * price(y, 10) / FACE + bank.get("assets", "现金")
    return {"笔": label, "收益率": y, "10Y 价格": price(y, 10), "账面股本": bank.total("equity"),
            "经济股本": market - bank.total("liabilities"), "存款": bank.get("liabilities", "客户活期存款"),
            "回购借款": bank.get("liabilities", "回购借款（交易商）"),
            "2Y 基金": lg.entity(F2).total("equity"), "30Y 基金": lg.entity(F30).total("equity")}


def run() -> tuple[Ledger, list[dict]]:
    """按主线 ①–④ 过账，返回账本与每笔之后的状态追踪行。"""
    lg = Ledger(rates={"USD": 1.0})
    for name in [F2, F30, BANK, "储户", "交易商"]:
        lg.add_entity(name)
    rows = []
    lg.step("① 期初：收益率 4%，三方按面值 100 买入票息 4% 的美国国债（银行用 90 活期存款 + 10 股本）", [
        A(F2, "2年期美债", FACE), E(F2, "基金净值", FACE), A(F30, "30年期美债", FACE), E(F30, "基金净值", FACE),
        A(BANK, "10年期美债（摊余成本）", FACE), L(BANK, "客户活期存款", 90.0), E(BANK, "股本", 10.0),
        A("储户", "银行存款", 90.0), E("储户", "净值", 90.0), A("交易商", "现金", 50.0), E("交易商", "股本", 50.0)])
    rows.append(track(lg, *PATH[0]))
    lg.step("② 收益率 +100bp（4% → 5%）：两只基金按市值重估；银行 HTM 账面不动", revalue(0.04, 0.05))
    rows.append(track(lg, *PATH[1]))
    lg.step("③ 储户取走 20：银行押国债向交易商回购借 20 现金并兑付", [
        A(BANK, "现金", 20.0), L(BANK, "回购借款（交易商）", 20.0),
        A("交易商", "回购借出（银行）", 20.0), A("交易商", "现金", -20.0),
        A(BANK, "现金", -20.0), L(BANK, "客户活期存款", -20.0), A("储户", "银行存款", -20.0), A("储户", "现金", 20.0)])
    rows.append(track(lg, *PATH[2]))
    lg.step("④ 收益率回落到 3%（相对期初 −100bp）：两只基金重估，观察凸性", revalue(0.05, 0.03))
    rows.append(track(lg, *PATH[3]))
    return lg, rows


def main() -> Ledger:
    lg, rows = run()
    cols = ["收益率", "10Y 价格", "账面股本", "经济股本", "存款", "回购借款", "2Y 基金", "30Y 基金"]
    print("## 主线状态追踪表（银行 HTM 账面 vs 按市值的经济股本）\n")
    print("| 笔 | " + " | ".join(cols) + " |\n|---|" + "---:|" * len(cols))
    for r in rows:
        print(f"| {r['笔']} | {r['收益率']:.0%} | " + " | ".join(f"{r[c]:.2f}" for c in cols[1:]) + " |")
    p2, p30, p10 = price(0.05, 2), price(0.05, 30), price(0.05, 10)
    shortfall = pricing.bond_price(FACE, 0.05, 0.05, 10) - p10
    md = {y: pricing.modified_duration(FACE, COUPON, 0.04, y) for y in (2, 10, 30)}
    print(f"""
## 要点
- 修正久期（4%）：2Y = {md[2]:.2f} | 10Y = {md[10]:.2f} | 30Y = {md[30]:.2f}；+100bp 时 2Y {p2 - FACE:+.2f}%，30Y {p30 - FACE:+.2f}%，跌幅是 {abs((p30 - FACE) / (p2 - FACE)):.1f} 倍。
- 重估不是交易：② 只有两只基金各自记了一条「资产 / 权益同减」，没有任何对手方收到这笔钱。
- 10Y 跌掉的 {FACE - p10:.2f} 去哪了？它等于未来 10 年每年少拿的 1 美元票息（4% vs 市场 5%）按 5% 贴现的现值：{shortfall:.2f}。
- ② 之后银行账面股本仍是 10.00（HTM），按市值的经济股本只剩 {rows[1]['经济股本']:.2f}；③ 回购借款兑付取款，经济股本不变。
- ④ 收益率回落到 3%：经济股本回到 {rows[3]['经济股本']:.2f}；30Y 基金从谷底涨回并超过期初（凸性：−100bp 涨 {price(0.03, 30) - FACE:+.2f}，大于 +100bp 跌的 {FACE - p30:.2f}）。
- 资产传导（待检验假设，D14 用数据检验）：成长股的价值集中在远期现金流，表现像长久期资产；黄金不产生现金流、不能算久期，走「机会成本」通道（D10）。
""")
    return lg


if __name__ == "__main__":
    main()
