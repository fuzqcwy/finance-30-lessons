"""D04 进阶讲义的全部数字：交叉汇率与换汇成本、天数惯例与远期曲线、
零成本领子期权与部分对冲、远期合约期中公允价值、无本金交割远期（NDF）。

运行：uv run python -m scenarios.d04_extras
对应：day04-extras/01–03。单位见各函数；全部是示例数字。
"""

from tools import fx
from scenarios.d04_hedge_choices import (R_CNY, R_USD, S0, STRIKE, T, USD, VOL,
                                         forward, gk_call, gk_put, premium)

SPOTS = (6.90, 7.10, 7.20, 7.35, 7.50)


# ---------- 01 读报价进阶 ----------
def cross_rate(a_per_b: float, b_per_c: float) -> float:
    """交叉汇率：已知 1 A = x B、1 B = y C，则 1 A = x·y C。例：EURUSD × USDJPY = EURJPY。"""
    return a_per_b * b_per_c


def conversion_cost(usd: float, spread_pct: float) -> float:
    """按中间价两侧各让 spread_pct/2 成交，换 usd 美元的外币比中间价少换到的部分，折回美元。"""
    return usd * spread_pct / 2


# ---------- 02 CIP 进阶 ----------
def forward_daycount(spot: float, r_quote: float, r_base: float, days: int,
                     quote_basis: int = 365, base_basis: int = 360) -> float:
    """两种货币各用自己的天数惯例：人民币 ACT/365，美元 ACT/360。"""
    return spot * (1 + r_quote * days / quote_basis) / (1 + r_base * days / base_basis)


def term_structure(days_list=(30, 91, 182, 365)) -> list[tuple[int, float, float, float]]:
    """(天数, 同一年化基准的远期, 分开天数惯例的远期, 远期点)。"""
    rows = []
    for d in days_list:
        simple = fx.forward_rate(S0, R_CNY, R_USD, d / 365)
        dc = forward_daycount(S0, R_CNY, R_USD, d)
        rows.append((d, simple, dc, fx.forward_points(S0, dc, 0.0001)))
    return rows


# ---------- 03 对冲工具进阶 ----------
def zero_cost_call_strike(put_strike: float = STRIKE, vol: float = VOL) -> float:
    """零成本领子：买行权价 put_strike 的美元看跌，卖一个美元看涨，让两者期权费相等。二分法求看涨行权价。"""
    target = gk_put(S0, put_strike, R_CNY, R_USD, T, vol)
    lo, hi = forward(), 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if gk_call(S0, mid, R_CNY, R_USD, T, vol) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def collar_outcome(spot_at_expiry: float, put_k: float, call_k: float) -> float:
    """领子期权到期拿到的人民币（百万）：卖美元的价格被夹在 [put_k, call_k] 之间，期权费为 0。"""
    return USD * min(max(spot_at_expiry, put_k), call_k)


def partial_hedge(spot_at_expiry: float, ratio: float) -> float:
    """ratio 比例签远期、其余不锁汇，到期拿到的人民币（百万）。"""
    return USD * (ratio * forward() + (1 - ratio) * spot_at_expiry)


def forward_mtm(spot_now: float, t_remaining: float, locked: float | None = None,
                r_cny: float = R_CNY, r_usd: float = R_USD, usd: float = USD) -> float:
    """出口商（卖美元远期）合约的期中公允价值，百万人民币，今天的现值。

    = 名义 × (锁定价 − 剩余期限的新远期价) ÷ (1 + 人民币利率 × 剩余期限)。正 = 出口商浮盈（资产）。
    """
    locked = forward() if locked is None else locked
    new_f = fx.forward_rate(spot_now, r_cny, r_usd, t_remaining)
    return usd * (locked - new_f) / (1 + r_cny * t_remaining)


def ndf_settlement_usd(contract: float, fixing: float, usd: float = USD) -> float:
    """无本金交割远期（NDF）：不交换本金，只按定盘价轧差，用美元结算。

    出口商卖美元 NDF：定盘价低于合约价时收到美元，高于时付出美元。单位百万美元。
    """
    return usd * (contract - fixing) / fixing


# 真实案例：2022-01-03 签 1 年远期（6.4753，见 d04_forward_not_forecast）的出口商，2022-10-31 的期中估值。
# 即期 FRED DEXCHUS；美元 3 个月利率 FRED DGS3MO；人民币利率为示例。2026-12-23 拉取。
CASE_2022 = dict(locked=6.4753, date="2022-10-31", spot=7.3048, days_left=64,
                 r_usd=0.0422, r_cny=0.020, final_spot=6.9135)


def real_case_2022_mtm() -> tuple[float, float]:
    """(2022-10-31 期中公允价值, 2023-01-03 到期时相对不锁汇少拿的)，百万人民币，名义 1,000 万美元。"""
    c = CASE_2022
    mtm = forward_mtm(c["spot"], c["days_left"] / 365, locked=c["locked"], r_cny=c["r_cny"], r_usd=c["r_usd"])
    final_gap = USD * (c["final_spot"] - c["locked"])
    return mtm, final_gap


def main() -> dict:
    print("## 01 · 交叉汇率与换汇成本\n")
    eurjpy = cross_rate(1.10, 150.0)
    cnyjpy = cross_rate(1 / 7.20, 150.0)
    print(f"- EURUSD 1.10 × USDJPY 150 = EURJPY {eurjpy:.2f}；CNYJPY = 150 ÷ 7.20 = {cnyjpy:.4f}")
    print("| 换汇渠道（示例价差） | 换 1,000 美元的成本（美元） |\n|---|---:|")
    for name, sp in (("银行间市场 0.02%", 0.0002), ("券商换汇 0.2%", 0.002), ("银行柜台 2%", 0.02), ("机场兑换点 8%", 0.08)):
        print(f"| {name} | {conversion_cost(1000, sp):.2f} |")

    print("\n## 02 · 远期曲线与天数惯例（USDCNY 7.20，人民币 2%，美元 4%）\n")
    print("| 天数 | 统一按 365 天 | 人民币 ACT/365、美元 ACT/360 | 远期点 |\n|---:|---:|---:|---:|")
    for d, simple, dc, pts in term_structure():
        print(f"| {d} | {simple:.4f} | {dc:.4f} | {pts:+,.0f} |")

    k2 = zero_cost_call_strike()
    print(f"\n## 03 · 对冲工具（行权价 {STRIKE}，波动率 {VOL:.0%}）\n")
    print(f"- 买 {STRIKE} 美元看跌的期权费 {premium()[0]:.4f}；卖出行权价 {k2:.4f} 的美元看涨正好收回同样的钱 → 零成本领子")
    print("| 到期即期 | 不锁汇 | 远期 | 买看跌期权 | 零成本领子 | 50% 远期 |\n|---:|---:|---:|---:|---:|---:|")
    _, prem_fv = premium()
    for s in SPOTS:
        put_only = USD * max(s, STRIKE) - prem_fv
        print(f"| {s:.2f} | {USD * s:.3f} | {USD * forward():.3f} | {put_only:.3f} | "
              f"{collar_outcome(s, STRIKE, k2):.3f} | {partial_hedge(s, 0.5):.3f} |")

    print("\n远期合约期中公允价值（签约 1.5 个月后，剩余 0.125 年）：")
    mtm = {s: forward_mtm(s, 0.125) for s in (6.90, 7.20, 7.50)}
    for s, v in mtm.items():
        side = "资产（浮盈）" if v > 0 else "负债（浮亏）"
        print(f"- 即期 {s:.2f}：{v:+.4f} 百万人民币 → 记为{side}")
    print(f"- 签约当天公允价值：{forward_mtm(S0, T):+.4f}（所以名义本金只记表外）")

    mtm22, gap22 = real_case_2022_mtm()
    print(f"\n真实案例：2022-01-03 锁 6.4753 的出口商，2022-10-31（即期 7.3048）期中公允价值 {mtm22:+.3f}；"
          f"到期（即期 6.9135）相对不锁汇少拿 {gap22:.3f}")

    print("\nNDF 结算（合约价 = 3M 远期，名义 1,000 万美元）：")
    for fix in (6.90, 7.50):
        print(f"- 定盘价 {fix:.2f}：出口商{'收到' if ndf_settlement_usd(forward(), fix) > 0 else '付出'} "
              f"{abs(ndf_settlement_usd(forward(), fix)):.4f} 百万美元")

    print(f"""
## 要点
- 换汇成本主要看价差：同样换 1,000 美元，机场兑换点比银行间市场贵约 {conversion_cost(1000, 0.08) / conversion_cost(1000, 0.0002):.0f} 倍。
- 远期点随期限近似线性加深；美元按 360 天计息让美元利息略多，远期贴水略深。
- 零成本领子不花钱，代价是把美元涨过 {k2:.4f} 的收益让给了银行。
- 远期签约当天价值为 0，之后随即期变动产生浮盈或浮亏，这部分公允价值才进表。
""")
    return {"k2": k2, "mtm": mtm}


if __name__ == "__main__":
    main()
