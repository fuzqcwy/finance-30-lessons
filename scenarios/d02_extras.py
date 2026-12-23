"""D02 进阶篇数字 · 国库券的两种报价、持有多久能把跌价赚回来、凸性项、可提前还款的房贷为什么是负凸性。

对应讲义：lessons/week1-money-plumbing/day02-extras/01（国库券、州税）、02（持有期）、03（凸性与房贷）
运行：uv run python -m scenarios.d02_extras
单位：每 100 面值（示例数字）。假设：收益率在买入后立刻变动一次，之后不变；票息按新收益率再投资。
"""

from tools.pricing import bond_price, macaulay_duration, modified_duration

FACE, COUPON, YEARS = 100.0, 0.04, 10
HORIZONS = [0, 1, 3, 5, 8, 8.5, 10]


def tbill(discount_rate: float, days: int) -> dict[str, float]:
    """国库券：贴现率按面值、360 天算；投资收益率按你实际付的钱、365 天算（适用于半年以内的国库券）。"""
    price = FACE * (1 - discount_rate * days / 360)
    return {"价格": price, "投资收益率": (FACE - price) / price * 365 / days}


def bank_rate_needed(tbill_yield: float, federal: float, state: float) -> float:
    """要和免州税的国债税后打平，银行存款利率得多高（简化：不考虑州税抵扣联邦税）。"""
    return tbill_yield * (1 - federal) / (1 - federal - state)


def _price_half_years(y: float, n: int) -> float:
    """剩余 n 个半年的价格（bond_price 只收整数年，用 freq=1 按半年计）。"""
    return FACE if n == 0 else bond_price(FACE, COUPON / 2, y / 2, n, freq=1)


def horizon_value(y: float, years: float) -> float:
    """买入 10Y、收益率立刻变成 y，持有 years 年后的总财富 = 再投资的票息 + 剩余债券市价。"""
    k, r = int(years * 2), y / 2
    coupons = FACE * COUPON / 2 * ((1 + r) ** k - 1) / r
    return coupons + _price_half_years(y, YEARS * 2 - k)


def convexity(years: int, y: float = 0.04, h: float = 1e-4) -> float:
    p = bond_price(FACE, COUPON, y, years)
    return (bond_price(FACE, COUPON, y + h, years) + bond_price(FACE, COUPON, y - h, years) - 2 * p) / (p * h * h)


def convexity_row(years: int, dy: float) -> dict[str, float]:
    d, c = modified_duration(FACE, COUPON, 0.04, years), convexity(years)
    return {"久期": -d * dy * 100, "久期+凸性": (-d * dy + c * dy * dy / 2) * 100,
            "精确": bond_price(FACE, COUPON, 0.04 + dy, years) - FACE}


# 示例：同一笔 4% 房贷池，利率越低越多人再融资、本金回来得越早。用到期一次还本的债近似，只为看方向。
MORTGAGE_LIFE = {0.03: 3, 0.04: 7, 0.05: 11}


def mortgage_vs_treasury() -> dict[str, dict[float, float]]:
    return {"房贷": {y: bond_price(FACE, COUPON, y, n) - FACE for y, n in MORTGAGE_LIFE.items()},
            "国债": {y: bond_price(FACE, COUPON, y, 7) - FACE for y in MORTGAGE_LIFE}}


def main() -> None:
    t = tbill(0.042, 182)
    print(f"### ⓪ 26 周国库券（2026-10-13 拍卖，贴现率 4.20%）\n\n- 价格 {t['价格']:.6f}，投资收益率 {t['投资收益率']:.3%}")
    print(f"- 联邦税率 24%、州税率 9%（示例）时，银行存款要给到 {bank_rate_needed(t['投资收益率'], 0.24, 0.09):.2%} 才打平\n")
    print(f"### ① 10Y、票面利率 4%：收益率跳到 5% 之后，持有多久能追平？（麦考利久期 {macaulay_duration(FACE, COUPON, 0.04, YEARS):.2f} 年）\n")
    print("| 持有年数 | 收益率一直 4% | 跳到 5% | 差额 |\n|---:|---:|---:|---:|")
    for h in HORIZONS:
        a, b = horizon_value(0.04, h), horizon_value(0.05, h)
        print(f"| {h:g} | {a:.2f} | {b:.2f} | {b - a:+.2f} |")
    print("\n### ② 加上凸性项之后，估算准多少？\n")
    print("| 期限 | 冲击 | 只用久期 | 久期 + 凸性 | 精确 |\n|---:|---:|---:|---:|---:|")
    for years in (10, 30):
        for dy in (0.01, -0.01, 0.02):
            r = convexity_row(years, dy)
            print(f"| {years}Y | {dy * 1e4:+.0f}bp | {r['久期']:+.2f}% | {r['久期+凸性']:+.2f}% | {r['精确']:+.2f}% |")
    m = mortgage_vs_treasury()
    print("\n### ③ 可提前还款的房贷 vs 7Y 国债（示例）\n")
    print("| 收益率 | 房贷平均还款年限 | 房贷价格变动 | 7Y 国债价格变动 |\n|---:|---:|---:|---:|")
    for y, n in MORTGAGE_LIFE.items():
        print(f"| {y:.0%} | {n} 年 | {m['房贷'][y]:+.2f} | {m['国债'][y]:+.2f} |")


if __name__ == "__main__":
    main()
