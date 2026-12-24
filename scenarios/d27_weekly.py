"""D27：每周例程要坚持多久，才看得出预测有没有长进。

对应讲义：lessons/week4-live-practice/day27.md M2、M3；day27-extras/01
运行：uv run python -m scenarios.d27_weekly
① 是示例答卷；② 是模拟（固定种子）。基础概率来自 scenarios.d07_forecasts（2023-12 至 2026-12 的 156 周）和 scenarios.d14_scorecard。
"""

import numpy as np

from scenarios.d07_forecasts import base_rate
from scenarios.d14_scorecard import HISTORY, SWITCHES
from tools.risk import brier_score

STAY = 1 - SWITCHES / (sum(HISTORY.values()) - 1)  # 下周仍是同一档的比例
BASE = {"30Y 收益率更高": base_rate("30Y 美债收益率"), "USDJPY 更高": base_rate("USDJPY"), "GLD 更高": base_rate("黄金（GLD）"), "评分表不换档": STAY}
SAMPLE = {"30Y 收益率更高": (.65, 0), "USDJPY 更高": (.60, 1), "GLD 更高": (.75, 0), "评分表不换档": (.75, 1)}  # 示例：（写的概率, 结果）


def chance_to_show(edge: float, n: int, paths: int = 20_000, seed: int = 0) -> float:
    """每条预测的真实概率是 50% ± edge，而且他每次都写对这个概率。n 条之后，分数好过「全写 50%」的机会。"""
    rng = np.random.default_rng(seed)
    p = np.where(rng.random((paths, n)) < .5, .5 + edge, .5 - edge)
    hit = rng.random((paths, n)) < p
    return float((((p - hit) ** 2).mean(axis=1) < .25).mean())


def main() -> None:
    mine, base = [p for p, _ in SAMPLE.values()], [BASE[k] for k in SAMPLE]
    result = [o for _, o in SAMPLE.values()]
    print("### ① 给四条预测打分（示例答卷）\n\n| 预测 | 我写的 | 基础概率 | 结果 | 我的分 | 只写基础概率的分 |\n|---|---:|---:|---:|---:|---:|")
    for k, p, b, o in zip(SAMPLE, mine, base, result, strict=True):
        print(f"| {k} | {p:.0%} | {b:.0%} | {o} | {(p - o) ** 2:.3f} | {(b - o) ** 2:.3f} |")
    print(f"| **平均** | | | | **{brier_score(mine, result):.3f}** | **{brier_score(base, result):.3f}** |")
    print("\n### ② 真有本事的人，多久看得出来（每周 4 条，模拟）\n\n| 条数 | 约多久 | 每条比 50% 准 5 个点 | 准 10 个点 |\n|---:|---|---:|---:|")
    for n, t in ((16, "4 周"), (60, "15 周"), (208, "1 年"), (800, "近 4 年")):
        print(f"| {n} | {t} | {chance_to_show(.05, n):.0%} | {chance_to_show(.1, n):.0%} |")


if __name__ == "__main__":
    main()
