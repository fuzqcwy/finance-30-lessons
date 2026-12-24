"""D13 进阶：两样毫无关系的东西，算出来的相关系数会有多离谱。

对应讲义：lessons/week2-asset-pricing/day13-extras/01
运行：uv run python -m scenarios.d13_extras
模拟数据（示例）：真实相关性已知，抽 5,000 次，每次用 n 天估计；随机种子固定，结果可重复。
"""

import numpy as np


def estimate_range(true_corr: float, days: int, trials: int = 5000, seed: int = 0) -> tuple[float, float]:
    """95% 的估计值落在哪个范围。"""
    z = np.random.default_rng(seed).standard_normal((trials, 2, days))
    x, y = z[:, 0], true_corr * z[:, 0] + np.sqrt(1 - true_corr**2) * z[:, 1]
    x, y = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
    c = (x * y).sum(1) / np.sqrt((x**2).sum(1) * (y**2).sum(1))
    lo, hi = np.percentile(c, [2.5, 97.5])
    return float(lo), float(hi)


def main() -> None:
    print("### 95% 的估计值落在哪（模拟）\n\n| 真实相关性 | 用 12 个样本 | 用 60 个 | 用 250 个 |\n|---:|---:|---:|---:|")
    for r in (0.0, .3, .8):
        cells = " | ".join("{:+.2f} 到 {:+.2f}".format(*estimate_range(r, n)) for n in (12, 60, 250))
        print(f"| {r} | {cells} |")


if __name__ == "__main__":
    main()
