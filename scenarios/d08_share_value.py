"""D08 主线：一家咖啡公司值多少钱。从利润表算到 EPS、PE，再用永续公式算出股价，最后反推股价假设了多少增长。

对应讲义：lessons/week2-asset-pricing/day08.md M1、M2、M6；D09、D12 继续用这家公司
运行：uv run python -m scenarios.d08_share_value
全部是示例数字，单位：百万美元、百万股。永续公式：价格 = 明年每股能分的钱 ÷（贴现率 − 增长率）。
"""

REVENUE, COSTS, TAX, SHARES = 1000.0, 870.0, 30.0, 100.0
PAYOUT = 0.60       # 利润里能分给股东（分红 + 回购）的比例，其余留下来开新店
RF, ERP = 0.05, 0.04
G_BEAN, G_OLD = 0.06, 0.03  # 豆子咖啡、老街面馆的长期增长率


def eps() -> float:
    return (REVENUE - COSTS - TAX) / SHARES


def perpetuity_price(eps_next: float, r: float, g: float, payout: float = PAYOUT) -> float:
    """永续增长公式（Gordon Growth）。r 必须大于 g，否则没有意义。"""
    if r <= g:
        raise ValueError("贴现率必须大于增长率")
    return eps_next * payout / (r - g)


def implied_growth(pe: float, r: float, payout: float = PAYOUT) -> float:
    """反推：给定 PE 和贴现率，股价假设了多高的长期增长。"""
    return r - payout / pe


def finite_value(eps_next: float, r: float, g: float, years: int, payout: float = PAYOUT) -> float:
    """只算前 years 年分到的钱，现在值多少。"""
    return sum(eps_next * payout * (1 + g) ** (t - 1) / (1 + r) ** t for t in range(1, years + 1))


def main() -> None:
    e, r = eps(), RF + ERP
    p = perpetuity_price(e, r, G_BEAN)
    print("### ① 从收入到 PE（示例，百万美元）\n\n| 项目 | 金额 |\n|---|---:|")
    print(f"| 收入 | {REVENUE:.0f} |\n| − 成本、工资、利息 | −{COSTS:.0f} |\n| − 税 | −{TAX:.0f} |\n| = 净利润 | {REVENUE - COSTS - TAX:.0f} |")
    print(f"| ÷ 股数（百万股） | {SHARES:.0f} |\n| = 每股盈利 EPS | {e:.2f} |\n| 股价 | {p:.2f} |\n| 市盈率 PE = 股价 ÷ EPS | {p / e:.0f} |\n| 盈利收益率 = 1 ÷ PE | {e / p:.1%} |")
    print(f"\n### ② 股价里，多少来自近几年，多少来自很久以后（贴现率 {r:.0%}，增长 {G_BEAN:.0%}）\n\n| 只算前几年 | 现值 | 占股价 |\n|---:|---:|---:|")
    for n in (5, 10, 20, 50):
        v = finite_value(e, r, G_BEAN, n)
        print(f"| {n} | {v:.2f} | {v / p:.0%} |")
    print(f"\n### ③ 反推：不同 PE 假设了多少长期增长（贴现率 {r:.0%}，分配比例 {PAYOUT:.0%}）\n\n| PE | 隐含增长 |\n|---:|---:|")
    for pe in (10, 15, 20, 30, 40):
        print(f"| {pe} | {implied_growth(pe, r):.1%} |")


if __name__ == "__main__":
    main()
