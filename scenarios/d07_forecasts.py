"""D07 M4–M5 · 布里尔分数、基础概率（Base Rate），以及小样本里运气有多大。

对应讲义：lessons/week1-money-plumbing/day07.md M4、M5；day07-extras/03
运行：uv run python -m scenarios.d07_forecasts
基础概率写死在本文件：2023-12-22 → 2026-12-18 共 156 周的周五收盘变化；来源 FRED（DGS30、DEXJPUS）、yfinance（GLD、BTC-USD），2026-12-23 拉取。
"""

from math import comb

from tools.risk import brier_score

WEEKS = 156
# 标的 → （上涨周数，每年上涨周数/总周数，周变化绝对值的中位数，单位）
BASE = {"30Y 美债收益率": (76, "27/52、23/52、26/51", 6.0, "bp"), "USDJPY": (90, "32/52、27/52、31/51", 0.70, "%"),
        "黄金（GLD）": (89, "27/52、37/52、24/51", 1.94, "%"), "BTC": (77, "27/52、27/52、23/51", 3.17, "%")}

EXAMPLES = {
    "写 90%，发生了": ([.9], [1]), "写 90%，没发生": ([.9], [0]), "写 60%，没发生": ([.6], [0]), "永远写 50%": ([.5, .5], [1, 0]),
    "4 条都写 95%，对 2 条": ([.95] * 4, [1, 0, 1, 0]), "4 条都写 60%，对 2 条": ([.6] * 4, [1, 0, 1, 0]),
    "65%✓ 70%✗ 55%✓ 80%✓": ([.65, .7, .55, .8], [1, 0, 1, 1]),
}


def base_rate(name: str) -> float:
    return BASE[name][0] / WEEKS


def expected_brier(p_written: float, p_true: float) -> float:
    return p_true * (p_written - 1) ** 2 + (1 - p_true) * p_written**2


def prob_beats_coin(n: int, p_written: float, p_true: float = 0.5) -> float:
    """写了 n 条、每条都写 p_written，真实命中率 p_true 的人，平均 Brier 低于 0.25 的概率。"""
    total = 0.0
    for k in range(n + 1):
        score = (k * (1 - p_written) ** 2 + (n - k) * p_written**2) / n
        if score < 0.25 - 1e-12:
            total += comb(n, k) * p_true**k * (1 - p_true) ** (n - k)
    return total


def prob_hits_at_most(k: int, n: int, p: float) -> float:
    """命中率确实是 p 的人，n 条里最多只中 k 条的概率：用来判断「没校准」还是「运气差」。"""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def main() -> None:
    print("### ① 布里尔分数\n\n| 情况 | 分数 |\n|---|---:|")
    for k, (p, o) in EXAMPLES.items():
        print(f"| {k} | {brier_score(p, o):.4f} |")
    print(f"\n### ② 基础概率：过去 {WEEKS} 周，一周上涨的比例\n\n| 标的 | 上涨周数 | 比例 | 2024、2025、2026 | 一周变化的中位数（绝对值） |\n|---|---:|---:|---|---:|")
    for k, (up, years, med, unit) in BASE.items():
        print(f"| {k} | {up} | {up / WEEKS:.1%} | {years} | {med:g}{unit} |")
    print("\n### ③ 纯抛硬币的人（每条都写 70%），平均分低于 0.25 的概率\n\n| 条数 | 抛硬币的人 | 真有 70% 命中率的人 |\n|---:|---:|---:|")
    for n in (4, 16, 52, 208):
        print(f"| {n} | {prob_beats_coin(n, .7):.1%} | {prob_beats_coin(n, .7, .7):.1%} |")
    print(f"\n真有 70% 命中率、也写 70% 的人，长期平均分是 {expected_brier(.7, .7):.2f}；写成 95% 则是 {expected_brier(.95, .7):.4f}。")
    print("\n### ④ 进阶 03：校准良好的人，敢写多高，长期分数就是多少\n\n| 每条都写 | 长期平均分 |\n|---:|---:|")
    for p in (.5, .6, .7, .8):
        print(f"| {p:.0%} | {expected_brier(p, p):.2f} |")
    print(f"\n真有 70% 命中率：10 条里只中 5 条或更少的概率 {prob_hits_at_most(5, 10, .7):.1%}；20 条里只中 10 条或更少 {prob_hits_at_most(10, 20, .7):.1%}。")
    print(f"一季度 52 条若每周四条完全同涨同跌，只相当于 13 条：抛硬币的人好过 0.25 的概率从 {prob_beats_coin(52, .7):.1%} 升到 {prob_beats_coin(13, .7):.1%}。")


if __name__ == "__main__":
    main()
