"""D14 进阶：20 条毫无用处的假设，会有几条「看起来有用」。

对应讲义：lessons/week2-asset-pricing/day14-extras/01
运行：uv run python -m scenarios.d14_extras
模拟数据（示例）：平时下跌比例 35%，触发时其实也是 35%；次数越少，越容易碰巧差出 15 个点。随机种子固定。
"""

import numpy as np


def false_alarms(events: int, hypotheses: int = 20, base: float = .35, gap: float = .15, trials: int = 20000) -> tuple[float, float, float]:
    """返回：单条碰巧过线的概率、平均几条过线、至少一条过线的概率。"""
    k = np.random.default_rng(0).binomial(events, base, (trials, hypotheses))
    hit = k >= events * (base + gap) - 1e-9
    return float(hit.mean()), float(hit.sum(1).mean()), float(hit.any(1).mean())


def main() -> None:
    print("### 20 条假的假设（模拟）\n\n| 独立事件次数 | 一条碰巧「差 15 点以上」 | 20 条里平均几条 | 至少有一条 |\n|---:|---:|---:|---:|")
    for n in (5, 15, 25, 45):
        a, b, c = false_alarms(n)
        print(f"| {n} | {a:.0%} | {b:.1f} | {c:.0%} |")


if __name__ == "__main__":
    main()
