"""D04 M4：不锁汇 / 3M 远期 / 买美元看跌期权，三种方案各用什么换确定性。

运行：uv run python -m scenarios.d04_hedge_choices
对应主文：M4（三种方案的平行宇宙）；对练决策 1。
单位：百万人民币（全部折到 3 个月后的到期时点比较）。全部是示例数字：
即期 7.20、人民币 2%、美元 4%、3 个月、行权价 7.10、波动率 5%。
期权费用 Garman-Kohlhagen 公式（外汇版 Black-Scholes）估算，今天支付，
按人民币利率复利到 3 个月后再和其他方案比较。本周只把它当「保险报价器」，定价原理不展开。
"""

from math import erf, exp, log, sqrt

from tools import fx

S0, R_CNY, R_USD, T = 7.20, 0.020, 0.040, 0.25
USD = 10.0          # 百万美元应收
STRIKE = 7.10       # 美元看跌期权行权价
VOL = 0.05          # 示例波动率
SPOTS = (6.90, 7.20, 7.50)


def _n(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


def gk_put(spot: float, strike: float, r_quote: float, r_base: float, t: float, vol: float) -> float:
    """1 单位基础货币（美元）的看跌期权价格，以报价货币（人民币）计，今天的现值。"""
    d1 = (log(spot / strike) + (r_quote - r_base + 0.5 * vol**2) * t) / (vol * sqrt(t))
    d2 = d1 - vol * sqrt(t)
    return strike * exp(-r_quote * t) * _n(-d2) - spot * exp(-r_base * t) * _n(-d1)


def gk_call(spot: float, strike: float, r_quote: float, r_base: float, t: float, vol: float) -> float:
    """1 单位基础货币（美元）的看涨期权价格（看跌看涨平价）。"""
    return gk_put(spot, strike, r_quote, r_base, t, vol) + spot * exp(-r_base * t) - strike * exp(-r_quote * t)


def forward() -> float:
    return fx.forward_rate(S0, R_CNY, R_USD, T)


def premium(strike: float = STRIKE, vol: float = VOL) -> tuple[float, float]:
    """期权费：(今天支付的现值, 复利到到期日的值)，单位百万人民币。"""
    pv = gk_put(S0, strike, R_CNY, R_USD, T, vol) * USD
    return pv, pv * (1 + R_CNY * T)


def outcomes(spot_at_expiry: float, strike: float = STRIKE, vol: float = VOL) -> dict[str, float]:
    """到期即期为 spot_at_expiry 时，三种方案最终拿到的人民币。"""
    _, prem_fv = premium(strike, vol)
    return {
        "不锁汇": USD * spot_at_expiry,
        "3M 远期": USD * forward(),
        "买美元看跌期权": USD * max(spot_at_expiry, strike) - prem_fv,
    }


def costs(strike: float = STRIKE, vol: float = VOL) -> dict[str, str]:
    """每种方案的代价：用引擎算出来的数字表达。"""
    f = forward()
    pv, fv = premium(strike, vol)
    worst = USD * f - USD * min(SPOTS)
    forgone = USD * max(SPOTS) - USD * f
    return {
        "不锁汇": f"不付钱，但即期跌到 {min(SPOTS)} 时比远期少拿 {worst:.3f}",
        "3M 远期": f"不付钱，但即期涨到 {max(SPOTS)} 时比不锁汇少拿 {forgone:.3f}（机会成本）",
        "买美元看跌期权": f"今天付期权费 {pv:.3f}（到期值 {fv:.3f}），无论用不用都不退",
    }


def option_beats_forward_above(strike: float = STRIKE, vol: float = VOL) -> float:
    """到期即期高于这个值，期权方案才比远期拿得多。"""
    _, fv = premium(strike, vol)
    return (USD * forward() + fv) / USD


def main() -> dict:
    f = forward()
    pv, fv = premium()
    print(f"> 3M 远期 F = {f:.4f}；美元看跌期权（行权价 {STRIKE}，波动率 {VOL:.0%}）期权费 "
          f"{pv:.4f} 百万人民币，到期值 {fv:.4f}\n")
    print("| 3 个月后即期 | 不锁汇 | 3M 远期 | 买美元看跌期权 | 谁拿得最多 |\n|---:|---:|---:|---:|---|")
    for s in SPOTS:
        o = outcomes(s)
        best = max(o, key=o.get)
        print(f"| {s:.2f} | {o['不锁汇']:.3f} | {o['3M 远期']:.3f} | {o['买美元看跌期权']:.3f} | {best} |")

    print("\n| 方案 | 代价（引擎算出） |\n|---|---|")
    for k, v in costs().items():
        print(f"| {k} | {v} |")

    print("\n期权费对波动率的敏感度（波动率越高，保险越贵）：")
    for v in (0.03, 0.05, 0.08):
        print(f"- 波动率 {v:.0%}：期权费 {premium(vol=v)[0]:.4f}")

    ranks = {sp: sorted(outcomes(sp), key=outcomes(sp).get, reverse=True).index("买美元看跌期权") + 1 for sp in SPOTS}
    rank_text = "、".join(f"{sp:.2f} 时第 {r}" for sp, r in ranks.items())
    print(f"""
## 要点
- 没有一种方案在所有结局里都最好：跌到 {SPOTS[0]} 远期最好，涨到 {SPOTS[-1]} 不锁汇最好。
  期权从不拿第一（{rank_text}）：汇率不怎么动时，期权费白付，它拿得最少。
- 远期不花钱，代价是放弃上涨；期权保留上涨，代价是期权费；不锁汇什么都不付，代价是结果完全看汇率。
- 到期即期高于 {option_beats_forward_above():.4f} 时期权才比远期划算：这是买保险的「盈亏平衡点」。
- 选哪种取决于你最怕什么（现金流确定、还是错过上涨），不取决于你猜汇率往哪走。
""")
    return {s: outcomes(s) for s in SPOTS}


if __name__ == "__main__":
    main()
