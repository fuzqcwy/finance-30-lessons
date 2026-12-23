"""D05 M3：日本寿险的三选一——对冲美债、不对冲美债、买日债。对冲成本由短端利差和基差决定。

运行：uv run python -m scenarios.d05_lifer_choices
对应主文：M3（对冲成本与交叉货币基差）；对练决策 1。
示例数字：USDJPY 150，美元 3M 4.0%，日元 3M 0.5%，基差 −30bp，美债 4.5%，日债 1.0%，持有 1 年。
对冲按 3 个月 FX Swap 滚动，年化成本用 tools.fx.hedge_cost 计算。
真实快照：FRED DGS10、DTB3（美国，日度）、IR3TIB01JPM156N、IRLTLT01JPM156N（日本，月度），
2026-12-23 拉取。真实对冲后收益是近似值：不含基差，单利，日美数据频率不同。
"""

from tools import fx

S0, R_JPY, R_USD, T = 150.0, 0.005, 0.040, 0.25
BASIS, UST, JGB = -0.003, 0.045, 0.010
END_SPOTS = (135.0, 150.0, 165.0)
BASES = (0.0, -0.003, -0.008, -0.015)

# 日期: (美债 10Y, 美国 3M, 日本 3M, 日债 10Y)，单位 %
REAL = {
    "2021-12": (1.52, 0.06, -0.049, 0.07),
    "2023-10": (4.98, 5.33, -0.012, 0.95),
    "2026-11/12": (4.90, 4.28, 1.853, 2.64),
}


def forward(basis: float = BASIS, r_usd: float = R_USD) -> float:
    return fx.forward_rate(S0, R_JPY, r_usd, T, basis=basis)


def hedge_cost(basis: float = BASIS, r_usd: float = R_USD) -> float:
    return fx.hedge_cost(S0, forward(basis, r_usd), T)


def hedged(ust: float = UST, basis: float = BASIS, r_usd: float = R_USD) -> float:
    return fx.hedged_yield(ust, S0, forward(basis, r_usd), T)


def unhedged(spot_end: float, ust: float = UST) -> float:
    """不对冲美债一年后的日元回报：美债票息 + 汇率变化。"""
    return (1 + ust) * spot_end / S0 - 1


def unhedged_breakeven_vs_jgb(ust: float = UST, jgb: float = JGB) -> float:
    """年末 USDJPY 低于这个值，不对冲美债就不如直接买日债。"""
    return S0 * (1 + jgb) / (1 + ust)


def choices(spot_end: float) -> dict[str, float]:
    return {"对冲美债": hedged(), "不对冲美债": unhedged(spot_end), "日债": JGB}


def real_hedged() -> dict[str, dict[str, float]]:
    out = {}
    for d, (ust, us3m, jp3m, jgb) in REAL.items():
        cost = us3m - jp3m
        out[d] = {"美债": ust, "对冲成本（不含基差）": cost, "对冲后美债": ust - cost, "日债": jgb}
    return out


def main() -> dict:
    print(f"> 3M 远期 {forward():.3f}；年化对冲成本 {hedge_cost():.2%}（美元 {R_USD:.1%} − 日元 {R_JPY:.1%} − 基差 {BASIS:+.2%}）\n")
    print("## 三个选项，三种年末汇率（日元计年回报）\n")
    print("| 年末 USDJPY | 对冲美债 | 不对冲美债 | 日债 | 谁最高 |\n|---:|---:|---:|---:|---|")
    for s in END_SPOTS:
        c = choices(s)
        print(f"| {s:.0f} | {c['对冲美债']:.2%} | {c['不对冲美债']:+.2%} | {c['日债']:.2%} | {max(c, key=c.get)} |")
    be = unhedged_breakeven_vs_jgb()
    print(f"""
| 选项 | 代价（引擎算出） |
|---|---|
| 对冲美债 | 对冲成本 {hedge_cost():.2%} 吃掉大部分利差，只剩 {hedged():.2%}；每 3 个月续借一次 |
| 不对冲美债 | 年末 USDJPY 跌破 {be:.2f}（日元升值 {1 - be / S0:.1%}）就不如日债 |
| 日债 | 放弃美债多出的 {UST - JGB:.1%} 票息；满足不了高承诺回报的保单 |
""")
    print("## 基差越负，对冲越贵\n")
    print("| 基差 | 年化对冲成本 | 对冲后（美债 4.5%） | 对冲后（美债 3.5%） |\n|---:|---:|---:|---:|")
    for b in BASES:
        print(f"| {b * 1e4:+.0f}bp | {hedge_cost(b):.2%} | {hedged(UST, b):.2%} | {hedged(0.035, b):+.2%} |")
    print(f"\n美元短端降到 2.5%（基差 −30bp）：对冲成本 {hedge_cost(r_usd=0.025):.2%}，对冲后 {hedged(r_usd=0.025):.2%}\n")

    print("## 真实快照：对冲后美债 vs 日债（%，不含基差的近似）\n")
    print("| 时点 | 美债 10Y | 对冲成本 | 对冲后美债 | 日债 10Y | 谁更高 |\n|---|---:|---:|---:|---:|---|")
    rh = real_hedged()
    for d, r in rh.items():
        win = "对冲美债" if r["对冲后美债"] > r["日债"] else "日债"
        print(f"| {d} | {r['美债']:.2f} | {r['对冲成本（不含基差）']:.2f} | {r['对冲后美债']:+.2f} | {r['日债']:.2f} | {win} |")
    print(f"""
## 要点
- 对冲后你赚的不是美债收益率，而是「美债收益率 − 美国短端 + 日本短端 + 基差」。
- 三种年末汇率里，没有一个选项永远最好：日元升到 135 时日债最好，日元贬到 165 时不对冲美债最好。
- 基差每恶化 50bp，对冲成本多约 0.5%；美债 3.5% 时，基差 −30bp 就让对冲后变成负数。
- 真实数据：2021-12 对冲后美债明显胜过日债；2023-10 美国短端利率冲到 5% 以上，对冲后变成负数；
  2026 年日本短端升到 1.85%、日债 2.64%，对冲后美债 {rh['2026-11/12']['对冲后美债']:.2f}% 仍略低于日债。
""")
    return {"choices": {s: choices(s) for s in END_SPOTS}, "real": rh}


if __name__ == "__main__":
    main()
