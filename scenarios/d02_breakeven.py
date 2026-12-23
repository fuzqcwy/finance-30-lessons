"""D02 对练决策 1 · 银行该满仓 2Y、10Y 还是 30Y？多赚的利息 vs 能扛的加息。

对应讲义：lessons/week1-money-plumbing/day02.md M6（杠杆 × 久期、期限转换）、「对练」决策 1
运行：uv run python -m scenarios.d02_breakeven
单位：百万美元（示例数字）。示例收益率曲线向上倾斜：2Y 3.5%、10Y 4.0%、30Y 4.5%，按面值买入（票面利率 = 收益率）；
活期存款利率示例 1%。银行资产 100 全部买成同一期限国债。

结论：期限越长，每年多赚的利息越多，但能扛的加息越少；杠杆越高，能扛的加息越少。这就是期限转换的代价。
求解方法：对 bond_price(100, y, y + Δ, 期限) = 100 − 股本 做二分，Δ 即股本归零所需的利率上行。
"""

from tools.pricing import bond_price, modified_duration

FACE = 100.0
CURVE = {2: 0.035, 10: 0.04, 30: 0.045}  # 示例：向上倾斜的收益率曲线
DEPOSIT_RATE = 0.01                      # 示例：活期存款利率
EQUITY_LEVELS = [20.0, 10.0, 5.0]        # 资产 100 时：5 倍、10 倍、20 倍杠杆
MATURITIES = list(CURVE)


def breakeven_bps(equity: float, years: int) -> float:
    """资产 100、股本 equity 的银行，满仓 years 年期国债时，股本归零所需的收益率上行（bp）。"""
    y = CURVE[years]
    lo, hi = 0.0, 0.50
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bond_price(FACE, y, y + mid, years) > FACE - equity else (lo, mid)
    return lo * 10_000


def duration_estimate_bps(equity: float, years: int) -> float:
    """只用修正久期的直线估算：价格跌幅 ≈ 修正久期 × Δy，令跌幅 = 股本 / 资产。"""
    return (equity / FACE) / modified_duration(FACE, CURVE[years], CURVE[years], years) * 10_000


def net_interest(equity: float, years: int) -> float:
    """每年净利息 = 国债票息 − 存款利息（示例，忽略费用与税）。"""
    return FACE * CURVE[years] - (FACE - equity) * DEPOSIT_RATE


def table() -> dict[tuple[float, int], float]:
    return {(eq, y): breakeven_bps(eq, y) for eq in EQUITY_LEVELS for y in MATURITIES}


def main() -> dict[tuple[float, int], float]:
    t = table()
    print("### 决策 1：10 倍杠杆银行（股本 10、存款 90）满仓哪个期限？\n")
    print("| 满仓 | 收益率 | 修正久期 | 每年净利息 | 股本回报率 | 股本归零所需加息 |\n|---|---:|---:|---:|---:|---:|")
    for y in MATURITIES:
        ni = net_interest(10.0, y)
        print(f"| {y}Y | {CURVE[y]:.1%} | {modified_duration(FACE, CURVE[y], CURVE[y], y):.2f} | "
              f"{ni:.2f} | {ni / 10:.0%} | {t[(10.0, y)]:,.0f}bp |")
    print("\n### 杠杆 × 期限：股本归零所需的利率上行（bp）\n")
    print("| 股本 / 存款 | 杠杆 | " + " | ".join(f"满仓 {y}Y" for y in MATURITIES) + " |\n|---|---:|" + "---:|" * len(MATURITIES))
    for eq in EQUITY_LEVELS:
        print(f"| {eq:.0f} / {FACE - eq:.0f} | {FACE / eq:.0f} 倍 | " + " | ".join(f"{t[(eq, y)]:,.0f}" for y in MATURITIES) + " |")
    est, exact = duration_estimate_bps(10.0, 10), t[(10.0, 10)]
    print(f"""
## 要点
- 2Y → 30Y：每年净利息从 {net_interest(10, 2):.2f} 升到 {net_interest(10, 30):.2f}，能扛的加息却从 {t[(10.0, 2)]:,.0f}bp 降到 {t[(10.0, 30)]:,.0f}bp。多赚的利息就是承担久期风险的报酬（期限转换）。
- 10 倍杠杆满仓 10Y：利率上行约 {exact:,.0f}bp 股本就按市值归零；杠杆翻倍（20 倍）只剩约 {t[(5.0, 10)]:,.0f}bp。
- 直线估算 10% ÷ {modified_duration(FACE, 0.04, 0.04, 10):.2f} ≈ {est:,.0f}bp，比精确解 {exact:,.0f}bp 更悲观：差额来自正凸性。
""")
    return t


if __name__ == "__main__":
    main()
