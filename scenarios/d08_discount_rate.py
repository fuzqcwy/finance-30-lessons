"""D08 主线续：贴现率两个零件（无风险利率 Rf、股权风险溢价 ERP）各动一下，股价怎么变；增长不同的两家公司，谁更怕利率。

对应讲义：lessons/week2-asset-pricing/day08.md M3–M5
运行：uv run python -m scenarios.d08_discount_rate
示例数字。永续公式假设变化是「永久」的，所以算出的涨跌幅比真实市场大，只用来比较方向和相对大小。
"""

from scenarios.d08_share_value import ERP, G_BEAN, G_OLD, RF, eps, perpetuity_price

# 情景：（无风险利率变化，ERP 变化，明年 EPS 变化，长期增长变化）
CASES = {
    "起点": (0, 0, 0, 0),
    "A 通胀回落，美联储从容降息": (-.01, 0, 0, 0),
    "B 恐慌中降息：ERP 涨得更多": (-.01, .03, 0, 0),
    "C 恐慌中降息，利润也掉了": (-.01, .03, -.20, -.01),
    "D 经济过热：利率和利润一起涨": (.005, 0, .10, .005),
}


def case_price(name: str) -> tuple[float, float]:
    """返回（贴现率，股价）。"""
    drf, derp, de, dg = CASES[name]
    r = RF + drf + ERP + derp
    return r, perpetuity_price(eps() * (1 + de), r, G_BEAN + dg)


def rate_shock(g: float, dr: float) -> float:
    """只有贴现率变化时，股价变动比例。"""
    r = RF + ERP
    return perpetuity_price(eps(), r + dr, g) / perpetuity_price(eps(), r, g) - 1


def equity_duration(g: float) -> float:
    """永续公式下的久期 = 1 ÷（贴现率 − 增长率）。"""
    return 1 / (RF + ERP - g)


def main() -> None:
    base = case_price("起点")[1]
    print("### ① 同样是降息 1 个百分点，结局可以相反（示例：豆子咖啡）\n\n| 情景 | 无风险利率 | ERP | 贴现率 | 股价 | 变动 |\n|---|---:|---:|---:|---:|---:|")
    for k, (drf, derp, _, _) in CASES.items():
        r, p = case_price(k)
        print(f"| {k} | {RF + drf:.1%} | {ERP + derp:.1%} | {r:.1%} | {p:.2f} | {p / base - 1:+.0%} |")
    print("\n### ② 增长越快的公司，越怕贴现率（示例）\n\n| 公司 | 长期增长 | PE | 久期 | 贴现率 +50bp | +100bp | −100bp |\n|---|---:|---:|---:|---:|---:|---:|")
    for name, g in (("老街面馆", G_OLD), ("豆子咖啡", G_BEAN)):
        pe = perpetuity_price(eps(), RF + ERP, g) / eps()
        print(f"| {name} | {g:.0%} | {pe:.0f} | {equity_duration(g):.1f} | " + " | ".join(f"{rate_shock(g, d):+.1%}" for d in (.005, .01, -.01)) + " |")


if __name__ == "__main__":
    main()
